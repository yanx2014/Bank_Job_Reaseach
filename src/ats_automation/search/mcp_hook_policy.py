"""Codex hook policy for the accounts_connection MCP boundary.

The pre-hook binds a scoped inventory call to the current catalog revision;
the post-hook consumes that binding and validates the server's safe projection.
The project-owned client validates its own dispatch and safe projection; the external service is unchanged.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Mapping

from .platform_access import PlatformAccess

SERVER_PREFIX = "mcp__application_accounts__"
ALIAS_PATTERN = re.compile(r"[A-Za-z0-9_-]{16,128}\Z")


def blocked(reason: str) -> dict:
    """Return supported denial feedback without reflecting untrusted input."""
    return {"decision": "block", "reason": reason}


def _correlation(event: Mapping) -> str:
    fields = [event.get(key) for key in ("session_id", "turn_id", "tool_use_id", "tool_name")]
    if any(not isinstance(value, str) or not value or len(value) > 512 for value in fields):
        raise ValueError("missing_hook_identity")
    return hashlib.sha256(json.dumps(fields).encode()).hexdigest()


class InventoryApprovals:
    """One-use pre/post correlation within a private local hook database."""

    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with closing(sqlite3.connect(path)) as connection, connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS approvals ("
                "id TEXT PRIMARY KEY, platform TEXT NOT NULL, revision TEXT NOT NULL,"
                "used INTEGER NOT NULL DEFAULT 0)"
            )

    def bind(self, event: Mapping, platform: str, revision: str) -> None:
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute("INSERT INTO approvals(id,platform,revision) VALUES(?,?,?)",
                               (_correlation(event), platform, revision))

    def consume(self, event: Mapping) -> tuple[str, str] | None:
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute("BEGIN IMMEDIATE")
            key = _correlation(event)
            row = connection.execute(
                "SELECT platform, revision FROM approvals WHERE id=? AND used=0", (key,)
            ).fetchone()
            if row:
                connection.execute("UPDATE approvals SET used=1 WHERE id=?", (key,))
            return tuple(row) if row else None


def _unique_json(text: str):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("duplicate_response_key")
            result[key] = value
        return result
    return json.loads(text, object_pairs_hook=pairs)


def _payload(response):
    """Accept the observed FastMCP single-text envelope or decoded result.

    Simultaneous structured and text output must agree. Any unexpected content
    is rejected, preventing it from passing through as model-visible data.
    """
    if isinstance(response, str):
        return _unique_json(response)
    if not isinstance(response, dict):
        raise ValueError("invalid_mcp_result")
    if "content" not in response:
        return response
    if set(response) - {"content", "isError", "structuredContent"}:
        raise ValueError("unexpected_mcp_envelope")
    if response.get("isError", False) is not False:
        raise ValueError("mcp_transport_error")
    content = response["content"]
    if (not isinstance(content, list) or len(content) != 1
            or not isinstance(content[0], dict)
            or set(content[0]) != {"type", "text"}
            or content[0]["type"] != "text"
            or not isinstance(content[0]["text"], str)):
        raise ValueError("unexpected_mcp_content")
    value = _unique_json(content[0]["text"])
    structured = response.get("structuredContent")
    if structured is not None and structured != value and structured != {"result": content[0]["text"]}:
        raise ValueError("mcp_content_mismatch")
    return value


def project_inventory(response, platform: str) -> dict:
    """Compute a safe single-platform projection; never return raw metadata."""
    value = _payload(response)
    if not isinstance(value, dict):
        raise ValueError("invalid_inventory")
    fields = {"status", "error_code", "retryable", "reason", "count", "accounts"}
    if set(value) != fields or value["status"] != "ok" or value["error_code"] is not None:
        raise ValueError("inventory_not_successful")
    if value["retryable"] is not False or value["reason"] != "":
        raise ValueError("unexpected_inventory_status")
    accounts = value["accounts"]
    if (not isinstance(accounts, list) or type(value["count"]) is not int
            or value["count"] != len(accounts)):
        raise ValueError("inventory_count_mismatch")
    projected = []
    aliases = set()
    for account in accounts:
        if not isinstance(account, dict) or set(account) != {"platform", "account_alias", "persistent"}:
            raise ValueError("unexpected_account_metadata")
        name, alias, persistent = account["platform"], account["account_alias"], account["persistent"]
        if (not isinstance(name, str) or not isinstance(alias, str)
                or ALIAS_PATTERN.fullmatch(alias) is None or type(persistent) is not bool):
            raise ValueError("invalid_account_metadata")
        if name != platform:
            continue
        if alias in aliases:
            raise ValueError("duplicate_account_alias")
        aliases.add(alias)
        projected.append(account)
    return {**value, "accounts": projected, "count": len(projected)}


def pre_tool_use(event: Mapping, access: PlatformAccess, approvals: InventoryApprovals) -> dict:
    """Require a validated platform and revision; reserve scoped inventory approval."""
    try:
        if event.get("hook_event_name") != "PreToolUse":
            return blocked("invalid_hook_event")
        name = event["tool_name"]
        if not isinstance(name, str) or not name.startswith(SERVER_PREFIX):
            return blocked("unknown_mcp_tool")
        operation = name.removeprefix(SERVER_PREFIX)
        if operation == "session_screenshot":
            return blocked("operation_not_authorized")
        if operation != "list_accounts":
            arguments = event.get("tool_input")
            if not isinstance(arguments, dict):
                return blocked("invalid_platform_arguments")
            if operation not in {"connect_account", "open_session", "session_navigate",
                                 "session_status", "list_sessions", "close_session"}:
                return blocked("unknown_mcp_operation")
            platform = arguments.get("platform")
            revision = arguments.get("expected_revision")
            if not isinstance(platform, str) or not isinstance(revision, str):
                return blocked("explicit_platform_and_revision_required")
            url = arguments.get("url")
            if operation == "session_status":
                url = arguments.get("current_url")
            if operation in {"connect_account", "open_session", "session_navigate", "session_status"} and not isinstance(url, str):
                return blocked("explicit_destination_required")
            if operation in {"session_navigate", "session_status", "close_session"}:
                handle = arguments.get("session_id")
                if not isinstance(handle, str) or ALIAS_PATTERN.fullmatch(handle) is None:
                    return blocked("session_scope_required")
            if operation == "session_navigate" and not isinstance(arguments.get("current_url"), str):
                return blocked("current_session_scope_required")
            if operation == "session_navigate":
                current = access.authorize(platform, operation, arguments["current_url"],
                                           expected_revision=revision)
                if (not current.allowed or current.mcp_platform != platform
                        or current.revision != revision):
                    return blocked("current_session_scope_denied")
            # The hook has no trusted ownership mapping. Revoked sessions may
            # be released by the already-owning client's internal cleanup path,
            # while external facade calls still require current authorization.
            decision = access.authorize(platform, operation, url,
                                        extra_origins=arguments.get("extra_origins", ()),
                                        expected_revision=revision)
            if not decision.allowed or platform != decision.mcp_platform or revision != decision.revision:
                return blocked("platform_not_authorized")
            return {}
        arguments = event["tool_input"]
        if not isinstance(arguments, dict) or set(arguments) != {"platform", "expected_revision"}:
            return blocked("explicit_platform_and_revision_required")
        decision = access.authorize(arguments["platform"], operation,
                                    expected_revision=arguments["expected_revision"])
        if (not decision.allowed or arguments["platform"] != decision.mcp_platform
                or arguments["expected_revision"] != decision.revision):
            return blocked("platform_not_authorized")
        approvals.bind(event, decision.mcp_platform, decision.revision)
        return {}
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error):
        return blocked("authorization_unavailable")


def post_tool_use(event: Mapping, access: PlatformAccess, approvals: InventoryApprovals) -> dict:
    """Block any inventory that differs from its single-platform safe projection.

    Codex does not currently support replacing MCP output with arbitrary JSON.
    The project client returns the scoped projection; the hook independently verifies
    it and blocks mixed/unsafe/invalid responses instead of exposing them.
    """
    try:
        if (event.get("hook_event_name") != "PostToolUse"
                or event.get("tool_name") != SERVER_PREFIX + "list_accounts"):
            return blocked("invalid_hook_event")
        binding = approvals.consume(event)
        if binding is None:
            return blocked("no_matching_preapproval")
        platform, revision = binding
        if event.get("tool_input") != {"platform": platform, "expected_revision": revision}:
            return blocked("approval_context_mismatch")
        decision = access.authorize(platform, "list_accounts", expected_revision=revision)
        if not decision.allowed or decision.mcp_platform != platform or decision.revision != revision:
            return blocked("platform_approval_changed")
        value = _payload(event["tool_response"])
        # A genuine business-error envelope is also blocked to prevent raw
        # provider details from entering model context.
        projection = project_inventory(value, platform)
        if value != projection:
            return blocked("inventory_outside_approved_platform")
        return {}
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error):
        return blocked("inventory_response_rejected")
