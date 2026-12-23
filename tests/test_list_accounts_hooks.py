"""Synthetic tests for the pre/post account inventory and storage guard boundaries."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from ats_automation.search.mcp_hook_policy import (
    InventoryApprovals, pre_tool_use, post_tool_use, project_inventory,
    SERVER_PREFIX,
)
from scripts.guard_auth_storage import guard


class FakeAccess:
    revision = "a" * 64
    enabled = True

    def authorize(self, platform, operation, url=None, *, extra_origins=(), expected_revision=None):
        allowed = (self.enabled and platform == "linkedin.com"
                   and operation in {"list_accounts", "connect_account", "open_session", "session_navigate", "session_status", "list_sessions", "close_session"}
                   and expected_revision == self.revision
                   and (url is None or url.startswith("https://www.linkedin.com/")))
        return SimpleNamespace(allowed=allowed, mcp_platform="linkedin.com", revision=self.revision)


class HookTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.approvals = InventoryApprovals(Path(directory.name) / "approvals.sqlite3")
        self.access = FakeAccess()
        self.event = {
            "hook_event_name": "PreToolUse", "tool_name": SERVER_PREFIX + "list_accounts",
            "session_id": "test-session", "turn_id": "test-turn", "tool_use_id": "test-call",
            "tool_input": {"platform": "linkedin.com", "expected_revision": self.access.revision},
        }

    def pre(self, **updates):
        return pre_tool_use({**self.event, **updates}, self.access, self.approvals)

    def post(self, response, **updates):
        return post_tool_use({**self.event, "hook_event_name": "PostToolUse",
                              "tool_response": response, **updates}, self.access, self.approvals)

    @staticmethod
    def account(platform="linkedin.com", alias="a" * 24):
        return {"platform": platform, "account_alias": alias, "persistent": True}

    def inventory(self, *accounts):
        return {"status": "ok", "error_code": None, "retryable": False, "reason": "",
                "count": len(accounts), "accounts": list(accounts)}

    def test_scoped_success_and_replay(self):
        self.assertEqual(self.pre(), {})
        result = self.inventory(self.account())
        serialized = json.dumps(result)
        wrapped = {"content": [{"type": "text", "text": serialized}], "isError": False,
                   "structuredContent": {"result": serialized}}
        self.assertEqual(self.post(wrapped), {})
        self.assertEqual(self.post(wrapped)["reason"], "no_matching_preapproval")

    def test_mixed_inventory_filtered_projection_and_fail_closed_hook(self):
        result = self.inventory(self.account(), self.account("indeed.com", "b" * 24))
        self.assertEqual(project_inventory(result, "linkedin.com")["count"], 1)
        self.assertEqual(self.pre(), {})
        self.assertEqual(self.post(result)["reason"], "inventory_outside_approved_platform")

    def test_empty_inventory(self):
        self.assertEqual(self.pre(), {})
        self.assertEqual(self.post(self.inventory()), {})

    def test_revocation_between_hooks(self):
        self.assertEqual(self.pre(), {})
        self.access.enabled = False
        self.assertEqual(self.post(self.inventory())["reason"], "platform_approval_changed")

    def test_platform_wildcard_disabled_and_unbound_tools(self):
        for arguments in ({}, {"platform": "*", "expected_revision": self.access.revision},
                          {"platform": "indeed.com", "expected_revision": self.access.revision}):
            self.assertEqual(self.pre(tool_input=arguments)["decision"], "block")
        self.assertEqual(self.pre(tool_name=SERVER_PREFIX + "open_session")["decision"], "block")

    def test_no_cross_call_authorization(self):
        self.assertEqual(self.pre(), {})
        self.assertEqual(self.post(self.inventory(), tool_use_id="another")["decision"], "block")
        self.assertEqual(self.post(self.inventory()), {})

    def test_mismatched_arguments_and_raw_metadata(self):
        self.assertEqual(self.pre(), {})
        altered = {"platform": "indeed.com", "expected_revision": self.access.revision}
        self.assertEqual(self.post(self.inventory(), tool_input=altered)["decision"], "block")
        self.event["tool_use_id"] = "next"
        self.assertEqual(self.pre(), {})
        unsafe = self.account()
        unsafe["email"] = "synthetic@example.test"
        response = self.post(self.inventory(unsafe))
        self.assertEqual(response["decision"], "block")
        self.assertNotIn("synthetic@example.test", json.dumps(response))

    def test_bad_envelope_duplicate_or_count_mismatch(self):
        for index, result in enumerate((
            {"content": [{"type":"text","text":"not JSON"}]},
            self.inventory(self.account(), self.account()),
            {**self.inventory(), "count": 1},
            {"status": "error", "reason": "synthetic confidential detail"},
        )):
            self.event["tool_use_id"] = str(index)
            self.assertEqual(self.pre(), {})
            self.assertEqual(self.post(result)["decision"], "block")

    def test_connection_and_session_preapproval_scope(self):
        base = {"platform": "linkedin.com", "expected_revision": self.access.revision}
        allowed_url = "https://www.linkedin.com/jobs/"
        for operation, extra in (
            ("connect_account", {"url": "https://www.linkedin.com/login"}),
            ("open_session", {"url": allowed_url, "account_alias": "a" * 24}),
            ("session_navigate", {"url": allowed_url, "current_url": allowed_url, "session_id": "s" * 24}),
            ("session_status", {"current_url": allowed_url, "session_id": "s" * 24}),
            ("list_sessions", {}),
            ("close_session", {"session_id": "s" * 24}),
        ):
            with self.subTest(operation=operation):
                self.assertEqual(self.pre(tool_name=SERVER_PREFIX + operation,
                                          tool_input=base | extra), {})
        self.assertEqual(self.pre(tool_name=SERVER_PREFIX + "connect_account",
                                  tool_input=base | {"url": "https://www.indeed.com/"})["decision"], "block")
        self.assertEqual(self.pre(tool_name=SERVER_PREFIX + "session_navigate",
                                  tool_input=base | {"url": allowed_url})["decision"], "block")
        self.assertEqual(self.pre(tool_name=SERVER_PREFIX + "session_screenshot",
                                  tool_input=base)["decision"], "block")
        for refused_operation in ("session_read_page", "session_health", "session_screenshot"):
            self.assertEqual(self.pre(tool_name=SERVER_PREFIX + refused_operation,
                                      tool_input=base | {"current_url": allowed_url,
                                                         "session_id": "s" * 24})["decision"], "block")
        for extra in (
            {"current_url": "https://www.indeed.com/jobs/", "session_id": "s" * 24},
            {"current_url": allowed_url},
            {"current_url": allowed_url, "session_id": "not-an-alias"},
            {"session_id": "s" * 24},
        ):
            self.assertEqual(self.pre(tool_name=SERVER_PREFIX + "session_status",
                                      tool_input=base | extra)["decision"], "block")
        self.access.enabled = False
        # The facade's internal cleanup may reconcile owned revoked sessions.
        # External hook invocations do not bypass current authorization.
        self.assertEqual(self.pre(tool_name=SERVER_PREFIX + "close_session",
                                  tool_input=base | {"session_id": "s" * 24})["decision"], "block")
        self.assertEqual(self.pre(tool_name=SERVER_PREFIX + "session_status",
                                  tool_input=base | {"current_url": allowed_url,
                                                     "session_id": "s" * 24})["decision"], "block")

    def test_raw_external_mcp_tool_is_blocked(self):
        direct = {**self.event, "tool_name": "mcp__accounts_connection__list_accounts"}
        self.assertEqual(pre_tool_use(direct, self.access, self.approvals)["reason"],
                         "unknown_mcp_tool")

    def test_storage_guard_direct_paths_and_nested_values(self):
        for value in ("AI_Application_Auth_Keys", "ai_application_auth_tokens",
                      {"arguments": ["../AI_Application_Auth_Keys/placeholder"]}):
            self.assertEqual(guard({"hook_event_name": "PreToolUse",
                                    "tool_input": value})["decision"], "block")
        self.assertEqual(guard({"hook_event_name": "PreToolUse",
                                "tool_input": {"command": "python -m unittest"}}), {})


if __name__ == "__main__":
    unittest.main()
