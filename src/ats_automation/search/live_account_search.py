"""Bounded live acceptance command for the project-owned account MCP client."""
from __future__ import annotations

import tomllib
import sys
from pathlib import Path

from .account_mcp_client import AccountMcpError, account_mcp_stdio
from .adapters.authenticated_search_session import observe_search_target
from .adapters.source_receipt import SourceReceiptPort
from .catalog import load_catalog, select_companies
from .platform_access import PlatformAccess
from .query_plan import load_query_policy, planned_targets


def configured_paths(root: Path) -> tuple[Path, Path]:
    """Use only the canonical project entry and reviewed local launch arguments."""
    configuration = tomllib.loads((root / ".codex/config.toml").read_text(encoding="utf-8"))
    entry = configuration["mcp_servers"]["application_accounts"]
    if entry.get("enabled", True) is not True:
        raise ValueError("account_mcp_connection_disabled")
    command_value = entry.get("command")
    if not isinstance(command_value, str):
        raise ValueError("account_mcp_configuration_invalid")
    command = Path(command_value)
    project_python = root / ".venv" / ("Scripts/python.exe" if command.suffix == ".exe" else "bin/python")
    if not command.is_absolute() or command.resolve() != project_python.resolve():
        raise ValueError("account_mcp_configuration_invalid")
    args = entry["args"]
    if (not isinstance(args, list) or len(args) != 8
            or args[:2] != ["-m", "ats_automation.search.account_mcp_facade"]
            or args[2] != "--root" or Path(args[3]).resolve() != root
            or args[4] != "--executable" or args[6] != "--server-script"):
        raise ValueError("account_mcp_configuration_invalid")
    executable, script = Path(args[5]), Path(args[7])
    expected_script = root.parent / "AI_Application_MCP_Servers/accounts_connection/server.py"
    # The reviewed Windows host uses the pre-existing Python 3.14 install.
    # Other environments may use the project interpreter with the MCP extra.
    reviewed_python = {Path(sys.executable).resolve()}
    if sys.platform == "win32":
        reviewed_python.add(Path("C:/Python314/python.exe").resolve())
    if (not executable.is_absolute() or not script.is_absolute()
            or script.resolve() != expected_script.absolute()
            or not executable.is_file() or not script.is_file()
            or executable.resolve() not in reviewed_python):
        raise ValueError("account_mcp_entrypoint_unavailable")
    return executable, script


async def observe_configured_target(root: Path, platform: str, market: str, target_id: str | None = None):
    """Select one exact planned search and observe it through an existing account.

    This is explicit client-only live verification, with independent CSV checks.
    It never selects a login method, registers an account or opens a user prompt.
    Native Codex hooks are separately verified on the exposed facade path.
    """
    root = root.resolve()
    access = PlatformAccess(root)
    try:
        directory = root / "runtime/private/search"
        rows = select_companies(load_catalog(access.catalog_path), count=None, names=(platform,))
        targets = [target for target in planned_targets(rows, load_query_policy(root))
                   if target["market"] == market and (target_id is None or target["id"] == target_id)]
        if not targets or (target_id is not None and len(targets) != 1):
            return {"status": "blocked", "reason": "approved_search_target_not_found"}
        target = targets[0]
        decision = access.authorize(platform, "open_session", target["url"])
        if not decision.allowed:
            return {"status": "blocked", "reason": decision.reason, "target_id": target["id"]}
        executable, script = configured_paths(root)
        async with account_mcp_stdio(access, executable=executable, server_script=script) as client:
            result = await observe_search_target(client, access, target,
                                                 SourceReceiptPort(directory / "source_receipts"))
        return {**result, "target_id": target["id"], "platform": platform, "market": market}
    except (OSError, ValueError, KeyError, TypeError, AccountMcpError):
        return {"status": "blocked", "reason": "account_mcp_observation_unavailable",
                "platform": platform, "market": market}