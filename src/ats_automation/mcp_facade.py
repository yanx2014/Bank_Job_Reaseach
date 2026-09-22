from __future__ import annotations

from dataclasses import dataclass, field

from .auth import SecureAuthService
from .database import DatabaseError, WorkflowDatabase
from .enums import AuthAction
from .security import assert_no_secrets


@dataclass(frozen=True, slots=True)
class SafeToolEnvelope:
    ok: bool
    operation: str
    job_key: str
    state: str
    requires_user_action: bool
    next_action: str = ""
    safe_details: dict[str, object] = field(default_factory=dict)
    error_code: str = ""

    def as_dict(self) -> dict[str, object]:
        payload = {
            "ok": self.ok,
            "operation": self.operation,
            "job_key": self.job_key,
            "state": self.state,
            "requires_user_action": self.requires_user_action,
            "next_action": self.next_action,
            "safe_details": self.safe_details,
            "error_code": self.error_code,
        }
        assert_no_secrets(payload)
        return payload


class SafeMcpFacade:
    """ChatGPT-visible operations. No method accepts or returns secret material."""

    def __init__(self, database: WorkflowDatabase) -> None:
        self.database = database
        self.auth = SecureAuthService(database)
        self.database.initialize()

    def auth_status(self, job_key: str, account_key: str) -> SafeToolEnvelope:
        job = self.database.get_job(job_key)
        account = self.database.get_account(account_key)
        if job is None or account is None:
            raise DatabaseError("job or ATS account metadata was not found")
        return SafeToolEnvelope(
            ok=True,
            operation="auth_status",
            job_key=job_key,
            state=job.state.value,
            requires_user_action=account.state.value
            in {"account_creation_pending", "reset_requested", "locked_or_mfa_required"},
            next_action="secure_local_handoff",
            safe_details={
                "account_key": account_key,
                "account_state": account.state.value,
                "exact_origin": account.exact_origin,
                "provider": "1password",
                "verification_channel": account.verification_channel,
            },
        )

    def request_auth_action(
        self,
        *,
        job_key: str,
        account_key: str,
        action: str,
        ttl_minutes: int = 30,
    ) -> SafeToolEnvelope:
        parsed_action = AuthAction(action)
        approval_id = self.auth.request_action(
            job_key=job_key,
            account_key=account_key,
            action=parsed_action,
            ttl_minutes=ttl_minutes,
        )
        return SafeToolEnvelope(
            ok=True,
            operation="request_auth_action",
            job_key=job_key,
            state="approval_pending",
            requires_user_action=True,
            next_action="approve_auth_action",
            safe_details={
                "approval_id": approval_id,
                "account_key": account_key,
                "action": parsed_action.value,
            },
        )

    def approve_auth_action(self, approval_id: str) -> SafeToolEnvelope:
        approval = self.database.get_auth_action_approval(approval_id)
        if approval is None:
            raise DatabaseError(f"auth approval not found: {approval_id}")
        self.auth.approve_action(approval_id)
        return SafeToolEnvelope(
            ok=True,
            operation="approve_auth_action",
            job_key=approval.job_key,
            state="approved",
            requires_user_action=False,
            next_action="secure_local_handoff",
            safe_details={
                "approval_id": approval_id,
                "account_key": approval.account_key,
                "action": approval.action.value,
            },
        )
