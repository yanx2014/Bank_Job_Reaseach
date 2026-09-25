from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class BrowserPolicy:
    user_data_dir: str
    allowed_origins: tuple[str, ...]
    allowed_host_suffixes: tuple[str, ...]
    runtime_engine: str = "seleniumbase_playwright"
    headed_by_default: bool = True
    manual_captcha_timeout_seconds: int = 1800
    captcha_poll_interval_seconds: float = 2.0
    notify_on_captcha: bool = True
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
            runtime_engine=str(payload.get("runtime_engine", "seleniumbase_playwright")),
            headed_by_default=bool(payload.get("headed_by_default", True)),
            manual_captcha_timeout_seconds=int(
                payload.get("manual_captcha_timeout_seconds", 1800)
            ),
            captcha_poll_interval_seconds=float(
                payload.get("captcha_poll_interval_seconds", 2.0)
            ),
            notify_on_captcha=bool(payload.get("notify_on_captcha", True)),
            timeout_ms=int(payload.get("timeout_ms", 30000)),
            close_runtime_on_exit=bool(payload.get("close_runtime_on_exit", True)),
        )

