from __future__ import annotations

from dataclasses import dataclass, field

from .auth import SecureAuthService
from .authorization import CampaignAuthorizationService
from .database import DatabaseError, WorkflowDatabase
from .enums import AuthAction, CampaignAction
from .security import assert_no_secrets
from .service import WorkflowService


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
        self.campaigns = CampaignAuthorizationService(database)
        self.workflow = WorkflowService(database)
        self.database.initialize()

    def application_status(self, job_key: str) -> SafeToolEnvelope:
        job = self.database.get_job(job_key)
        if job is None:
            raise DatabaseError(f"job not found: {job_key}")
        checkpoint = self.database.get_browser_checkpoint(job_key)
        next_action = {
            "auth_pending": "resume_after_user_action",
            "prepared": "request_submission_action",
            "approval_pending": "approve_or_resume_submission",
            "submission_unknown": "manual_reconciliation",
            "submitted": "none",
        }.get(job.state.value, "continue_workflow")
        requires_user_action = job.state.value in {
            "auth_pending",
            "blocked",
            "submission_unknown",
        }
        return SafeToolEnvelope(
            ok=True,
            operation="application_status",
            job_key=job_key,
            state=job.state.value,
            requires_user_action=requires_user_action,
            next_action=next_action,
            safe_details={
                "ats_platform": job.offer.ats_platform,
                "checkpoint_state": checkpoint.state if checkpoint else "missing",
                "checkpoint_phase": checkpoint.phase if checkpoint else "",
                "completed_field_count": len(checkpoint.completed_fields) if checkpoint else 0,
                "automatic_retry_allowed": job.state.value
                not in {"submission_unknown", "submitted"},
            },
        )

    def request_submission_action(
        self,
        *,
        job_key: str,
        ttl_minutes: int = 30,
    ) -> SafeToolEnvelope:
        approval_id = self.workflow.request_submission_approval(job_key, ttl_minutes)
        return SafeToolEnvelope(
            ok=True,
            operation="request_submission_action",
            job_key=job_key,
            state="approval_pending",
            requires_user_action=True,
            next_action="approve_submission_action",
            safe_details={
                "approval_id": approval_id,
                "action": "submit_application",
            },
        )

    def approve_submission_action(
        self,
        *,
        job_key: str,
        approval_id: str,
    ) -> SafeToolEnvelope:
        approval = self.database.get_submission_approval(approval_id)
        if (
            approval is None
            or approval.job_key != job_key
            or approval.action != "submit_application"
        ):
            raise DatabaseError("submission approval was not found for this job")
        self.workflow.approve_submission(approval_id)
        return SafeToolEnvelope(
            ok=True,
            operation="approve_submission_action",
            job_key=job_key,
            state="approved",
            requires_user_action=False,
            next_action="resume_local_submission",
            safe_details={
                "approval_id": approval_id,
                "action": "submit_application",
            },
        )

    def auth_status(self, job_key: str, account_key: str) -> SafeToolEnvelope:
        job, account = self.auth.require_matching_job_account(job_key, account_key)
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

    def request_campaign_authorization(
        self,
        *,
        label: str,
        actions: list[str],
        countries: list[str],
        platforms: list[str],
        ttl_days: int = 30,
    ) -> SafeToolEnvelope:
        authorization_id = self.campaigns.request(
            label=label,
            actions=tuple(CampaignAction(item) for item in actions),
            countries=tuple(countries),
            platforms=tuple(platforms),
            ttl_days=ttl_days,
        )
        return SafeToolEnvelope(
            ok=True,
            operation="request_campaign_authorization",
            job_key="",
            state="pending",
            requires_user_action=True,
            next_action="approve_campaign_authorization",
            safe_details={
                "authorization_id": authorization_id,
                "label": label,
                "actions": actions,
                "countries": countries,
                "platforms": platforms,
                "ttl_days": ttl_days,
            },
        )

    def approve_campaign_authorization(
        self, authorization_id: str
    ) -> SafeToolEnvelope:
        self.campaigns.approve(authorization_id)
        authorization = self.database.get_campaign_authorization(authorization_id)
        if authorization is None:  # defensive: approval requires an existing row
            raise DatabaseError("campaign authorization disappeared after approval")
        return SafeToolEnvelope(
            ok=True,
            operation="approve_campaign_authorization",
            job_key="",
            state="active",
            requires_user_action=False,
            next_action="autonomous_campaign_actions",
            safe_details={
                "authorization_id": authorization_id,
                "expires_at": authorization.expires_at,
            },
        )

    def authorize_auth_action(
        self,
        *,
        authorization_id: str,
        job_key: str,
        account_key: str,
        action: str,
        ttl_minutes: int = 30,
    ) -> SafeToolEnvelope:
        parsed_action = AuthAction(action)
        approval_id = self.campaigns.authorize_auth_action(
            authorization_id=authorization_id,
            job_key=job_key,
            account_key=account_key,
            action=parsed_action,
            ttl_minutes=ttl_minutes,
        )
        return SafeToolEnvelope(
            ok=True,
            operation="authorize_auth_action",
            job_key=job_key,
            state="approved",
            requires_user_action=False,
            next_action="secure_local_handoff",
            safe_details={
                "authorization_id": authorization_id,
                "approval_id": approval_id,
                "account_key": account_key,
                "action": parsed_action.value,
            },
        )

    def authorize_submission_action(
        self,
        *,
        authorization_id: str,
        job_key: str,
        ttl_minutes: int = 30,
    ) -> SafeToolEnvelope:
        approval_id = self.campaigns.authorize_submission(
            authorization_id=authorization_id,
            job_key=job_key,
            ttl_minutes=ttl_minutes,
        )
        return SafeToolEnvelope(
            ok=True,
            operation="authorize_submission_action",
            job_key=job_key,
            state="approved",
            requires_user_action=False,
            next_action="resume_local_submission",
            safe_details={
                "authorization_id": authorization_id,
                "approval_id": approval_id,
                "action": CampaignAction.SUBMIT_APPLICATION.value,
            },
        )
