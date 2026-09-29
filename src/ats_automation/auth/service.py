from __future__ import annotations

import hashlib
from datetime import UTC, datetime, timedelta
from urllib.parse import urlparse
from uuid import uuid4

from ..database import DatabaseError, WorkflowDatabase
from ..enums import AccountState, ApplicationState, AuthAction, EventType, VerificationState
from .contracts import (
    AuthOperationResult,
    AuthOperationStatus,
    CredentialInjector,
    SecretInputSink,
    VerificationRequest,
    VerificationResolver,
)


class SecureAuthError(RuntimeError):
    pass


class SecureAuthService:
    def __init__(self, database: WorkflowDatabase) -> None:
        self.database = database

    def request_action(
        self,
        *,
        job_key: str,
        account_key: str,
        action: AuthAction,
        ttl_minutes: int = 30,
    ) -> str:
        if ttl_minutes < 1 or ttl_minutes > 120:
            raise SecureAuthError("auth approval lifetime must be between 1 and 120 minutes")
        _, account = self.require_matching_job_account(job_key, account_key)
        expires_at = self._after(ttl_minutes)
        return self.database.create_auth_action_approval(
            job_key=job_key,
            account_key=account_key,
            exact_origin=account.exact_origin,
            action=action,
            expires_at=expires_at,
        )

    def approve_action(self, approval_id: str) -> None:
        self.database.approve_auth_action(approval_id)

    def consume_action(
        self,
        *,
        approval_id: str,
        job_key: str,
        account_key: str,
        action: AuthAction,
        page_url: str,
    ) -> None:
        _, account = self.require_matching_job_account(job_key, account_key)
        self._assert_exact_origin(page_url, account.exact_origin)
        self.database.consume_auth_action(
            approval_id=approval_id,
            job_key=job_key,
            account_key=account_key,
            exact_origin=account.exact_origin,
            action=action,
        )

    def secure_sign_in(
        self,
        *,
        job_key: str,
        account_key: str,
        page_url: str,
        injector: CredentialInjector,
        sink: SecretInputSink,
    ) -> AuthOperationResult:
        job, account = self.require_matching_job_account(job_key, account_key)
        if job.state not in {ApplicationState.AUTH_PENDING, ApplicationState.PREPARING}:
            raise SecureAuthError("job is not waiting for authentication")
        if account.state in {
            AccountState.ACCOUNT_CREATION_PENDING,
            AccountState.RESET_REQUESTED,
            AccountState.LOCKED_OR_MFA_REQUIRED,
        }:
            raise SecureAuthError(
                "ATS account state requires reconciliation before sign-in"
            )
        self._assert_exact_origin(page_url, account.exact_origin)
        self._assert_exact_origin(sink.url, account.exact_origin)
        injector.inject(account.credential_alias, sink)
        self.database.update_account_state(account_key, AccountState.SECURE_HANDOFF)
        self.database.record_job_event(
            job_key,
            EventType.CREDENTIAL_HANDOFF_COMPLETED,
            {
                "account_key": account_key,
                "exact_origin": account.exact_origin,
                "credential_provider": "1password",
                "result": "credentials_entered",
            },
        )
        return AuthOperationResult(
            AuthOperationStatus.CREDENTIALS_ENTERED,
            False,
            "credentials were entered locally; authentication still requires reconciliation",
        )

    def resolve_verification(
        self,
        *,
        job_key: str,
        account_key: str,
        page_url: str,
        mailbox_account: str,
        sender_domain: str,
        reference_token: str,
        resolver: VerificationResolver,
        sink: SecretInputSink,
        lookback_minutes: int = 15,
        ttl_minutes: int = 15,
        allowed_link_hosts: tuple[str, ...] = (),
    ) -> tuple[str, AuthOperationResult]:
        if not reference_token.strip():
            raise SecureAuthError("a non-empty job or employer reference is required")
        _, account = self.require_matching_job_account(job_key, account_key)
        self._assert_exact_origin(page_url, account.exact_origin)
        self._assert_exact_origin(sink.url, account.exact_origin)
        now = datetime.now(UTC).replace(microsecond=0)
        request = VerificationRequest(
            request_id=str(uuid4()),
            job_key=job_key,
            account_key=account_key,
            exact_origin=account.exact_origin,
            mailbox_account=mailbox_account,
            sender_domain=sender_domain,
            reference_token=reference_token,
            requested_after=(now - timedelta(minutes=lookback_minutes)).isoformat().replace(
                "+00:00", "Z"
            ),
            expires_at=(now + timedelta(minutes=ttl_minutes)).isoformat().replace(
                "+00:00", "Z"
            ),
            allowed_link_hosts=allowed_link_hosts,
        )
        reference_hash = hashlib.sha256(reference_token.encode()).hexdigest()
        self._save_verification(request, reference_hash, VerificationState.PENDING)
        result = resolver.resolve(request, sink)
        state = self._verification_state(result.status)
        self._save_verification(
            request,
            reference_hash,
            state,
            evidence_hash=result.evidence_hash,
        )
        if result.status is AuthOperationStatus.VERIFICATION_MATERIAL_ENTERED:
            self.database.update_account_state(account_key, AccountState.SECURE_HANDOFF)
        return request.request_id, result

    def _save_verification(
        self,
        request: VerificationRequest,
        reference_hash: str,
        state: VerificationState,
        *,
        evidence_hash: str = "",
    ) -> None:
        self.database.save_verification_checkpoint(
            request_id=request.request_id,
            job_key=request.job_key,
            account_key=request.account_key,
            exact_origin=request.exact_origin,
            sender_domain=request.sender_domain,
            reference_hash=reference_hash,
            requested_after=request.requested_after,
            expires_at=request.expires_at,
            state=state,
            evidence_hash=evidence_hash,
        )

    def _account(self, account_key: str):
        account = self.database.get_account(account_key)
        if account is None:
            raise DatabaseError(f"account not found: {account_key}")
        return account

    def require_matching_job_account(self, job_key: str, account_key: str):
        """Return metadata only when the job and account share one HTTPS origin."""
        job = self.database.get_job(job_key)
        account = self.database.get_account(account_key)
        if job is None or account is None:
            raise DatabaseError("job or ATS account metadata was not found")
        job_origin = self._https_origin(
            job.offer.application_url,
            error_message="job application URL must use HTTPS",
        )
        account_origin = self._https_origin(
            account.exact_origin,
            error_message="ATS account origin must use HTTPS",
        )
        if job_origin != account_origin:
            raise SecureAuthError("job origin does not match ATS account origin")
        return job, account

    @staticmethod
    def _assert_exact_origin(url: str, expected_origin: str) -> None:
        actual = SecureAuthService._https_origin(
            url,
            error_message="authentication URL must use HTTPS",
        )
        expected = SecureAuthService._https_origin(
            expected_origin,
            error_message="ATS account origin must use HTTPS",
        )
        if actual != expected:
            raise SecureAuthError("authentication origin does not exactly match account metadata")

    @staticmethod
    def _https_origin(url: str, *, error_message: str) -> str:
        parsed = urlparse(url)
        if (
            parsed.scheme.casefold() != "https"
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
        ):
            raise SecureAuthError(error_message)
        try:
            port = parsed.port
        except ValueError as error:
            raise SecureAuthError(error_message) from error
        host = parsed.hostname.casefold()
        if ":" in host:
            host = f"[{host}]"
        if port not in {None, 443}:
            host = f"{host}:{port}"
        return f"https://{host}"

    @staticmethod
    def _verification_state(status: AuthOperationStatus) -> VerificationState:
        return {
            AuthOperationStatus.VERIFICATION_MATERIAL_ENTERED: VerificationState.COMPLETED,
            AuthOperationStatus.PENDING: VerificationState.PENDING,
            AuthOperationStatus.AMBIGUOUS: VerificationState.AMBIGUOUS,
            AuthOperationStatus.EXPIRED: VerificationState.EXPIRED,
            AuthOperationStatus.USER_ACTION_REQUIRED: VerificationState.USER_ACTION_REQUIRED,
            AuthOperationStatus.BLOCKED: VerificationState.USER_ACTION_REQUIRED,
        }.get(status, VerificationState.USER_ACTION_REQUIRED)

    @staticmethod
    def _after(minutes: int) -> str:
        return (
            datetime.now(UTC) + timedelta(minutes=minutes)
        ).replace(microsecond=0).isoformat().replace("+00:00", "Z")
