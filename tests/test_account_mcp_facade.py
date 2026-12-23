"""Synthetic facade schema and project-owned hook/client contract tests."""
from __future__ import annotations

import json
import unittest
from contextlib import asynccontextmanager
import sys
from pathlib import Path
from types import SimpleNamespace

try:
    from ats_automation.search.account_mcp_facade import create_facade
except ModuleNotFoundError as exc:
    if exc.name != "mcp":
        raise
    create_facade = None
from ats_automation.search.account_mcp_client import SessionScope


class FakeClient:
    def __init__(self):
        self.calls = []

    async def list_accounts(self, platform, expected_revision):
        self.calls.append((platform, expected_revision))
        return {"status": "ok", "error_code": None, "retryable": False, "reason": "",
                "count": 0, "accounts": []}

    def session_scope(self, session_id):
        return SessionScope("linkedin.com", "r1", "https://www.linkedin.com/jobs/")

    async def session_status(self, session_id, *, expected_scope):
        self.calls.append((session_id, expected_scope))
        return {"status": "ok", "closed": False, "lifecycle_verified": True, "authentication_verified": False}

    async def session_navigate(self, session_id, url, *, expected_scope):
        self.calls.append((session_id, url, expected_scope))
        return {"status": "ok"}


@unittest.skipIf(create_facade is None, "Optional MCP dependency unavailable")
class FacadeTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.client = FakeClient()

        @asynccontextmanager
        async def context():
            yield self.client

        self.server = create_facade(context)
        self.ctx = SimpleNamespace(request_context=SimpleNamespace(lifespan_context=self.client))

    async def test_only_existing_typed_tools_exposed(self):
        tools = await self.server.list_tools()
        self.assertEqual({tool.name for tool in tools}, {
            "list_accounts", "connect_account", "open_session", "session_navigate",
            "session_status", "list_sessions", "close_session",
        })
        listed = next(tool for tool in tools if tool.name == "list_accounts")
        self.assertEqual(set(listed.inputSchema["properties"]), {"platform", "expected_revision"})

    async def test_status_scope_and_lifecycle_projection(self):
        status = self.server._tool_manager.get_tool("session_status").fn
        denied = json.loads(await status("indeed.com", "r1", "owned", "https://www.linkedin.com/jobs/", self.ctx))
        self.assertEqual(denied["error_code"], "session_scope_mismatch")
        result = json.loads(await status("linkedin.com", "r1", "owned", "https://www.linkedin.com/jobs/", self.ctx))
        self.assertTrue(result["lifecycle_verified"])
        self.assertFalse(result["authentication_verified"])
        self.assertNotIn("text", result)
        self.assertNotIn("destination_verified", result)
        self.assertEqual(len(self.client.calls), 1)

    async def test_real_stdio_facade_inventory_envelope(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        from ats_automation.search.mcp_hook_policy import project_inventory

        root = Path(__file__).resolve().parents[1]
        # Launch the test script's fixture mode, never the actual external server.
        params = StdioServerParameters(command=sys.executable,
                                       args=[str(Path(__file__).resolve()), "--fixture-mcp"],
                                       cwd=str(root))
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as transport:
                await transport.initialize()
                reply = await transport.call_tool("list_accounts", {
                    "platform": "linkedin.com", "expected_revision": "a" * 64,
                })
                self.assertFalse(reply.isError)
                projected = project_inventory(reply.model_dump(by_alias=True, exclude_none=True), "linkedin.com")
                self.assertEqual(projected["count"], 0)

    async def test_inventory_and_navigation_scope(self):
        # Invoke registered functions with a synthetic FastMCP context. No real
        # account transport or protected filesystem is used.
        manager = self.server._tool_manager
        inventory = manager.get_tool("list_accounts").fn
        response = json.loads(await inventory("linkedin.com", "r1", self.ctx))
        self.assertEqual(response["count"], 0)
        navigate = manager.get_tool("session_navigate").fn
        denied = json.loads(await navigate("indeed.com", "r1", "owned", "https://www.linkedin.com/jobs/",
                                            "https://www.linkedin.com/jobs/next", self.ctx))
        self.assertEqual(denied["error_code"], "session_scope_mismatch")
        self.assertEqual(len(self.client.calls), 1)
        success = json.loads(await navigate("linkedin.com", "r1", "owned", "https://www.linkedin.com/jobs/",
                                             "https://www.linkedin.com/jobs/next", self.ctx))
        self.assertEqual(success["status"], "ok")
        self.assertEqual(self.client.calls[-1][-1].platform, "linkedin.com")


if __name__ == "__main__":
    if "--fixture-mcp" in sys.argv:
        @asynccontextmanager
        async def fixture_context():
            yield FakeClient()
        create_facade(fixture_context).run()
    else:
        unittest.main()