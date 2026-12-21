"""Synthetic legacy MCP boundary tests. No external server or vault is started."""
from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from contextlib import asynccontextmanager, closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from ats_automation.search.account_mcp_client import (
    AccountMcpClient, AccountMcpError, account_mcp_stdio,
)
from ats_automation.search.session_broker import SessionRetryBroker


REVISION = "a" * 64
PLATFORM = "linkedin.com"
URL = "https://www.linkedin.com/jobs"
LOGIN = "https://www.linkedin.com/login"
RAW_ACCOUNT = "synthetic_example.invalid"
RAW_SESSION = "synthetic_session_123"


def ok(**items):
    return {"status": "ok", "error_code": None, "retryable": False, "reason": "", **items}


def account(platform=PLATFORM, name=RAW_ACCOUNT):
    return {"platform": platform, "account": name, "email": "synthetic@example.invalid",
            "login_url": LOGIN, "captured_at": "date", "persistent": True,
            "has_backup": False, "token_fingerprint": "synthetic-fingerprint"}


class Access:
    enabled = True

    def authorize(self, platform, operation, url=None, *, expected_revision=None, extra_origins=()):
        allowed = (self.enabled and platform == PLATFORM and expected_revision == REVISION
                   and not extra_origins and (url is None or url == LOGIN or url == URL
                                              or url.startswith(URL + "/")))
        return SimpleNamespace(allowed=allowed, mcp_platform=PLATFORM, revision=REVISION)


class Transport:
    def __init__(self):
        self.calls = []
        self.overrides = {}
        self.current_url = URL
        self.initialized = 0

    async def initialize(self):
        self.initialized += 1

    async def call_tool(self, name, arguments):
        self.calls.append((name, arguments))
        override = self.overrides.get(name)
        if isinstance(override, Exception):
            raise override
        if override is not None:
            return override
        if name == "list_accounts":
            return ok(count=2, accounts=[account(), account("indeed.com", "other-account")])
        if name == "connect_account":
            return ok(platform=PLATFORM, persistent=True, token=None,
                      token_path="synthetic-private-path", token_fingerprint="synthetic-fingerprint")
        if name == "open_session":
            self.current_url = arguments["url"]
            return ok(session={"session_id": RAW_SESSION, "platform": PLATFORM,
                               "account": arguments["account"], "closed": False,
                               "page": {"url": self.current_url, "title": "Private Title"}})
        if name == "session_navigate":
            self.current_url = arguments["url"]
            return ok(session_id=RAW_SESSION, page={"url": self.current_url})
        if name == "session_read_page":
            return ok(session_id=RAW_SESSION, page={"url": self.current_url,
                      "text": "synthetic secret-bearing BODY", "truncated": False})
        if name == "close_session":
            return ok(session={"session_id": RAW_SESSION, "closed": True})
        raise AssertionError("Unexpected operation")


class AccountMcpClientTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.access = Access()
        self.transport = Transport()
        self.client = AccountMcpClient(self.access, self.transport)
        self.addAsyncCleanup(self.client.aclose)

    def durable_client(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "attempts.sqlite3"
        clock = [1_000.0]
        delays = []

        async def sleep(seconds):
            delays.append(seconds)
            clock[0] += seconds

        def reopen():
            client = AccountMcpClient(self.access, self.transport,
                                      retry_broker=SessionRetryBroker(path, clock=lambda: clock[0]),
                                      sleep=sleep)
            self.addAsyncCleanup(client.aclose)
            return client

        return reopen, path, delays

    async def inventory(self):
        return await self.client.list_accounts(PLATFORM, REVISION)

    async def open(self):
        result = await self.inventory()
        return await self.client.open_session(PLATFORM, result["accounts"][0]["account_alias"], URL, REVISION)

    async def test_mixed_inventory_projects_only_approved_opaque_aliases(self):
        result = await self.inventory()
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["accounts"][0]["platform"], PLATFORM)
        self.assertEqual(result, await self.inventory())
        for marker in (RAW_ACCOUNT, "indeed.com", "other-account", "email", "fingerprint", LOGIN):
            self.assertNotIn(marker, json.dumps(result))
        self.assertEqual(self.transport.calls[0], ("list_accounts", {"platform": PLATFORM}))

    async def test_malformed_inventory_and_wrong_scope_do_not_expose_metadata(self):
        self.transport.overrides["list_accounts"] = ok(count=1, accounts=[{"email": RAW_ACCOUNT}])
        with self.assertRaisesRegex(AccountMcpError, "^inventory_response_rejected$"):
            await self.inventory()
        before = len(self.transport.calls)
        with self.assertRaisesRegex(AccountMcpError, "^platform_not_authorized$"):
            await self.client.list_accounts("indeed.com", REVISION)
        with self.assertRaisesRegex(AccountMcpError, "^platform_not_authorized$"):
            await self.client.list_accounts(PLATFORM, "b" * 64)
        self.assertEqual(len(self.transport.calls), before)

    async def test_connection_translates_legacy_parameters_and_sanitizes_result(self):
        result = await self.client.connect_account(PLATFORM, LOGIN, REVISION)
        self.assertFalse(result["authentication_verified"])
        self.assertEqual(self.transport.calls, [("connect_account", {
            "url": LOGIN, "timeout_seconds": 300, "extra_allowed_domains": [],
        })])
        self.assertNotIn("synthetic-private-path", json.dumps(result))
        self.assertNotIn("synthetic-fingerprint", json.dumps(result))

    async def test_ambiguous_connection_failure_prevents_repeated_login(self):
        self.transport.overrides["connect_account"] = TimeoutError("synthetic private detail")
        with self.assertRaisesRegex(AccountMcpError, "^unverifiable_tool_response$"):
            await self.client.connect_account(PLATFORM, LOGIN, REVISION)
        self.assertEqual(len(self.transport.calls), 1)
        with self.assertRaisesRegex(AccountMcpError, "^connection_reconciliation_required$"):
            await self.client.connect_account(PLATFORM, LOGIN, REVISION)
        self.assertEqual(len(self.transport.calls), 1)

    async def test_session_lifecycle_reuses_transport_and_withholds_body(self):
        opened = await self.open()
        handle = opened["session_id"]
        self.assertNotEqual(handle, RAW_SESSION)
        self.assertFalse(opened["authentication_verified"])
        self.assertEqual(self.client.session_scope(handle).current_url, URL)
        self.assertEqual(self.transport.calls[-1][1]["account"], RAW_ACCOUNT)
        await self.client.session_navigate(handle, URL + "/view/1")
        self.assertEqual(self.client.session_scope(handle).current_url, URL + "/view/1")
        read = await self.client.session_read_page(handle)
        self.assertFalse(read["complete"])
        self.assertFalse(read["authentication_verified"])
        self.assertNotIn("synthetic secret-bearing BODY", json.dumps(read))
        self.assertEqual((await self.client.list_sessions(PLATFORM, REVISION))["count"], 1)
        # Catalog revocation stops reads, but owned session cleanup is still allowed.
        self.access.enabled = False
        with self.assertRaisesRegex(AccountMcpError, "^platform_not_authorized$"):
            await self.client.session_read_page(handle)
        result = await self.client.close_session(handle)
        self.assertTrue(result["closed"])
        self.assertEqual([name for name, _ in self.transport.calls], [
            "list_accounts", "open_session", "session_navigate", "session_read_page", "close_session",
        ])

    async def test_cross_worker_references_and_raw_identifiers_are_rejected(self):
        inventory = await self.inventory()
        alias = inventory["accounts"][0]["account_alias"]
        other = AccountMcpClient(self.access, self.transport)
        self.addAsyncCleanup(other.aclose)
        for value in (alias, RAW_ACCOUNT):
            with self.assertRaisesRegex(AccountMcpError, "^account_scope_mismatch$"):
                await other.open_session(PLATFORM, value, URL, REVISION)
        handle = (await self.open())["session_id"]
        for value in (handle, RAW_SESSION):
            with self.assertRaisesRegex(AccountMcpError, "^session_scope_mismatch$"):
                await other.session_read_page(value)

    async def test_denied_target_and_failed_redirect_quarantine_session(self):
        handle = (await self.open())["session_id"]
        before = len(self.transport.calls)
        with self.assertRaisesRegex(AccountMcpError, "^platform_not_authorized$"):
            await self.client.session_navigate(handle, "https://evil.invalid/jobs")
        self.assertEqual(len(self.transport.calls), before)
        self.transport.overrides["session_navigate"] = ok(session_id=RAW_SESSION,
                                                        page={"url": "https://evil.invalid/jobs"})
        with self.assertRaisesRegex(AccountMcpError, "^unexpected_browser_destination$"):
            await self.client.session_navigate(handle, URL + "/view/1")
        with self.assertRaisesRegex(AccountMcpError, "^session_reconciliation_required$"):
            await self.client.session_read_page(handle)

    async def test_session_scope_checked_under_lock_before_dispatch(self):
        handle = (await self.open())["session_id"]
        scope = self.client.session_scope(handle)
        await self.client.session_navigate(handle, URL + "/view/1", expected_scope=scope)
        before = len(self.transport.calls)
        with self.assertRaisesRegex(AccountMcpError, "^session_scope_changed$"):
            await self.client.session_read_page(handle, expected_scope=scope)
        with self.assertRaisesRegex(AccountMcpError, "^session_scope_changed$"):
            await self.client.session_navigate(handle, URL + "/view/2", expected_scope=scope)
        with self.assertRaisesRegex(AccountMcpError, "^session_scope_changed$"):
            await self.client.close_session(handle, expected_scope=scope)
        self.assertEqual(len(self.transport.calls), before)

    async def test_unknown_server_error_never_echoes_private_reason(self):
        self.transport.overrides["list_accounts"] = {
            "status": "error", "reason": "synthetic-private-error", "error_code": "private-code",
            "retryable": True,
        }
        with self.assertRaisesRegex(AccountMcpError, "^tool_failed$"):
            await self.inventory()

    async def test_inventory_transport_failures_retry_three_total_times(self):
        reopen, path, delays = self.durable_client()
        client = reopen()
        self.transport.overrides["list_accounts"] = TimeoutError("synthetic confidential detail")
        with self.assertRaisesRegex(AccountMcpError, "^unverifiable_tool_response$"):
            await client.list_accounts(PLATFORM, REVISION)
        self.assertEqual(delays, [1.0, 2.0])
        self.assertEqual(len(self.transport.calls), 3)
        with closing(sqlite3.connect(path)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM auth_attempts").fetchone()[0], 3)
            self.assertEqual(db.execute("SELECT state FROM auth_attempts ORDER BY attempt_number DESC LIMIT 1")
                             .fetchone()[0], "exhausted")

    async def test_inventory_retries_stop_after_success_or_invalid_response(self):
        reopen, _, delays = self.durable_client()
        client = reopen()
        calls = 0
        original = self.transport.call_tool

        async def intermittent(name, arguments):
            nonlocal calls
            calls += 1
            if calls == 1:
                raise ConnectionError("synthetic error")
            return await original(name, arguments)

        self.transport.call_tool = intermittent
        self.assertEqual((await client.list_accounts(PLATFORM, REVISION))["count"], 1)
        self.assertEqual(delays, [1.0])
        self.transport.overrides["list_accounts"] = ok(count=1, accounts=[{"email": RAW_ACCOUNT}])
        with self.assertRaisesRegex(AccountMcpError, "^inventory_response_rejected$"):
            await client.list_accounts(PLATFORM, REVISION)
        self.assertEqual(calls, 3)

    async def test_ambiguous_login_is_persisted_and_blocks_restart(self):
        reopen, path, _ = self.durable_client()
        first = reopen()
        self.transport.overrides["connect_account"] = TimeoutError("synthetic error")
        with self.assertRaisesRegex(AccountMcpError, "^unverifiable_tool_response$"):
            await first.connect_account(PLATFORM, LOGIN, REVISION)
        self.transport.overrides.clear()
        second = reopen()
        with self.assertRaisesRegex(AccountMcpError, "^connection_reconciliation_required$"):
            await second.connect_account(PLATFORM, LOGIN, REVISION)
        inventory = await second.list_accounts(PLATFORM, REVISION)
        with self.assertRaisesRegex(AccountMcpError, "^connection_reconciliation_required$"):
            await second.open_session(PLATFORM, inventory["accounts"][0]["account_alias"], URL, REVISION)
        self.assertEqual([name for name, _ in self.transport.calls], ["connect_account", "list_accounts"])
        with closing(sqlite3.connect(path)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM auth_mutation_guards").fetchone()[0], 1)

    async def test_active_external_session_requires_manual_reconciliation(self):
        reopen, path, _ = self.durable_client()
        client = reopen()
        self.transport.overrides["connect_account"] = {
            "status": "error", "error_code": "SESSION_ACTIVE", "retryable": True, "reason": "active",
        }
        with self.assertRaisesRegex(AccountMcpError, "^SESSION_ACTIVE$"):
            await client.connect_account(PLATFORM, LOGIN, REVISION)
        self.transport.overrides.clear()
        with self.assertRaisesRegex(AccountMcpError, "^connection_reconciliation_required$"):
            await reopen().connect_account(PLATFORM, LOGIN, REVISION)
        self.assertEqual(len(self.transport.calls), 1)

    async def test_explicit_cancellation_releases_guard_but_does_not_retry(self):
        reopen, path, delays = self.durable_client()
        first = reopen()
        self.transport.overrides["connect_account"] = {
            "status": "error", "error_code": "USER_CANCELLED", "retryable": True, "reason": "cancelled",
        }
        with self.assertRaisesRegex(AccountMcpError, "^USER_CANCELLED$"):
            await first.connect_account(PLATFORM, LOGIN, REVISION)
        self.assertEqual(delays, [])
        self.assertEqual(len(self.transport.calls), 1)
        self.transport.overrides.clear()
        self.assertEqual((await reopen().connect_account(PLATFORM, LOGIN, REVISION))["status"], "ok")
        with closing(sqlite3.connect(path)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM auth_mutation_guards").fetchone()[0], 0)

    async def test_context_teardown_closes_owned_sessions_and_disallows_reuse(self):
        await self.open()
        await self.client.aclose()
        self.assertEqual(self.transport.calls[-1][0], "close_session")
        with self.assertRaisesRegex(AccountMcpError, "^client_closed$"):
            await self.inventory()

    async def test_uncertain_close_quarantines_session(self):
        handle = (await self.open())["session_id"]
        self.transport.overrides["close_session"] = TimeoutError("synthetic detail")
        with self.assertRaisesRegex(AccountMcpError, "^unverifiable_tool_response$"):
            await self.client.close_session(handle)
        with self.assertRaisesRegex(AccountMcpError, "^session_reconciliation_required$"):
            await self.client.session_read_page(handle)
        with self.assertRaisesRegex(AccountMcpError, "^session_cleanup_unverified$"):
            await self.client.close_session(handle)
        await self.client.aclose()
        self.assertEqual(sum(name == "close_session" for name, _ in self.transport.calls), 1)

    async def test_stdio_context_persists_one_transport_and_closes_it(self):
        try:
            import mcp
        except ImportError:
            self.skipTest("MCP optional package not installed")
        events = []
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        broker = SessionRetryBroker(Path(directory.name) / "attempts.sqlite3")

        @asynccontextmanager
        async def streams(params, errlog):
            events.append(("start", params.command, params.args))
            yield (object(), object())
            events.append(("stop",))

        @asynccontextmanager
        async def session(*_streams):
            yield self.transport

        with patch("mcp.client.stdio.stdio_client", streams), patch.object(mcp, "ClientSession", session):
            async with account_mcp_stdio(self.access, executable=Path("fixture-python"),
                                         server_script=Path("fixture-server.py"), retry_broker=broker) as client:
                first = await client.list_accounts(PLATFORM, REVISION)
                second = await client.list_accounts(PLATFORM, REVISION)
                self.assertEqual(first, second)
            self.assertEqual(self.transport.initialized, 1)
            self.assertEqual(events, [("start", "fixture-python", ["fixture-server.py"]), ("stop",)])
