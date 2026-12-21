"""PreToolUse dispatch for the project-owned account MCP client."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def main():
    """Use the approved CSV and one-use hook binding, denying malformed events."""
    try:
        from ats_automation.search.mcp_hook_policy import InventoryApprovals, pre_tool_use
        from ats_automation.search.platform_access import PlatformAccess
        event = json.load(sys.stdin)
        approvals = InventoryApprovals(ROOT / "runtime/private/search/mcp_hook_approvals.sqlite3")
        result = pre_tool_use(event, PlatformAccess(ROOT), approvals)
    except Exception:
        result = {"decision": "block", "reason": "authorization_unavailable"}
    print(json.dumps(result))


if __name__ == "__main__":
    main()