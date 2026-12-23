"""Synthetic current MCP boundary tests. No external server or vault is started."""
from __future__ import annotations

import asyncio
import json
import sqlite3
import sys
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
        self.opened = False
        self.discovery = None
        self.discovery_calls = 0

    async def initialize(self):
        self.initialized += 1

    async def list_tools(self):
        self.discovery_calls += 1
        if self.discovery is not None:
            return self.discovery
        # Independent fixture equivalent to the reviewed FastMCP API schema.
        text = {"type": "string"}
        nullable_text = {"anyOf": [text, {"type": "null"}], "default": None}
        nullable_array = {"anyOf": [{"type": "array", "items": text}, {"type": "null"}], "default": None}
        specs = {
            "connect_account": (["url"], {"url": text, "timeout_seconds": {"type": "integer", "default": 300},
                                             "extra_allowed_domains": nullable_array}),
            "list_accounts": ([], {"platform": nullable_text}),
            "open_session": (["platform", "account"], {"platform": text, "account": text, "url": nullable_text,
                                                       "headless": {"type": "boolean", "default": False}}),
            "session_navigate": (["session_id", "url"], {"session_id": text, "url": text}),
            "session_screenshot": (["session_id"], {"session_id": text}),
            "close_session": (["session_id"], {"session_id": text}),
            "session_status": (["session_id"], {"session_id": text}),
            "list_sessions": ([], {}),
        }
        return {"tools": [{"name": name, "inputSchema": {"type": "object", "required": required,
                                                         "properties": properties}}
                          for name, (required, properties) in specs.items()]}

    def session_info(self, *, closed=False, reason=None, **extra):
        return {"session_id": RAW_SESSION, "platform": PLATFORM, "account": RAW_ACCOUNT,
                "closed": closed, "closed_by": reason, "owner_pid": 1234,
                "external": False, **extra}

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
            self.opened = True
            return ok(session={"session_id": RAW_SESSION, "platform": PLATFORM,
                               "account": arguments["account"], "closed": False,
                               "page": {"url": self.current_url, "title": "Private Title"}})
        if name == "session_navigate":
            self.current_url = arguments["url"]
            return ok(session_id=RAW_SESSION, page={"url": self.current_url})
        if name == "session_status":
            return ok(session=self.session_info(closed=not self.opened, reason=None if self.opened else "user"))
        if name == "list_sessions":
            sessions = [self.session_info()] if self.opened else []
            return ok(count=len(sessions), sessions=sessions, server_started_at="fixture")
        if name == "close_session":
            self.opened = False
            return ok(session=self.session_info(closed=True, reason="closed"))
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

    async def test_session_lifecycle_reuses_transport_and_projects_only_status(self):
        opened = await self.open()
        handle = opened["session_id"]
        self.assertNotEqual(handle, RAW_SESSION)
        self.assertFalse(opened["authentication_verified"])
        self.assertEqual(self.client.session_scope(handle).current_url, URL)
        self.assertEqual(self.transport.calls[-1][1]["account"], RAW_ACCOUNT)
        await self.client.session_navigate(handle, URL + "/view/1")
        self.assertEqual(self.client.session_scope(handle).current_url, URL + "/view/1")
        read = await self.client.session_status(handle)
        self.assertTrue(read["lifecycle_verified"])
        self.assertFalse(read["closed"])
        self.assertNotIn("destination_verified", read)
        self.assertFalse(read["authentication_verified"])
        for marker in (RAW_ACCOUNT, RAW_SESSION, "owner_pid", "external", LOGIN, URL):
            self.assertNotIn(marker, json.dumps(read))
        self.assertEqual((await self.client.list_sessions(PLATFORM, REVISION))["count"], 1)
        # Catalog revocation stops reads, but owned session cleanup is still allowed.
        self.access.enabled = False
        with self.assertRaisesRegex(AccountMcpError, "^platform_not_authorized$"):
            await self.client.session_status(handle)
        with self.assertRaisesRegex(AccountMcpError, "^platform_not_authorized$"):
            await self.client.close_session(handle)
        result = await self.client.close_session(handle, reconciliation=True)
        self.assertTrue(result["closed"])
        self.assertEqual([name for name, _ in self.transport.calls], [
            "list_accounts", "list_sessions", "open_session", "session_navigate", "session_status",
            "list_sessions", "close_session",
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
                await other.session_status(value)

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
            await self.client.session_status(handle)

    async def test_rejected_open_closes_owned_browser_and_releases_guard(self):
        reopen, path, _ = self.durable_client()
        client = reopen()
        inventory = await client.list_accounts(PLATFORM, REVISION)
        self.transport.overrides["open_session"] = ok(session=self.transport.session_info(
            page={"url": "https://unapproved.invalid/jobs"}))
        with self.assertRaisesRegex(AccountMcpError, "^unexpected_browser_destination$"):
            await client.open_session(PLATFORM, inventory["accounts"][0]["account_alias"], URL, REVISION)
        self.assertEqual([name for name, _ in self.transport.calls].count("close_session"), 1)
        self.assertEqual(await client.list_sessions(PLATFORM, REVISION), ok(count=0, sessions=[]))
        with closing(sqlite3.connect(path)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM auth_mutation_guards").fetchone()[0], 0)
        self.transport.overrides.clear()
        next_client = reopen()
        inventory = await next_client.list_accounts(PLATFORM, REVISION)
        result = await next_client.open_session(PLATFORM, inventory["accounts"][0]["account_alias"], URL, REVISION)
        self.assertTrue(result["destination_verified"])

    async def test_failed_rejected_open_cleanup_keeps_guard_and_hides_handle(self):
        reopen, path, _ = self.durable_client()
        client = reopen()
        inventory = await client.list_accounts(PLATFORM, REVISION)
        self.transport.opened = True
        self.transport.overrides["open_session"] = ok(session=self.transport.session_info(
            page={"url": "https://unapproved.invalid/jobs"}))
        self.transport.overrides["close_session"] = TimeoutError("synthetic timeout")
        with self.assertRaisesRegex(AccountMcpError, "^session_cleanup_unverified$"):
            await client.open_session(PLATFORM, inventory["accounts"][0]["account_alias"], URL, REVISION)
        self.assertEqual((await client.list_sessions(PLATFORM, REVISION))["count"], 0)
        with closing(sqlite3.connect(path)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM auth_mutation_guards").fetchone()[0], 1)
        with self.assertRaisesRegex(AccountMcpError, "^connection_reconciliation_required$"):
            await client.open_session(PLATFORM, inventory["accounts"][0]["account_alias"], URL, REVISION)
        with self.assertRaisesRegex(AccountMcpError, "^session_cleanup_unverified$"):
            await client.aclose()
        self.assertEqual([name for name, _ in self.transport.calls].count("close_session"), 1)

    async def test_rejected_open_with_mismatched_account_never_closes_unowned_session(self):
        reopen, path, _ = self.durable_client()
        client = reopen()
        inventory = await client.list_accounts(PLATFORM, REVISION)
        self.transport.overrides["open_session"] = ok(session=self.transport.session_info(
            account="other", page={"url": "https://unapproved.invalid/jobs"}))
        with self.assertRaisesRegex(AccountMcpError, "^invalid_session_result$"):
            await client.open_session(PLATFORM, inventory["accounts"][0]["account_alias"], URL, REVISION)
        self.assertNotIn("close_session", [name for name, _ in self.transport.calls])
        with closing(sqlite3.connect(path)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM auth_mutation_guards").fetchone()[0], 1)

    async def test_revocation_during_open_still_closes_owned_browser(self):
        reopen, path, _ = self.durable_client()
        client = reopen()
        inventory = await client.list_accounts(PLATFORM, REVISION)
        original = self.transport.call_tool

        async def revoke_after_open(name, arguments):
            result = await original(name, arguments)
            if name == "open_session":
                self.access.enabled = False
            return result

        self.transport.call_tool = revoke_after_open
        with self.assertRaisesRegex(AccountMcpError, "^platform_not_authorized$"):
            await client.open_session(PLATFORM, inventory["accounts"][0]["account_alias"], URL, REVISION)
        self.assertEqual([name for name, _ in self.transport.calls].count("close_session"), 1)
        with closing(sqlite3.connect(path)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM auth_mutation_guards").fetchone()[0], 0)

    async def test_rejected_open_terminal_status_reconciles_close_timeout(self):
        reopen, path, _ = self.durable_client()
        client = reopen()
        inventory = await client.list_accounts(PLATFORM, REVISION)
        self.transport.overrides["open_session"] = ok(session=self.transport.session_info(
            page={"url": "https://unapproved.invalid/jobs"}))
        self.transport.overrides["close_session"] = TimeoutError("synthetic timeout")
        self.transport.overrides["session_status"] = ok(session=self.transport.session_info(closed=True, reason="user"))
        with self.assertRaisesRegex(AccountMcpError, "^unexpected_browser_destination$"):
            await client.open_session(PLATFORM, inventory["accounts"][0]["account_alias"], URL, REVISION)
        self.assertEqual([name for name, _ in self.transport.calls].count("close_session"), 1)
        with closing(sqlite3.connect(path)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM auth_mutation_guards").fetchone()[0], 0)

    async def test_cancelled_rejected_open_cleanup_keeps_guard_without_replay(self):
        reopen, path, _ = self.durable_client()
        client = reopen()
        inventory = await client.list_accounts(PLATFORM, REVISION)
        self.transport.overrides["open_session"] = ok(session=self.transport.session_info(
            page={"url": "https://unapproved.invalid/jobs"}))
        original = self.transport.call_tool

        async def cancel_close(name, arguments):
            if name == "close_session":
                self.transport.calls.append((name, arguments))
                raise asyncio.CancelledError()
            return await original(name, arguments)

        self.transport.call_tool = cancel_close
        with self.assertRaises(asyncio.CancelledError):
            await client.open_session(PLATFORM, inventory["accounts"][0]["account_alias"], URL, REVISION)
        await client.aclose()
        self.assertEqual([name for name, _ in self.transport.calls].count("close_session"), 1)
        with closing(sqlite3.connect(path)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM auth_mutation_guards").fetchone()[0], 1)

    async def test_session_scope_checked_under_lock_before_dispatch(self):
        handle = (await self.open())["session_id"]
        scope = self.client.session_scope(handle)
        await self.client.session_navigate(handle, URL + "/view/1", expected_scope=scope)
        before = len(self.transport.calls)
        with self.assertRaisesRegex(AccountMcpError, "^session_scope_changed$"):
            await self.client.session_status(handle, expected_scope=scope)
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
        self.assertEqual([name for name, _ in self.transport.calls], ["connect_account", "list_accounts", "list_sessions"])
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

    async def test_malformed_cancellation_keeps_mutation_guard_across_restart(self):
        variants = (
            {"status": "unknown"}, {"retryable": "true"}, {"retryable": False},
            {"reason": []}, {"error_code": None},
        )
        for variant in variants:
            with self.subTest(variant=variant):
                reopen, path, delays = self.durable_client()
                self.transport.overrides["connect_account"] = {
                    "status": "error", "error_code": "USER_CANCELLED", "retryable": True,
                    "reason": "cancelled", **variant,
                }
                with self.assertRaisesRegex(AccountMcpError, "^unverifiable_tool_response$"):
                    await reopen().connect_account(PLATFORM, LOGIN, REVISION)
                self.transport.overrides.clear()
                before = len(self.transport.calls)
                with self.assertRaisesRegex(AccountMcpError, "^connection_reconciliation_required$"):
                    await reopen().connect_account(PLATFORM, LOGIN, REVISION)
                self.assertEqual(delays, [])
                self.assertEqual(len(self.transport.calls), before)
                with closing(sqlite3.connect(path)) as db:
                    self.assertEqual(db.execute("SELECT COUNT(*) FROM auth_mutation_guards").fetchone()[0], 1)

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
            await self.client.session_status(handle)
        with self.assertRaisesRegex(AccountMcpError, "^session_cleanup_unverified$"):
            await self.client.close_session(handle)
        with self.assertRaisesRegex(AccountMcpError, "^session_cleanup_unverified$"):
            await self.client.aclose()
        self.assertEqual(sum(name == "close_session" for name, _ in self.transport.calls), 1)

    async def test_contract_drift_blocks_before_dispatch(self):
        schema = await self.transport.list_tools()
        for change in ("removed", "wrong_arguments", "additional_tool", "paginated"):
            with self.subTest(change=change):
                candidate = json.loads(json.dumps(schema))
                if change == "removed":
                    candidate["tools"] = [tool for tool in candidate["tools"] if tool["name"] != "session_status"]
                elif change == "wrong_arguments":
                    candidate["tools"][0]["inputSchema"]["required"] = []
                elif change == "additional_tool":
                    candidate["tools"].append({"name": "session_read_page", "inputSchema": {}})
                else:
                    candidate["nextCursor"] = "fixture-next"
                self.transport.discovery = candidate
                other = AccountMcpClient(self.access, self.transport)
                self.addAsyncCleanup(other.aclose)
                with self.assertRaisesRegex(AccountMcpError, "^account_mcp_contract_changed$"):
                    await other.list_accounts(PLATFORM, REVISION)
                self.assertEqual(self.transport.calls, [])

    async def test_terminal_status_retires_handle_and_sanitizes_reason(self):
        handle = (await self.open())["session_id"]
        self.transport.overrides["session_status"] = ok(session=self.transport.session_info(closed=True, reason="private arbitrary reason"))
        result = await self.client.session_status(handle)
        self.assertTrue(result["closed"])
        self.assertEqual(result["closed_by"], "unknown")
        self.assertNotIn("private arbitrary reason", json.dumps(result))
        with self.assertRaisesRegex(AccountMcpError, "^session_scope_mismatch$"):
            await self.client.session_navigate(handle, URL + "/view/1")
        self.assertNotIn("close_session", [name for name, _ in self.transport.calls])

    async def test_revocation_during_terminal_status_preserves_safe_cleanup(self):
        handle = (await self.open())["session_id"]
        original = self.transport.call_tool

        async def revoke(name, arguments):
            if name == "session_status":
                self.access.enabled = False
                return ok(session=self.transport.session_info(closed=True, reason="user"))
            return await original(name, arguments)

        self.transport.call_tool = revoke
        result = await self.client.session_status(handle)
        self.assertTrue(result["closed"])
        self.assertEqual(result["closed_by"], "user")
        await self.client.aclose()
        self.assertNotIn("close_session", [name for name, _ in self.transport.calls])

    async def test_external_or_mismatched_status_quarantines_handle(self):
        handle = (await self.open())["session_id"]
        self.transport.overrides["session_status"] = ok(session=self.transport.session_info(external=True))
        with self.assertRaisesRegex(AccountMcpError, "^session_scope_mismatch$"):
            await self.client.session_status(handle)
        with self.assertRaisesRegex(AccountMcpError, "^session_reconciliation_required$"):
            await self.client.session_navigate(handle, URL + "/view/1")
        self.transport.overrides["session_status"] = ok(session=self.transport.session_info(account="wrong-account"))
        with self.assertRaisesRegex(AccountMcpError, "^session_scope_mismatch$"):
            await self.client.session_status(handle, reconciliation=True)

    async def test_machine_inventory_does_not_expose_external_sessions(self):
        handle = (await self.open())["session_id"]
        self.transport.overrides["list_sessions"] = ok(count=2, sessions=[self.transport.session_info(),
            self.transport.session_info(session_id="foreign-id", account="foreign-account", owner_pid=9999, external=True)])
        result = await self.client.list_sessions(PLATFORM, REVISION)
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["sessions"][0]["session_id"], handle)
        self.assertNotIn("foreign", json.dumps(result))
        self.assertNotIn("owner_pid", json.dumps(result))
        self.transport.overrides["list_sessions"] = ok(count=0, sessions=[])
        self.assertEqual((await self.client.list_sessions(PLATFORM, REVISION))["count"], 0)
        self.assertTrue((await self.client.session_status(handle, reconciliation=True))["lifecycle_verified"])
        with self.assertRaisesRegex(AccountMcpError, "^session_reconciliation_required$"):
            await self.client.session_navigate(handle, URL + "/view/1")

    async def test_global_capacity_blocks_open_without_adopting_other_handles(self):
        inventory = await self.inventory()
        self.transport.overrides["list_sessions"] = ok(count=3, sessions=[
            self.transport.session_info(session_id=f"external-{index}", external=True) for index in range(3)])
        with self.assertRaisesRegex(AccountMcpError, "^session_limit_reached$"):
            await self.client.open_session(PLATFORM, inventory["accounts"][0]["account_alias"], URL, REVISION)
        self.assertNotIn("open_session", [name for name, _ in self.transport.calls])

    async def test_close_timeout_reconciles_verified_terminal_status_without_retry(self):
        handle = (await self.open())["session_id"]
        self.transport.overrides["close_session"] = TimeoutError("synthetic detail")
        self.transport.overrides["session_status"] = ok(session=self.transport.session_info(closed=True, reason="idle_timeout"))
        self.access.enabled = False
        with self.assertRaisesRegex(AccountMcpError, "^platform_not_authorized$"):
            await self.client.close_session(handle)
        result = await self.client.close_session(handle, reconciliation=True)
        self.assertTrue(result["closed"])
        self.assertEqual(result["closed_by"], "idle_timeout")
        self.assertTrue(result["lifecycle_verified"])
        await self.client.aclose()
        self.assertEqual(sum(name == "close_session" for name, _ in self.transport.calls), 1)

    async def test_expired_status_does_not_claim_terminal_reason(self):
        handle = (await self.open())["session_id"]
        self.transport.overrides["session_status"] = {"status": "error", "error_code": "SESSION_NOT_FOUND",
                                                    "retryable": False, "reason": "private"}
        with self.assertRaisesRegex(AccountMcpError, "^SESSION_NOT_FOUND$"):
            await self.client.session_status(handle)
        with self.assertRaisesRegex(AccountMcpError, "^session_reconciliation_required$"):
            await self.client.session_navigate(handle, URL)

    async def test_real_stdio_fastmcp_contract_and_owned_lifecycle(self):
        try:
            import mcp  # noqa: F401
        except ImportError:
            self.skipTest("MCP optional package not installed")
        fixture = r"""
import asyncio
import json
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("synthetic-current-contract")
active = False

def response(**fields):
    return json.dumps(dict(status="ok", error_code=None, retryable=False, reason="", **fields))

def info():
    return dict(session_id="fixture-session", platform="linkedin.com", account="fixture_account",
                closed=not active, closed_by=None if active else "closed", owner_pid=42, external=False)

@mcp.tool()
def connect_account(url: str, timeout_seconds: int = 300, extra_allowed_domains: list[str] | None = None) -> str:
    raise AssertionError("unexpected login")

@mcp.tool()
def list_accounts(platform: str | None = None) -> str:
    assert platform == "linkedin.com"
    return response(count=1, accounts=[dict(platform=platform, account="fixture_account", email="fixture@example.invalid",
               login_url="https://www.linkedin.com/login", captured_at="fixture", persistent=True,
               has_backup=False, token_fingerprint="fixture")])

@mcp.tool()
def open_session(platform: str, account: str, url: str | None = None, headless: bool = False) -> str:
    global active
    assert platform == "linkedin.com" and account == "fixture_account" and not active
    active = True
    return response(session=dict(session_id="fixture-session", platform=platform, account=account,
                                 closed=False, page=dict(url=url, title="fixture")))

@mcp.tool()
def session_navigate(session_id: str, url: str) -> str:
    assert session_id == "fixture-session" and active
    return response(session_id=session_id, page=dict(url=url, title="fixture"))

@mcp.tool()
def session_status(session_id: str) -> str:
    assert session_id == "fixture-session"
    return response(session=info())

@mcp.tool()
def list_sessions() -> str:
    return response(count=int(active), sessions=[info()] if active else [], server_started_at="fixture")

@mcp.tool()
def close_session(session_id: str) -> str:
    global active
    assert session_id == "fixture-session" and active
    active = False
    return response(session=info())

@mcp.tool()
def session_screenshot(session_id: str) -> str:
    raise AssertionError("unexpected screenshot")

mcp.run(transport="stdio")
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            script = path / "synthetic_server.py"
            script.write_text(fixture, encoding="utf-8")
            broker = SessionRetryBroker(path / "attempts.sqlite3")
            async with account_mcp_stdio(self.access, executable=Path(sys.executable),
                                         server_script=script, retry_broker=broker) as client:
                accounts = await client.list_accounts(PLATFORM, REVISION)
                self.assertEqual(accounts["count"], 1)
                opened = await client.open_session(PLATFORM, accounts["accounts"][0]["account_alias"], URL, REVISION)
                handle = opened["session_id"]
                self.assertNotEqual(handle, "fixture-session")
                self.assertTrue((await client.session_status(handle))["lifecycle_verified"])
                self.assertEqual((await client.list_sessions(PLATFORM, REVISION))["count"], 1)
                self.assertTrue((await client.session_navigate(handle, URL + "/view/1"))["destination_verified"])
                self.assertTrue((await client.close_session(handle))["closed"])
                self.assertEqual((await client.list_sessions(PLATFORM, REVISION))["count"], 0)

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
            self.assertEqual(self.transport.discovery_calls, 1)
            self.assertEqual(events, [("start", "fixture-python", ["fixture-server.py"]), ("stop",)])
