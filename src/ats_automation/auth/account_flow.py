from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from ..database import WorkflowDatabase
from ..enums import AccountState, AuthAction, EventType, VerificationState
from ..security import assert_no_secrets
from .contracts import CredentialProvisioner, GeneratedCredentialSink
from .service import SecureAuthError, SecureAuthService
from .username_policy import UsernamePolicy


class AccountLifecycleStatus(StrEnum):
    COMPLETED = "completed"
    EXISTING_ACCOUNT = "existing_account"
    VERIFICATION_REQUIRED = "verification_required"
    USER_ACTION_REQUIRED = "user_action_required"
    PROVIDER_UNAVAILABLE = "provider_unavailable"
    AMBIGUOUS = "ambiguous"


class AccountAlreadyExistsError(RuntimeError):
    """Raised only after the live ATS explicitly rejects an already-used email."""

    def __init__(self, evidence_hash: str) -> None:
        super().__init__("the approved email is already registered for this ATS origin")
        self.evidence_hash = evidence_hash


@dataclass(frozen=True, slots=True)
class AccountLifecycleResult:
    status: AccountLifecycleStatus
    requires_user_action: bool
    safe_reason: str
    selected_username: str = ""
    evidence_hash: str = ""

    def as_dict(self) -> dict[str, object]:
        payload = {
            "status": self.status.value,
            "requires_user_action": self.requires_user_action,
            "safe_reason": self.safe_reason,
            "selected_username": self.selected_username,
            "evidence_hash": self.evidence_hash,
        }
        assert_no_secrets(payload)
        return payload


class AccountActionPage(GeneratedCredentialSink, Protocol):
    def challenge_category(self) -> str | None: ...

    def username_required(self) -> bool: ...

    def username_available(self, candidate: str) -> bool: ...

    def enter_account_username(self, username: str) -> None: ...

    def submit_account_action(self, action: AuthAction) -> str | None: ...


