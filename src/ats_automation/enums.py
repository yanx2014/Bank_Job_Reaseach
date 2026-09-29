from __future__ import annotations

from enum import StrEnum


class ApplicationState(StrEnum):
    DISCOVERED = "discovered"
    SCREENED = "screened"
    ELIGIBLE = "eligible"
    PREPARING = "preparing"
    AUTH_PENDING = "auth_pending"
    PREPARED = "prepared"
    APPROVAL_PENDING = "approval_pending"
    SUBMITTING = "submitting"
    SUBMISSION_UNKNOWN = "submission_unknown"
    SUBMITTED = "submitted"
    BLOCKED = "blocked"
    FAILED = "failed"
    WITHDRAWN = "withdrawn"


class AccountState(StrEnum):
    UNKNOWN = "unknown"
    LOOKUP = "lookup"
    AUTHENTICATED = "authenticated"
    ACCOUNT_CREATION_PENDING = "account_creation_pending"
    RESET_REQUESTED = "reset_requested"
    SECURE_HANDOFF = "secure_handoff"
    LOCKED_OR_MFA_REQUIRED = "locked_or_mfa_required"


class AuthAction(StrEnum):
    CREATE_ACCOUNT = "create_account"
    RESET_PASSWORD = "reset_password"


class CampaignAction(StrEnum):
    CREATE_ACCOUNT = "create_account"
    RESET_PASSWORD = "reset_password"
    SUBMIT_APPLICATION = "submit_application"


class CampaignAuthorizationStatus(StrEnum):
    PENDING = "pending"
    ACTIVE = "active"
    REVOKED = "revoked"
    EXPIRED = "expired"


class VerificationState(StrEnum):
    PENDING = "pending"
    COMPLETED = "completed"
    AMBIGUOUS = "ambiguous"
    EXPIRED = "expired"
    USER_ACTION_REQUIRED = "user_action_required"


class EventType(StrEnum):
    JOB_REGISTERED = "job_registered"
    LEGACY_IMPORTED = "legacy_imported"
    STATE_TRANSITIONED = "state_transitioned"
    APPROVAL_REQUESTED = "approval_requested"
    APPROVAL_GRANTED = "approval_granted"
    APPROVAL_CONSUMED = "approval_consumed"
    SUBMISSION_ATTEMPTED = "submission_attempted"
    SUBMISSION_AMBIGUOUS = "submission_ambiguous"
    ACCOUNT_METADATA_UPDATED = "account_metadata_updated"
    FIELD_PATTERN_OBSERVED = "field_pattern_observed"
    BROWSER_CHECKPOINTED = "browser_checkpointed"
    BROWSER_PREPARED = "browser_prepared"
    BROWSER_PAUSED = "browser_paused"
    BROWSER_RECONCILED = "browser_reconciled"
    TABS_CLOSED = "tabs_closed"
    AUTH_ACTION_REQUESTED = "auth_action_requested"
    AUTH_ACTION_APPROVED = "auth_action_approved"
    AUTH_ACTION_CONSUMED = "auth_action_consumed"
    CREDENTIAL_HANDOFF_COMPLETED = "credential_handoff_completed"
    VERIFICATION_REQUESTED = "verification_requested"
    VERIFICATION_COMPLETED = "verification_completed"
    VERIFICATION_PAUSED = "verification_paused"
    ACCOUNT_ACTION_COMPLETED = "account_action_completed"
    ACCOUNT_ACTION_AMBIGUOUS = "account_action_ambiguous"
    USERNAME_SELECTION_BLOCKED = "username_selection_blocked"
    CAMPAIGN_ACTION_DELEGATED = "campaign_action_delegated"


class ApprovalStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    CONSUMED = "consumed"
    REJECTED = "rejected"
    EXPIRED = "expired"
