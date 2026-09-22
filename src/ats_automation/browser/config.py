from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class BrowserPolicy:
    user_data_dir: str
    allowed_origins: tuple[str, ...]
    allowed_host_suffixes: tuple[str, ...]
    timeout_ms: int = 30000
    close_runtime_on_exit: bool = True

    @classmethod
    def from_file(cls, path: str | Path) -> BrowserPolicy:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(
            user_data_dir=str(payload["user_data_dir"]),
            allowed_origins=tuple(str(item) for item in payload["allowed_origins"]),
            allowed_host_suffixes=tuple(
                str(item) for item in payload["allowed_host_suffixes"]
            ),
            timeout_ms=int(payload.get("timeout_ms", 30000)),
            close_runtime_on_exit=bool(payload.get("close_runtime_on_exit", True)),
        )

