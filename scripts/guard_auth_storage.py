"""Defense-in-depth PreToolUse guard for direct references to protected roots.

This lexical guard does not resolve or inspect the protected directories.
Service identity isolation and OS ACLs remain required for indirect access.
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata


PROTECTED = re.compile(r"ai.application.auth.(?:keys|tokens)", re.IGNORECASE)


def references_protected(value) -> bool:
    """Check nested string arguments including common escaped path forms."""
    if isinstance(value, str):
        normalized = unicodedata.normalize("NFKC", value)
        return bool(PROTECTED.search(normalized))
    if isinstance(value, dict):
        return any(references_protected(key) or references_protected(item)
                   for key, item in value.items())
    if isinstance(value, list):
        return any(references_protected(item) for item in value)
    return False


def guard(event: dict) -> dict:
    """Reject direct protected storage paths without inspecting their contents."""
    if event.get("hook_event_name") != "PreToolUse" or "tool_input" not in event:
        return {"decision": "block", "reason": "invalid_storage_guard_event"}
    if references_protected(event["tool_input"]):
        return {"decision": "block", "reason": "protected_authentication_storage"}
    return {}


if __name__ == "__main__":
    try:
        decision = guard(json.load(sys.stdin))
    except Exception:
        decision = {"decision": "block", "reason": "storage_guard_unavailable"}
    print(json.dumps(decision))