class AccountLifecycleCoordinator:
    """Execute approved ATS account mutations without exposing secret material."""

    def __init__(
        self,
        database: WorkflowDatabase,
        *,
        username_policy: UsernamePolicy | None = None,
        approved_login_identifier: str = "yann.brou222@outlook.com",
    ) -> None:
        self.database = database
        self.auth = SecureAuthService(database)
        self.username_policy = username_policy or UsernamePolicy()
        self.approved_login_identifier = approved_login_identifier

    def create_account(
        self,
        *,
        job_key: str,
        account_key: str,
        approval_id: str,
        login_identifier: str,
        provisioner: CredentialProvisioner,
        page: AccountActionPage,
    ) -> AccountLifecycleResult:
        _, account = self.auth.require_matching_job_account(job_key, account_key)
        self.auth._assert_exact_origin(page.url, account.exact_origin)
        if login_identifier.casefold() != self.approved_login_identifier.casefold():
            raise SecureAuthError("account creation requires the approved Outlook address")
        blocked = self._preflight(provisioner, page)
        if blocked is not None:
            return blocked

        selected_username = ""
        if page.username_required():
            selected_username = self._select_username(page)
            if not selected_username:
                self.database.record_job_event(
                    job_key,
                    EventType.USERNAME_SELECTION_BLOCKED,
                    {"account_key": account_key, "attempted_candidates": 4},
                )
                return AccountLifecycleResult(
                    AccountLifecycleStatus.USER_ACTION_REQUIRED,
                    True,
                    "approved username and three underscore variants are unavailable",
                )

        self.auth.consume_action(
            approval_id=approval_id,
            job_key=job_key,
            account_key=account_key,
            action=AuthAction.CREATE_ACCOUNT,
            page_url=page.url,
        )
        self.database.update_account_state(
            account_key,
            AccountState.ACCOUNT_CREATION_PENDING,
        )
        try:
            if selected_username:
                page.enter_account_username(selected_username)
            provisioner.create_and_inject(
                credential_alias=account.credential_alias,
                exact_origin=self.auth._https_origin(
                    account.exact_origin,
                    error_message="ATS account origin must use HTTPS",
                ),
                login_identifier=login_identifier,
                sink=page,
            )
            evidence_hash = page.submit_account_action(AuthAction.CREATE_ACCOUNT)
        except AccountAlreadyExistsError as error:
            try:
                assert_no_secrets(error.evidence_hash)
                provisioner.discard_created_credential(
                    credential_alias=account.credential_alias,
                )
            except Exception as cleanup_error:
                return self._ambiguous(job_key, account_key, cleanup_error)
            self.database.update_account_state(account_key, AccountState.RESET_REQUESTED)
            self.database.record_job_event(
                job_key,
                EventType.ACCOUNT_ACTION_COMPLETED,
                {
                    "account_key": account_key,
                    "action": AuthAction.CREATE_ACCOUNT.value,
                    "result": "existing_account_detected",
                    "evidence_hash": error.evidence_hash,
                },
            )
            return AccountLifecycleResult(
                AccountLifecycleStatus.EXISTING_ACCOUNT,
                False,
                "Workday confirmed that the approved Outlook address is already registered",
                evidence_hash=error.evidence_hash,
            )
        except Exception as error:
            return self._ambiguous(job_key, account_key, error)
        if not evidence_hash:
            return self._ambiguous(job_key, account_key, RuntimeError("missing evidence"))
        evidence_hash = evidence_hash.strip()
        try:
            assert_no_secrets(evidence_hash)
            provisioner.finalize_created_credential(
                credential_alias=account.credential_alias,
                exact_origin=self.auth._https_origin(
                    account.exact_origin,
                    error_message="ATS account origin must use HTTPS",
                ),
            )
        except Exception as error:
            return self._ambiguous(job_key, account_key, error)

        self.database.update_account_state(account_key, AccountState.SECURE_HANDOFF)
        self.database.record_job_event(
            job_key,
            EventType.ACCOUNT_ACTION_COMPLETED,
            {
                "account_key": account_key,
                "action": AuthAction.CREATE_ACCOUNT.value,
                "result": "verification_required",
                "evidence_hash": evidence_hash,
                "username_variant": selected_username,
            },
        )
        return AccountLifecycleResult(
            AccountLifecycleStatus.VERIFICATION_REQUIRED,
            False,
            "account registration completed; email verification is required",
            selected_username=selected_username,
            evidence_hash=evidence_hash,
        )

    def reset_password(
        self,
        *,
        job_key: str,
        account_key: str,
        approval_id: str,
        verification_request_id: str,
        provisioner: CredentialProvisioner,
        page: AccountActionPage,
    ) -> AccountLifecycleResult:
        _, account = self.auth.require_matching_job_account(job_key, account_key)
        self.auth._assert_exact_origin(page.url, account.exact_origin)
        self._require_completed_verification(
            verification_request_id,
            job_key=job_key,
            account_key=account_key,
        )
        blocked = self._preflight(provisioner, page)
        if blocked is not None:
            return blocked

        self.auth.consume_action(
            approval_id=approval_id,
            job_key=job_key,
            account_key=account_key,
            action=AuthAction.RESET_PASSWORD,
            page_url=page.url,
        )
        try:
            provisioner.rotate_and_inject(
                credential_alias=account.credential_alias,
                sink=page,
            )
            evidence_hash = page.submit_account_action(AuthAction.RESET_PASSWORD)
        except Exception as error:
            return self._ambiguous(job_key, account_key, error)
        if not evidence_hash:
            return self._ambiguous(job_key, account_key, RuntimeError("missing evidence"))
        evidence_hash = evidence_hash.strip()
        try:
            assert_no_secrets(evidence_hash)
        except Exception as error:
            return self._ambiguous(job_key, account_key, error)

        self.database.update_account_state(account_key, AccountState.SECURE_HANDOFF)
        self.database.record_job_event(
            job_key,
            EventType.ACCOUNT_ACTION_COMPLETED,
            {
                "account_key": account_key,
                "action": AuthAction.RESET_PASSWORD.value,
                "result": "password_rotated",
                "evidence_hash": evidence_hash,
            },
        )
        return AccountLifecycleResult(
            AccountLifecycleStatus.COMPLETED,
            False,
            "password reset completed and the credential remains in 1Password",
            evidence_hash=evidence_hash,
        )

    def _preflight(
        self,
        provisioner: CredentialProvisioner,
        page: AccountActionPage,
    ) -> AccountLifecycleResult | None:
        challenge = page.challenge_category()
        if challenge:
            return AccountLifecycleResult(
                AccountLifecycleStatus.USER_ACTION_REQUIRED,
                True,
                f"manual resolution required for {challenge}",
            )
        ready, _ = provisioner.readiness()
        if not ready:
            return AccountLifecycleResult(
                AccountLifecycleStatus.PROVIDER_UNAVAILABLE,
                True,
                "1Password is unavailable; no account action was attempted",
            )
        return None

    def _select_username(self, page: AccountActionPage) -> str:
        for candidate in self.username_policy.candidates():
            if page.username_available(candidate):
                return candidate
        return ""

    def _require_completed_verification(
        self,
        request_id: str,
        *,
        job_key: str,
        account_key: str,
    ) -> None:
        checkpoint = self.database.get_verification_checkpoint(request_id)
        if (
            checkpoint is None
            or checkpoint.job_key != job_key
            or checkpoint.account_key != account_key
            or checkpoint.state is not VerificationState.COMPLETED
        ):
            raise SecureAuthError(
                "password reset requires one completed matching Outlook verification"
            )

    def _ambiguous(
        self,
        job_key: str,
        account_key: str,
        error: Exception,
    ) -> AccountLifecycleResult:
        self.database.update_account_state(account_key, AccountState.LOCKED_OR_MFA_REQUIRED)
        self.database.record_job_event(
            job_key,
            EventType.ACCOUNT_ACTION_AMBIGUOUS,
            {
                "account_key": account_key,
                "result": "manual_reconciliation_required",
                "error_category": type(error).__name__,
            },
        )
        return AccountLifecycleResult(
            AccountLifecycleStatus.AMBIGUOUS,
            True,
            "account action outcome is ambiguous; automatic retry is prohibited",
        )
