"""Project-owned, scoped client for the external account MCP server.

Keep one client context open for the entire worker lifetime. The client owns
an in-memory mapping of account aliases and session references; raw identifiers,
provider URLs returned by the service, and page bodies never leave that mapping
or enter reports. No vault files are opened here. The original, reviewed MCP
contract is required; protocol failures never trigger a different tool path.

Legacy responses do not prove authenticated identity, complete offer extraction,
or pre-navigation redirect enforcement. The client returns only observed session
metadata and incomplete coverage. It never submits forms or retries ambiguous
operations automatically. An authorized existing connection is required before
using this client. Legacy login may allow its own configured SSO defaults.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import re
import uuid
from contextlib import AsyncExitStack, asynccontextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import AsyncIterator, Protocol, Callable, Awaitable

from .mcp_hook_policy import _payload
from .platform_access import AccessDecision, PlatformAccess
from .session_broker import AttemptState, AttemptTicket, OutcomeCode, SessionRetryBroker


class AccountMcpError(RuntimeError):
    """A safe error code, never a raw transport or provider error response."""


class _TransportUnavailable(AccountMcpError):
    """Transport fault with the public unverifiable-response error code."""


class ToolTransport(Protocol):
    async def call_tool(self, name: str, arguments: dict) -> object: ...


@dataclass(frozen=True)
class _Account:
    platform: str
    raw_account: str
    revision: str


@dataclass(frozen=True)
class _Session:
    platform: str
    raw_session: str
    revision: str
    url: str


@dataclass(frozen=True)
class SessionScope:
    """Trusted facade context. Do not return this object to the model."""

    platform: str
    revision: str
    current_url: str


_LEGACY_ACCOUNT_FIELDS = {
    "platform", "account", "email", "login_url", "captured_at", "persistent",
    "has_backup", "token_fingerprint",
}
_BASE_FIELDS = {"status", "error_code", "retryable", "reason"}
_RAW_ID = re.compile(r"[A-Za-z0-9._@-]{1,256}\Z")
_REVISION = re.compile(r"[0-9a-f]{64}\Z")
_SAFE_ERRORS = {
    "SERVICE_NOT_READY", "ACCOUNT_NOT_FOUND", "INVALID_URL", "INVALID_PLATFORM",
    "OPERATION_NOT_AUTHORIZED", "PLATFORM_NOT_AUTHORIZED", "SESSION_NOT_FOUND",
    "SESSION_LIMIT_REACHED", "COMMAND_TIMEOUT", "COMMAND_FAILED", "BROWSER_CRASHED",
    "USER_CANCELLED", "TIMEOUT", "SESSION_ACTIVE", "IDENTITY_UNKNOWN",
    "STORAGE_ERROR", "DECRYPTION_FAILED", "INVENTORY_ERROR",
}
_DEFINITE_MUTATION_FAILURES = {
    # These are explicit legacy error results, not inference from exceptions.
    "USER_CANCELLED": OutcomeCode.USER_CANCELLED,
    "INVALID_URL": OutcomeCode.INVALID_DOMAIN,
    "INVALID_PLATFORM": OutcomeCode.INVALID_DOMAIN,
    "ACCOUNT_NOT_FOUND": OutcomeCode.ACCOUNT_NOT_FOUND,
    "SESSION_LIMIT_REACHED": OutcomeCode.PERMANENT_FAILURE,
    "PLATFORM_NOT_AUTHORIZED": OutcomeCode.ACCESS_DENIED,
    "OPERATION_NOT_AUTHORIZED": OutcomeCode.ACCESS_DENIED,
}


def _safe_id(value) -> bool:
    return isinstance(value, str) and _RAW_ID.fullmatch(value) is not None and value not in (".", "..")


def _ok(**fields) -> dict:
    return {"status": "ok", "error_code": None, "retryable": False, "reason": "", **fields}


class AccountMcpClient:
    """A worker-scoped session client. The transport is never exposed as an API.

    Use a separate instance/transport for each trusted worker. A worker cannot
    access aliases created by another instance. All operations serialize within
    the client. A failed/uncertain browser command quarantines that session until
    close; do not make a new operation based on an unverified outcome.
    """

    def __init__(self, access: PlatformAccess, transport: ToolTransport, *,
                 retry_broker: SessionRetryBroker | None = None,
                 sleep: Callable[[float], Awaitable[None]] = asyncio.sleep):
        self._access = access
        self._transport = transport
        self._retry_broker = retry_broker
        self._sleep = sleep
        self._accounts: dict[str, _Account] = {}
        self._sessions: dict[str, _Session] = {}
        self._quarantined: set[str] = set()
        self._cleanup_uncertain: set[str] = set()
        self._connection_uncertain = False
        self._lock = asyncio.Lock()
        self._closed = False

    def _authorize(self, platform: str, operation: str, revision: str,
                   url: str | None = None, extra_origins: tuple[str, ...] = ()) -> AccessDecision:
        if self._closed:
            raise AccountMcpError("client_closed")
        if not isinstance(revision, str) or not _REVISION.fullmatch(revision):
            raise AccountMcpError("revision_required")
        try:
            decision = self._access.authorize(platform, operation, url,
                                              extra_origins=extra_origins,
                                              expected_revision=revision)
        except Exception:
            raise AccountMcpError("authorization_unavailable") from None
        if (not decision.allowed or decision.mcp_platform != platform
                or decision.revision != revision):
            raise AccountMcpError("platform_not_authorized")
        return decision

    async def _invoke(self, name: str, arguments: dict) -> dict:
        try:
            response = await self._transport.call_tool(name, arguments)
            if hasattr(response, "model_dump"):
                response = response.model_dump(by_alias=True, exclude_none=True)
            result = _payload(response)
            if not isinstance(result, dict) or not _BASE_FIELDS <= set(result):
                raise ValueError("invalid_response")
        except (TimeoutError, ConnectionError):
            raise _TransportUnavailable("unverifiable_tool_response") from None
        except Exception:
            raise AccountMcpError("unverifiable_tool_response") from None
        if result["status"] != "ok":
            code = result.get("error_code")
            raise AccountMcpError(code if isinstance(code, str) and code in _SAFE_ERRORS
                                  else "tool_failed")
        if result["error_code"] is not None or result["retryable"] is not False:
            raise AccountMcpError("unverifiable_tool_response")
        return result

    @staticmethod
    def _scope_digest(*parts: str) -> str:
        return hashlib.sha256(json.dumps(parts).encode()).hexdigest()

    async def _list_inventory(self, platform: str, revision: str) -> list[tuple[str, bool]]:
        """Retry only observed transport faults for the read-only inventory."""
        broker = self._retry_broker
        operation_id = uuid.uuid4().hex
        scope_digest = self._scope_digest("inventory", platform, revision)
        while True:
            ticket = None
            self._authorize(platform, "list_accounts", revision)
            if broker is not None:
                attempt = broker.reserve(operation_id, scope_digest)
                if not attempt.may_dispatch:
                    raise AccountMcpError("inventory_retry_unavailable")
                ticket = attempt.ticket
            try:
                data = await self._invoke("list_accounts", {"platform": platform})
                records = self._legacy_inventory(data, platform)
                self._authorize(platform, "list_accounts", revision)
            except BaseException as exc:
                transient = isinstance(exc, _TransportUnavailable)
                if ticket is None:
                    # Preserve the non-retrying behavior of test-only standalone
                    # clients. Production facade must supply the durable ledger.
                    raise
                outcome = OutcomeCode.TRANSIENT_NO_EFFECT if transient else OutcomeCode.PERMANENT_FAILURE
                decision = broker.complete(ticket, outcome)
                if decision.state != AttemptState.RETRY_WAIT or decision.retry_at is None:
                    raise
                await self._sleep(max(0.0, decision.retry_at - broker.clock()))
                continue
            if ticket is not None:
                broker.complete(ticket, OutcomeCode.VERIFIED_SUCCESS)
            return records

    async def list_accounts(self, platform: str, expected_revision: str) -> dict:
        """Expose only opaque per-worker account aliases for one approved platform."""
        async with self._lock:
            records = await self._list_inventory(platform, expected_revision)
            # Reuse opaque aliases within the worker and current catalog revision.
            previous = {entry: alias for alias, entry in self._accounts.items()}
            current = {}
            projected = []
            for raw_account, persistent in records:
                entry = _Account(platform, raw_account, expected_revision)
                alias = previous.get(entry) or uuid.uuid4().hex
                current[alias] = entry
                projected.append({"platform": platform, "account_alias": alias, "persistent": persistent})
            self._accounts = {alias: entry for alias, entry in self._accounts.items()
                              if entry.platform != platform}
            self._accounts.update(current)
            return _ok(count=len(projected), accounts=projected)

    @staticmethod
    def _legacy_inventory(data: dict, platform: str) -> list[tuple[str, bool]]:
        accounts = data.get("accounts")
        if (set(data) != _BASE_FIELDS | {"count", "accounts"} or data["reason"] != ""
                or not isinstance(accounts, list) or type(data["count"]) is not int
                or data["count"] != len(accounts)):
            raise AccountMcpError("inventory_response_rejected")
        records = []
        seen = set()
        for entry in accounts:
            if (not isinstance(entry, dict) or set(entry) != _LEGACY_ACCOUNT_FIELDS
                    or not _safe_id(entry["platform"]) or not _safe_id(entry["account"])
                    or type(entry["persistent"]) is not bool):
                raise AccountMcpError("inventory_response_rejected")
            if entry["platform"] != platform:
                continue
            if entry["account"] in seen:
                raise AccountMcpError("inventory_response_rejected")
            seen.add(entry["account"])
            records.append((entry["account"], entry["persistent"]))
        return records

    def _require_connection(self) -> None:
        if self._connection_uncertain:
            raise AccountMcpError("connection_reconciliation_required")

    def _reserve_mutation(self, platform: str) -> AttemptTicket | None:
        if self._retry_broker is None:
            return None
        # A platform-wide guard intentionally spans catalog revisions, both
        # login/open operations, all aliases, and process restarts. The legacy
        # transport cannot prove that an ambiguous side effect has ended.
        attempt = self._retry_broker.reserve_mutation(
            uuid.uuid4().hex, self._scope_digest("browser_mutation", platform)
        )
        if not attempt.may_dispatch:
            raise AccountMcpError("connection_reconciliation_required")
        return attempt.ticket

    def _finish_mutation(self, ticket: AttemptTicket | None, error: BaseException | None = None) -> None:
        if error is None:
            outcome = OutcomeCode.VERIFIED_SUCCESS
        elif isinstance(error, AccountMcpError):
            outcome = _DEFINITE_MUTATION_FAILURES.get(str(error), OutcomeCode.AMBIGUOUS_RESULT)
        else:
            outcome = OutcomeCode.AMBIGUOUS_RESULT
        if ticket is not None:
            self._retry_broker.complete(ticket, outcome)
        if outcome == OutcomeCode.AMBIGUOUS_RESULT:
            self._connection_uncertain = True

    async def connect_account(self, platform: str, url: str, expected_revision: str, *,
                              extra_origins: tuple[str, ...] = (), timeout_seconds: int = 300) -> dict:
        """Request existing-account login; capture success is still unverified auth."""
        async with self._lock:
            self._require_connection()
            self._authorize(platform, "connect_account", expected_revision, url, extra_origins)
            if type(timeout_seconds) is not int or not 5 <= timeout_seconds <= 900:
                raise AccountMcpError("invalid_connection_timeout")
            args = {"url": url, "timeout_seconds": timeout_seconds,
                    "extra_allowed_domains": [origin.removeprefix("https://") for origin in extra_origins]}
            ticket = self._reserve_mutation(platform)
            try:
                data = await self._invoke("connect_account", args)
                if (data.get("platform") != platform or "token" not in data or data["token"] is not None
                        or type(data.get("persistent")) is not bool):
                    raise AccountMcpError("invalid_connection_result")
                self._authorize(platform, "connect_account", expected_revision, url, extra_origins)
            except BaseException as exc:
                self._finish_mutation(ticket, exc)
                raise
            self._finish_mutation(ticket)
            return _ok(platform=platform, persistent=data["persistent"],
                       authentication_verified=False, coverage="partial")

    async def open_session(self, platform: str, account_alias: str, url: str,
                           expected_revision: str, *, headless: bool = True) -> dict:
        async with self._lock:
            self._require_connection()
            self._authorize(platform, "open_session", expected_revision, url)
            if not isinstance(account_alias, str) or type(headless) is not bool:
                raise AccountMcpError("invalid_session_arguments")
            account = self._accounts.get(account_alias)
            if account is None or account.platform != platform or account.revision != expected_revision:
                raise AccountMcpError("account_scope_mismatch")
            if len(self._sessions) >= 3:
                raise AccountMcpError("session_limit_reached")
            arguments = {"platform": platform, "account": account.raw_account,
                         "url": url, "headless": headless}
            ticket = self._reserve_mutation(platform)
            try:
                result = await self._invoke("open_session", arguments)
                session = result.get("session")
                if not isinstance(session, dict) or not _safe_id(session.get("session_id")):
                    raise AccountMcpError("invalid_session_result")
                raw_session = session["session_id"]
                if (session.get("platform") != platform or session.get("account") != account.raw_account
                        or session.get("closed") is not False
                        or any(record.raw_session == raw_session for record in self._sessions.values())):
                    raise AccountMcpError("invalid_session_result")
                page = session.get("page")
                self._verify_page(page, platform, expected_revision, "open_session", url)
            except BaseException as exc:
                self._finish_mutation(ticket, exc)
                raise
            self._finish_mutation(ticket)
            alias = uuid.uuid4().hex
            self._sessions[alias] = _Session(platform, raw_session, expected_revision, url)
            return _ok(session_id=alias, platform=platform, authentication_verified=False,
                       coverage="partial")

    def _verify_page(self, page, platform: str, revision: str, operation: str, target: str) -> None:
        # A legacy goto failure can leave the prior page open. Require exact
        # observed destination rather than trusting a successful status.
        if not isinstance(page, dict) or page.get("url") != target:
            raise AccountMcpError("unexpected_browser_destination")
        self._authorize(platform, operation, revision, target)

    def _session(self, session_id: str) -> _Session:
        if self._closed or not isinstance(session_id, str) or session_id not in self._sessions:
            raise AccountMcpError("session_scope_mismatch")
        return self._sessions[session_id]

    def session_scope(self, session_id: str) -> SessionScope:
        """Resolve an owned session for facade admission without exposing its raw ID."""
        session = self._session(session_id)
        return SessionScope(session.platform, session.revision, session.url)

    def _checked_session(self, session_id: str, expected_scope: SessionScope | None) -> _Session:
        session = self._session(session_id)
        if expected_scope is not None and expected_scope != self.session_scope(session_id):
            raise AccountMcpError("session_scope_changed")
        return session

    async def session_navigate(self, session_id: str, url: str, *,
                               expected_scope: SessionScope | None = None) -> dict:
        async with self._lock:
            session = self._checked_session(session_id, expected_scope)
            if session_id in self._quarantined:
                raise AccountMcpError("session_reconciliation_required")
            self._authorize(session.platform, "session_navigate", session.revision, session.url)
            self._authorize(session.platform, "session_navigate", session.revision, url)
            try:
                data = await self._invoke("session_navigate", {"session_id": session.raw_session, "url": url})
                if data.get("session_id") != session.raw_session:
                    raise AccountMcpError("session_scope_mismatch")
                self._verify_page(data.get("page"), session.platform, session.revision, "session_navigate", url)
            except BaseException:
                self._quarantined.add(session_id)
                raise
            self._sessions[session_id] = _Session(session.platform, session.raw_session, session.revision, url)
            return _ok(session_id=session_id, destination_verified=True, coverage="partial")

    async def session_read_page(self, session_id: str, *,
                                expected_scope: SessionScope | None = None) -> dict:
        """Check the session destination; withhold unverified generic page content."""
        async with self._lock:
            session = self._checked_session(session_id, expected_scope)
            if session_id in self._quarantined:
                raise AccountMcpError("session_reconciliation_required")
            self._authorize(session.platform, "session_read_page", session.revision, session.url)
            try:
                result = await self._invoke("session_read_page", {"session_id": session.raw_session})
                if result.get("session_id") != session.raw_session:
                    raise AccountMcpError("session_scope_mismatch")
                page = result.get("page")
                self._verify_page(page, session.platform, session.revision, "session_read_page", session.url)
                if not isinstance(page.get("text"), str) or type(page.get("truncated")) is not bool:
                    raise AccountMcpError("invalid_page_result")
            except BaseException:
                self._quarantined.add(session_id)
                raise
            return _ok(session_id=session_id, destination_verified=True,
                       complete=False, authentication_verified=False, truncated=page["truncated"],
                       coverage="partial")

    async def list_sessions(self, platform: str, expected_revision: str) -> dict:
        """Return this worker's local handles; never expose global server inventory."""
        async with self._lock:
            self._authorize(platform, "list_sessions", expected_revision)
            sessions = [{"session_id": alias, "platform": platform,
                         "quarantined": alias in self._quarantined, "health_verified": False}
                        for alias, value in self._sessions.items()
                        if value.platform == platform and value.revision == expected_revision]
            return _ok(count=len(sessions), sessions=sessions)

    async def _close(self, session_id: str) -> dict:
        session = self._session(session_id)
        if session_id in self._cleanup_uncertain:
            raise AccountMcpError("session_cleanup_unverified")
        # Ownership authorizes resource cleanup even after catalog revocation.
        try:
            result = await self._invoke("close_session", {"session_id": session.raw_session})
            data = result.get("session")
            if (not isinstance(data, dict) or data.get("session_id") != session.raw_session
                    or data.get("closed") is not True):
                raise AccountMcpError("session_cleanup_unverified")
        except BaseException:
            self._quarantined.add(session_id)
            self._cleanup_uncertain.add(session_id)
            raise
        del self._sessions[session_id]
        self._quarantined.discard(session_id)
        return _ok(session_id=session_id, closed=True)

    async def close_session(self, session_id: str, *,
                            expected_scope: SessionScope | None = None) -> dict:
        async with self._lock:
            self._checked_session(session_id, expected_scope)
            return await self._close(session_id)

    async def aclose(self) -> None:
        async with self._lock:
            if self._closed:
                return
            try:
                for alias in list(self._sessions):
                    try:
                        await self._close(alias)
                    except AccountMcpError:
                        # Closing the owned stdio process is the remaining
                        # lifecycle fallback. Do not retry unverified cleanup.
                        continue
            finally:
                self._sessions.clear()
                self._accounts.clear()
                self._quarantined.clear()
                self._cleanup_uncertain.clear()
                self._closed = True


@asynccontextmanager
async def account_mcp_stdio(access: PlatformAccess, *, executable: Path,
                           server_script: Path, retry_broker: SessionRetryBroker | None = None
                           ) -> AsyncIterator[AccountMcpClient]:
    """Start one stdio MCP transport from reviewed, trusted configuration.

    Called by integration code only after source/connection/hook review. Paths
    must come from trusted configuration, not from model-provided tool input.
    The server receives no model-generated environment or arbitrary arguments.
    """
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    with open(os.devnull, "w", encoding="utf-8") as stderr:
        async with AsyncExitStack() as stack:
            try:
                streams = await stack.enter_async_context(stdio_client(
                    StdioServerParameters(command=str(executable), args=[str(server_script)]),
                    errlog=stderr))
                session = await stack.enter_async_context(ClientSession(*streams))
                await session.initialize()
            except Exception:
                raise AccountMcpError("account_mcp_transport_unavailable") from None
            if retry_broker is None:
                retry_broker = SessionRetryBroker(access.catalog_path.parent / "account_mcp_attempts.sqlite3")
            client = AccountMcpClient(access, session, retry_broker=retry_broker)
            try:
                yield client
            finally:
                await client.aclose()
