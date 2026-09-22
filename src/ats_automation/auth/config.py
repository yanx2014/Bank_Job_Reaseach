from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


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
        )
