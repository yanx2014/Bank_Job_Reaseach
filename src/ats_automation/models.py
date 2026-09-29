from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .enums import (
    AccountState,
    ApplicationState,
    ApprovalStatus,
    AuthAction,
    CampaignAction,
    CampaignAuthorizationStatus,
    VerificationState,
)


@dataclass(frozen=True, slots=True)
class JobOffer:
    source: str
    employer: str
    title: str
    country: str
    source_job_id: str = ""
    source_url: str = ""
    application_url: str = ""
    ats_platform: str = "unknown"
    language: str = "unknown"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class AccountMetadata:
    ats_platform: str
    exact_origin: str
    employer: str
    account_identifier_hint: str
    credential_alias: str
    state: AccountState = AccountState.UNKNOWN
    verification_channel: str = "outlook"
    notes: str = ""


@dataclass(frozen=True, slots=True)
class FieldPattern:
    ats_platform: str
    employer_domain: str
    normalized_label: str
    input_type: str
    answer_key: str
    options_hash: str = ""
    evidence_reference: str = ""


@dataclass(frozen=True, slots=True)
class JobRecord:
    job_key: str
    state: ApplicationState
    offer: JobOffer
    created_at: str
    updated_at: str


@dataclass(frozen=True, slots=True)
class BrowserCheckpoint:
    job_key: str
    adapter: str
    origin: str
    page_url: str
    phase: str
    form_fingerprint: str
    completed_fields: tuple[str, ...]
    answer_fingerprints: dict[str, str]
    state: str
    last_error_category: str
    updated_at: str


@dataclass(frozen=True, slots=True)
class AuthActionApproval:
    approval_id: str
    job_key: str
    account_key: str
    exact_origin: str
    action: AuthAction
    status: str
    created_at: str
    expires_at: str
    approved_at: str = ""
    consumed_at: str = ""


@dataclass(frozen=True, slots=True)
class CampaignAuthorization:
    authorization_id: str
    label: str
    status: CampaignAuthorizationStatus
    allowed_actions: tuple[CampaignAction, ...]
    allowed_countries: tuple[str, ...]
    allowed_platforms: tuple[str, ...]
    created_at: str
    expires_at: str
    approved_at: str = ""
    revoked_at: str = ""


@dataclass(frozen=True, slots=True)
class SubmissionApproval:
    approval_id: str
    job_key: str
    action: str
    status: ApprovalStatus
    created_at: str
    expires_at: str
    approved_at: str = ""
    consumed_at: str = ""


@dataclass(frozen=True, slots=True)
class VerificationCheckpoint:
    request_id: str
    job_key: str
    account_key: str
    exact_origin: str
    sender_domain: str
    reference_hash: str
    requested_after: str
    expires_at: str
    state: VerificationState
    evidence_hash: str
    updated_at: str
