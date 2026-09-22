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


class EventType(StrEnum):
    JOB_REGISTERED = "job_registered"
    LEGACY_IMPORTED = "legacy_imported"
    STATE_TRANSITIONED = "state_transitioned"
    APPROVAL_REQUESTED = "approval_requested"
    APPROVAL_GRANTED = "approval_granted"
    APPROVAL_CONSUMED = "approval_consumed"
    ACCOUNT_METADATA_UPDATED = "account_metadata_updated"
    FIELD_PATTERN_OBSERVED = "field_pattern_observed"
    BROWSER_CHECKPOINTED = "browser_checkpointed"
    BROWSER_PREPARED = "browser_prepared"
    BROWSER_PAUSED = "browser_paused"
    BROWSER_RECONCILED = "browser_reconciled"
    TABS_CLOSED = "tabs_closed"


class ApprovalStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    CONSUMED = "consumed"
    REJECTED = "rejected"
    EXPIRED = "expired"
