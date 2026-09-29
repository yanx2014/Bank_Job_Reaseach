from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol


class AuthOperationStatus(StrEnum):
    CREDENTIALS_ENTERED = "credentials_entered"
    VERIFICATION_MATERIAL_ENTERED = "verification_material_entered"
    PENDING = "pending"
    AMBIGUOUS = "ambiguous"
    USER_ACTION_REQUIRED = "user_action_required"
    EXPIRED = "expired"
    BLOCKED = "blocked"


class AccountExistenceStatus(StrEnum):
    EXISTING_ACCOUNT = "existing_account"
    NOT_PROVEN = "not_proven"
    AMBIGUOUS = "ambiguous"
    BLOCKED = "blocked"


@dataclass(frozen=True, slots=True)
class AuthOperationResult:
    status: AuthOperationStatus
    requires_user_action: bool
    safe_reason: str
    evidence_hash: str = ""

    def as_dict(self) -> dict[str, object]:
        return {
            "status": self.status.value,
            "requires_user_action": self.requires_user_action,
            "safe_reason": self.safe_reason,
            "evidence_hash": self.evidence_hash,
        }


@dataclass(frozen=True, slots=True)
class VerificationRequest:
    request_id: str
    job_key: str
    account_key: str
    exact_origin: str
    mailbox_account: str
    sender_domain: str
    reference_token: str
    requested_after: str
    expires_at: str
    allowed_link_hosts: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class PasswordRecoveryProbeRequest:
    mailbox_account: str
    exact_origin: str
    sender_domains: tuple[str, ...]
    subject_markers: tuple[str, ...]
    requested_after: str
    expires_at: str


@dataclass(frozen=True, slots=True)
class PasswordRecoveryObservation:
    status: AccountExistenceStatus
    requires_user_action: bool
    safe_reason: str
    evidence_hash: str = ""

    def as_dict(self) -> dict[str, object]:
        return {
            "status": self.status.value,
            "requires_user_action": self.requires_user_action,
            "safe_reason": self.safe_reason,
            "evidence_hash": self.evidence_hash,
        }


class SecretInputSink(Protocol):
    @property
    def url(self) -> str: ...

    def enter_credentials(self, username: str, password: str) -> None: ...

    def enter_verification_code(self, code: str) -> None: ...

    def navigate_verification_link(self, url: str) -> None: ...


class GeneratedCredentialSink(Protocol):
    @property
    def url(self) -> str: ...

    def enter_generated_credentials(
        self,
        login_identifier: str,
        password: str,
        *,
        identifier_required: bool,
    ) -> None: ...


class CredentialInjector(Protocol):
    def inject(self, credential_alias: str, sink: SecretInputSink) -> None: ...


class CredentialProvisioner(Protocol):
    def readiness(self) -> tuple[bool, str]: ...

    def create_and_inject(
        self,
        *,
        credential_alias: str,
        exact_origin: str,
        login_identifier: str,
        sink: GeneratedCredentialSink,
    ) -> None: ...

    def finalize_created_credential(
        self,
        *,
        credential_alias: str,
        exact_origin: str,
    ) -> None: ...

    def discard_created_credential(
        self,
        *,
        credential_alias: str,
    ) -> None: ...

    def rotate_and_inject(
        self,
        *,
        credential_alias: str,
        sink: GeneratedCredentialSink,
    ) -> None: ...


class VerificationResolver(Protocol):
    def resolve(
        self, request: VerificationRequest, sink: SecretInputSink
    ) -> AuthOperationResult: ...
