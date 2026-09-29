from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .username_policy import UsernamePolicy


@dataclass(frozen=True, slots=True)
class AuthPolicy:
    credential_alias_prefix: str
    service_account_env: str
    mailbox_account: str
    graph_client_id_env: str
    graph_authority: str
    graph_scopes: tuple[str, ...]
    verification_lookback_minutes: int
    verification_ttl_minutes: int
    action_approval_ttl_minutes: int
    candidate_email: str = "yann.brou222@outlook.com"
    username_base: str = "yannebrou"
    username_fallback_suffix: str = "_"
    username_fallback_attempts: int = 3
    password_generator: str = "1password"

    def username_policy(self) -> UsernamePolicy:
        return UsernamePolicy(
            base=self.username_base,
            suffix=self.username_fallback_suffix,
            fallback_attempts=self.username_fallback_attempts,
        )

    @classmethod
    def from_file(cls, path: str | Path) -> AuthPolicy:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(
            credential_alias_prefix=str(payload["credential_alias_prefix"]),
            service_account_env=str(payload["service_account_env"]),
            mailbox_account=str(payload["mailbox_account"]),
            graph_client_id_env=str(payload["graph_client_id_env"]),
            graph_authority=str(payload["graph_authority"]),
            graph_scopes=tuple(str(item) for item in payload["graph_scopes"]),
            verification_lookback_minutes=int(payload["verification_lookback_minutes"]),
            verification_ttl_minutes=int(payload["verification_ttl_minutes"]),
            action_approval_ttl_minutes=int(payload["action_approval_ttl_minutes"]),
            candidate_email=str(
                payload.get("candidate_email", "yann.brou222@outlook.com")
            ),
            username_base=str(payload.get("username_base", "yannebrou")),
            username_fallback_suffix=str(
                payload.get("username_fallback_suffix", "_")
            ),
            username_fallback_attempts=int(
                payload.get("username_fallback_attempts", 3)
            ),
            password_generator=str(payload.get("password_generator", "1password")),
        )
