"""Project-owned MCP facade for the unchanged external account tools.

The facade opens one persistent MCP connection for its own lifetime.
Only typed scoped operations and sanitized responses are exposed to Codex.
"""
from __future__ import annotations

import argparse
import json
from contextlib import asynccontextmanager
from pathlib import Path

from .account_mcp_client import AccountMcpClient, AccountMcpError, SessionScope, account_mcp_stdio
from mcp.server.fastmcp import Context

from .platform_access import PlatformAccess


def create_facade(client_context):
    """Construct an isolated facade with an injected async transport context.

    No external account tool is invoked during schema discovery or import.
    Caller-owned context must provide a distinct connection for this worker.
    """
    from mcp.server.fastmcp import FastMCP

    @asynccontextmanager
    async def lifespan(_server):
        # Enter and exit the persistent MCP stream in the same lifespan task.
        async with client_context() as client:
            yield client

    server = FastMCP("application_accounts", lifespan=lifespan)

    def client(ctx: Context) -> AccountMcpClient:
        return ctx.request_context.lifespan_context

    async def safe_call(operation, *args, **kwargs) -> str:
        try:
            value = await operation(*args, **kwargs)
        except AccountMcpError as exc:
            value = {"status": "error", "error_code": str(exc), "retryable": False, "reason": ""}
        except Exception:
            value = {"status": "error", "error_code": "account_client_failure",
                     "retryable": False, "reason": ""}
        return json.dumps(value, sort_keys=True)

    def scoped(c: AccountMcpClient, session_id: str, platform: str, revision: str,
               current_url: str | None = None) -> SessionScope:
        scope = c.session_scope(session_id)
        if (scope.platform != platform or scope.revision != revision
                or (current_url is not None and current_url != scope.current_url)):
            raise AccountMcpError("session_scope_mismatch")
        return scope

    @server.tool()
    async def list_accounts(platform: str, expected_revision: str, ctx: Context) -> str:
        """Return only opaque accounts for the explicitly authorized platform."""
        return await safe_call(client(ctx).list_accounts, platform, expected_revision)

    @server.tool()
    async def connect_account(platform: str, url: str, expected_revision: str, ctx: Context,
                              extra_origins: list[str] | None = None, timeout_seconds: int = 300) -> str:
        """Request user authentication through the existing external account tool."""
        return await safe_call(client(ctx).connect_account, platform, url, expected_revision,
                               extra_origins=tuple(extra_origins or ()), timeout_seconds=timeout_seconds)

    @server.tool()
    async def open_session(platform: str, account_alias: str, url: str, expected_revision: str,
                           ctx: Context, headless: bool = True) -> str:
        """Open a scoped external browser and return an opaque owned handle."""
        return await safe_call(client(ctx).open_session, platform, account_alias, url,
                               expected_revision, headless=headless)

    @server.tool()
    async def session_navigate(platform: str, expected_revision: str, session_id: str,
                               current_url: str, url: str, ctx: Context) -> str:
        """Navigate an owned session only to an approved exact target."""
        c = client(ctx)
        async def run():
            scope = scoped(c, session_id, platform, expected_revision, current_url)
            return await c.session_navigate(session_id, url, expected_scope=scope)
        return await safe_call(run)

    @server.tool()
    async def session_status(platform: str, expected_revision: str, session_id: str,
                                current_url: str, ctx: Context) -> str:
        """Inspect lifecycle of an owned session; never expose raw account metadata or claim page content."""
        c = client(ctx)
        async def run():
            scope = scoped(c, session_id, platform, expected_revision, current_url)
            return await c.session_status(session_id, expected_scope=scope)
        return await safe_call(run)

    @server.tool()
    async def list_sessions(platform: str, expected_revision: str, ctx: Context) -> str:
        """List only scoped owned session references projected from the external inventory."""
        return await safe_call(client(ctx).list_sessions, platform, expected_revision)

    @server.tool()
    async def close_session(platform: str, expected_revision: str, session_id: str, ctx: Context) -> str:
        """Release an owned session under current platform authorization."""
        c = client(ctx)
        async def run():
            scope = scoped(c, session_id, platform, expected_revision)
            return await c.close_session(session_id, expected_scope=scope)
        return await safe_call(run)

    return server


def main(argv=None):
    """Run the scoped client facade with reviewed paths configured at launch."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--executable", type=Path, required=True)
    parser.add_argument("--server-script", type=Path, required=True)
    args = parser.parse_args(argv)
    access = PlatformAccess(args.root.resolve(strict=True))
    executable = args.executable.resolve(strict=True)
    server_script = args.server_script.resolve(strict=True)
    if not executable.is_file() or not server_script.is_file():
        parser.error("reviewed MCP entry point is unavailable")
    facade = create_facade(lambda: account_mcp_stdio(
        access, executable=executable, server_script=server_script))
    facade.run()


if __name__ == "__main__":
    main()