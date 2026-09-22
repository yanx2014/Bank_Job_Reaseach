from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from typing import Any


class SecretDetectedError(ValueError):
    pass


_BLOCKED_KEY_PATTERNS = (
    re.compile(r"(^|_)(password|passwd|passphrase)($|_)"),
    re.compile(r"(^|_)(otp|one_time_code)($|_)"),
    re.compile(r"(^|_)(verification_code|reset_link|magic_link)($|_)"),
    re.compile(r"(^|_)(session_cookie|access_token|refresh_token|auth_token)($|_)"),
    re.compile(r"(^|_)(security_answer|private_key)($|_)"),
)

_SECRET_VALUE_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{16,}", re.IGNORECASE),
    re.compile(r"\b(?:ghp|github_pat|glpat)-?_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
    re.compile(r"(?:password|passwd|otp|verification[_ -]?code)\s*[:=]\s*\S+", re.IGNORECASE),
)


def _normalized_key(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")


def is_blocked_key(key: object) -> bool:
    normalized = _normalized_key(key)
    return any(pattern.search(normalized) for pattern in _BLOCKED_KEY_PATTERNS)


def contains_secret_text(value: str) -> bool:
    return any(pattern.search(value) for pattern in _SECRET_VALUE_PATTERNS)


def assert_no_secrets(value: Any, path: str = "$") -> None:
    if isinstance(value, Mapping):
        for key, child in value.items():
            if is_blocked_key(key):
                raise SecretDetectedError(f"secret-bearing field is forbidden at {path}.{key}")
            assert_no_secrets(child, f"{path}.{key}")
        return
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        for index, child in enumerate(value):
            assert_no_secrets(child, f"{path}[{index}]")
        return
    if isinstance(value, str) and contains_secret_text(value):
        raise SecretDetectedError(f"secret-like value is forbidden at {path}")


def redact(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {
            str(key): "[REDACTED]" if is_blocked_key(key) else redact(child)
            for key, child in value.items()
        }
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [redact(child) for child in value]
    if isinstance(value, str) and contains_secret_text(value):
        return "[REDACTED]"
    return value

