from __future__ import annotations

from datetime import UTC, datetime, timedelta

from .auth import SecureAuthService
from .database import DatabaseError, WorkflowDatabase
from .enums import (
    AuthAction,
    CampaignAction,
    CampaignAuthorizationStatus,
)
from .service import WorkflowService


class CampaignAuthorizationError(RuntimeError):
    pass


_COUNTRY_ALIASES = {
    "france": "France",
    "fr": "France",
    "gb": "United Kingdom",
    "royaume-uni": "United Kingdom",
    "britain": "United Kingdom",
    "uk": "United Kingdom",
    "united kingdom": "United Kingdom",
    "great britain": "United Kingdom",
    "usa": "United States",
    "us": "United States",
    "united states": "United States",
    "united states of america": "United States",
    "luxembourg": "Luxembourg",
    "switzerland": "Switzerland",
    "suisse": "Switzerland",
}


def canonical_country(value: str) -> str:
    normalized = " ".join(value.casefold().split())
    try:
        return _COUNTRY_ALIASES[normalized]
    except KeyError as error:
        raise CampaignAuthorizationError(
            f"unsupported campaign country: {value!r}"
        ) from error


class CampaignAuthorizationService:
    """Convert one explicit campaign mandate into audited one-use approvals."""

    def __init__(self, database: WorkflowDatabase) -> None:
        self.database = database
        self.auth = SecureAuthService(database)
        self.workflow = WorkflowService(database)

    def request(
        self,
        *,
        label: str,
        actions: tuple[CampaignAction, ...],
        countries: tuple[str, ...],
        platforms: tuple[str, ...],
        ttl_days: int = 30,
    ) -> str:
        clean_label = " ".join(label.split())
        if not clean_label or len(clean_label) > 120:
            raise CampaignAuthorizationError(
                "campaign authorization label must contain 1 to 120 characters"
            )
        if ttl_days < 1 or ttl_days > 90:
            raise CampaignAuthorizationError(
                "campaign authorization lifetime must be between 1 and 90 days"
            )
        normalized_actions = tuple(sorted(set(actions), key=lambda item: item.value))
        if not normalized_actions:
            raise CampaignAuthorizationError("at least one campaign action is required")
        normalized_countries = tuple(sorted({canonical_country(item) for item in countries}))
        if not normalized_countries:
            raise CampaignAuthorizationError("at least one campaign country is required")
        normalized_platforms = tuple(
            sorted({" ".join(item.split()) for item in platforms if item.strip()})
        )
        if not normalized_platforms:
            raise CampaignAuthorizationError("at least one ATS platform is required")
        expires_at = (
            datetime.now(UTC) + timedelta(days=ttl_days)
        ).replace(microsecond=0).isoformat().replace("+00:00", "Z")
        return self.database.create_campaign_authorization(
            label=clean_label,
            allowed_actions=normalized_actions,
            allowed_countries=normalized_countries,
            allowed_platforms=normalized_platforms,
            expires_at=expires_at,
        )

    def approve(self, authorization_id: str) -> None:
        self.database.approve_campaign_authorization(authorization_id)

    def revoke(self, authorization_id: str) -> None:
        self.database.revoke_campaign_authorization(authorization_id)

    def authorize_auth_action(
        self,
        *,
        authorization_id: str,
        job_key: str,
        account_key: str,
        action: AuthAction,
        ttl_minutes: int = 30,
    ) -> str:
        campaign_action = CampaignAction(action.value)
        job, account = self.auth.require_matching_job_account(job_key, account_key)
        self._require_scope(
            authorization_id,
            action=campaign_action,
            country=job.offer.country,
            platform=job.offer.ats_platform or account.ats_platform,
        )
        approval_id = self.auth.request_action(
            job_key=job_key,
            account_key=account_key,
            action=action,
            ttl_minutes=ttl_minutes,
        )
        self.auth.approve_action(approval_id)
        self.database.record_delegated_approval(
            approval_id=approval_id,
            authorization_id=authorization_id,
            job_key=job_key,
            account_key=account_key,
            exact_origin=account.exact_origin,
            action=campaign_action,
        )
        return approval_id

    def authorize_submission(
        self,
        *,
        authorization_id: str,
        job_key: str,
        ttl_minutes: int = 30,
    ) -> str:
        job = self.database.get_job(job_key)
        if job is None:
            raise DatabaseError(f"job not found: {job_key}")
        origin = SecureAuthService._https_origin(
            job.offer.application_url,
            error_message="job application URL must use HTTPS",
        )
        self._require_scope(
            authorization_id,
            action=CampaignAction.SUBMIT_APPLICATION,
            country=job.offer.country,
            platform=job.offer.ats_platform,
        )
        approval_id = self.workflow.request_submission_approval(job_key, ttl_minutes)
        self.workflow.approve_submission(approval_id)
        self.database.record_delegated_approval(
            approval_id=approval_id,
            authorization_id=authorization_id,
            job_key=job_key,
            account_key="",
            exact_origin=origin,
            action=CampaignAction.SUBMIT_APPLICATION,
        )
        return approval_id

    def _require_scope(
        self,
        authorization_id: str,
        *,
        action: CampaignAction,
        country: str,
        platform: str,
    ) -> None:
        authorization = self.database.get_campaign_authorization(authorization_id)
        if authorization is None:
            raise CampaignAuthorizationError("campaign authorization was not found")
        now = datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
        if authorization.status is not CampaignAuthorizationStatus.ACTIVE:
            raise CampaignAuthorizationError("campaign authorization is not active")
        if authorization.expires_at <= now:
            raise CampaignAuthorizationError("campaign authorization has expired")
        if action not in authorization.allowed_actions:
            raise CampaignAuthorizationError("action is outside campaign authorization scope")
        if canonical_country(country) not in authorization.allowed_countries:
            raise CampaignAuthorizationError("country is outside campaign authorization scope")
        normalized_platforms = {
            " ".join(item.casefold().split()) for item in authorization.allowed_platforms
        }
        if " ".join(platform.casefold().split()) not in normalized_platforms:
            raise CampaignAuthorizationError("ATS platform is outside campaign scope")
