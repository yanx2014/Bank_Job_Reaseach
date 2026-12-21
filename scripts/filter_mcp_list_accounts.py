"""Codex PostToolUse entry point for scoped account inventory validation."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def main():
    """Block unexpected output without echoing any raw account metadata."""
    try:
        from ats_automation.search.mcp_hook_policy import InventoryApprovals, post_tool_use
        from ats_automation.search.platform_access import PlatformAccess
        event = json.load(sys.stdin)
        approvals = InventoryApprovals(ROOT / "runtime/private/search/mcp_hook_approvals.sqlite3")
        result = post_tool_use(event, PlatformAccess(ROOT), approvals)
    except Exception:
        result = {"decision": "block", "reason": "inventory_response_rejected"}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
