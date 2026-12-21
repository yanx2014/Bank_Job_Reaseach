"""Bounded observations through a persistent, worker-owned account MCP client.

This path never starts a login automatically. It uses an already connected
opaque account alias, or reports that account selection/connection is needed.
The client validates every destination; generic text stays outside the agent.
"""
from __future__ import annotations

from collections.abc import Mapping

from ..account_mcp_client import AccountMcpClient, AccountMcpError
from ..platform_access import PlatformAccess
from .legacy_authenticated_port import LegacyAuthenticatedSearchPort
from .source_receipt import SourceReceiptPort


class AuthenticatedSearchSession:
    """Use a single client and a single scoped browser for bounded search reads."""

    def __init__(self, client: AccountMcpClient, access: PlatformAccess, platform: str, url: str):
        self.client = client
        self.access = access
        self.platform = platform
        self.url = url
        self.session = None
        self.revision = None

    async def open(self) -> dict:
        """Select only an unambiguous existing account; never initiate a login."""
        decision = self.access.authorize(self.platform, "open_session", self.url)
        if not decision.allowed:
            return {"status": "blocked", "reason": decision.reason}
        self.platform = decision.mcp_platform
        self.revision = decision.revision
        inventory = await self.client.list_accounts(self.platform, self.revision)
        count = inventory["count"]
        if count != 1:
            return {"status": "blocked", "reason": "account_connection_required" if count == 0
                    else "account_selection_required", "account_count": count}
        result = await self.client.open_session(self.platform, inventory["accounts"][0]["account_alias"],
                                                self.url, self.revision)
        self.session = result["session_id"]
        return {"status": "ok", "authentication_verified": result["authentication_verified"],
                "coverage": result["coverage"]}

    async def observe(self, url: str) -> dict:
        """Navigate and read one exact authorized destination."""
        if self.session is None:
            raise AccountMcpError("session_unavailable")
        if url != self.url:
            await self.client.session_navigate(self.session, url)
            self.url = url
        return await self.client.session_read_page(self.session)

    async def close(self) -> None:
        if self.session is not None:
            session_id = self.session
            self.session = None
            await self.client.close_session(session_id)


async def observe_search_target(client: AccountMcpClient, access: PlatformAccess,
                                target: Mapping, receipts: SourceReceiptPort) -> dict:
    """Perform one bounded discovery observation with independently validated receipts."""
    url = str(target.get("url") or "")
    platform = str(target.get("catalog_id") or target.get("provider") or "")
    owned = AuthenticatedSearchSession(client, access, platform, url)
    observed = None
    opening = {"status": "blocked", "reason": "session_unavailable"}
    result = {"status": "partial", "reason": "session_unavailable", "pages": 0, "listings": 0}
    try:
        opening = await owned.open()
        if opening["status"] != "ok":
            result = {**result, **opening, "authentication_verified": False}
        else:
            observed = await owned.observe(url)
            # Consume only the exact observation. Receipt coverage does not
            # establish current authenticated identity by itself.
            port = LegacyAuthenticatedSearchPort(lambda requested: observed if requested == url else {},
                                                 receipts=receipts)
            discovery = port.discover(str(target["provider"]), target)
            result = {"status": "partial", "reason": discovery.reason, "pages": discovery.pages,
                      "listings": len(discovery.listings),
                      "receipt_coverage_complete": discovery.complete,
                      "authentication_verified": False,
                      "destination_verified": observed.get("destination_verified") is True}
    except AccountMcpError as exc:
        result = {**result, "status": "blocked", "reason": str(exc), "authentication_verified": False}
    finally:
        try:
            await owned.close()
        except AccountMcpError:
            result["cleanup"] = "unverified"
            result["status"] = "partial"
    return result