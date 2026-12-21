"""Codex PreToolUse entry point for the approved-platform MCP policy."""
import json
import sys

def main():
    """Fail closed even if local policy dependencies are unavailable."""
    try:
        json.load(sys.stdin)
        # Source-only development must never dispatch against real storage.
        # A reviewed isolated broker registration will replace this gate.
        result = {"decision": "block", "reason": "isolated_mcp_service_not_accepted"}
    except Exception:
        result = {"decision": "block", "reason": "authorization_unavailable"}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
