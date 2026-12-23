"""Bounded lifecycle observations through a worker-owned account MCP client.

No MCP operation exposes job content or verified logged-in identity. Exact
destination evidence is learned only from an approved open or navigation.
Independent source receipts are eligible for search coverage separately.
"""
from __future__ import annotations

from collections.abc import Mapping

from ..account_mcp_client import AccountMcpClient, AccountMcpError
from ..platform_access import PlatformAccess
from .legacy_authenticated_port import LegacyAuthenticatedSearchPort
from .source_receipt import SourceReceiptPort


class AuthenticatedSearchSession:
    """Own one scoped browser and its last verified navigation observation."""

    def __init__(self, client: AccountMcpClient, access: PlatformAccess, platform: str, url: str):
        self.client = client
        self.access = access
        self.platform = platform
        self.url = url
        self.session = None
        self.revision = None
        self.destination_verified = False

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
        self.destination_verified = result.get("status") == "ok" and result.get("destination_verified") is True
        if not self.destination_verified:
            raise AccountMcpError("mcp_destination_unverified")
        return {"status": "ok", "authentication_verified": False, "coverage": "partial"}

    async def observe(self, url: str) -> dict:
        """Verify lifecycle alongside the last exact destination observation.

        Status contains no page URL and cannot independently prove identity or
        destination. Invalidate previous evidence before changing destination.
        """
        if self.session is None:
            raise AccountMcpError("session_unavailable")
        if url != self.url:
            self.destination_verified = False
            navigation = await self.client.session_navigate(self.session, url)
            if (navigation.get("status") != "ok" or navigation.get("session_id") != self.session
                    or navigation.get("destination_verified") is not True):
                raise AccountMcpError("mcp_destination_unverified")
            self.url = url
            self.destination_verified = True
        status = await self.client.session_status(self.session)
        if (status.get("status") == "ok" and status.get("session_id") == self.session
                and status.get("platform") == self.platform
                and status.get("lifecycle_verified") is True and status.get("closed") is True):
            # The client retires a verified closed handle. No second close.
            self.session = None
            self.destination_verified = False
            raise AccountMcpError("mcp_session_closed")
        if (status.get("status") != "ok" or status.get("session_id") != self.session
                or status.get("platform") != self.platform
                or status.get("lifecycle_verified") is not True
                or status.get("closed") is not False):
            self.destination_verified = False
            raise AccountMcpError("mcp_session_lifecycle_unverified")
        return {"status": "ok", "destination_verified": self.destination_verified,
                "destination_evidence": "prior_open_or_navigation",
                "lifecycle_verified": True, "authentication_verified": False,
                "coverage": "partial"}

    async def close(self) -> None:
        if self.session is not None:
            session_id = self.session
            self.session = None
            self.destination_verified = False
            await self.client.close_session(session_id, reconciliation=True)


async def observe_search_target(client: AccountMcpClient, access: PlatformAccess,
                                target: Mapping, receipts: SourceReceiptPort) -> dict:
    """Report session observations and independently validated search evidence."""
    url = str(target.get("url") or "")
    platform = str(target.get("catalog_id") or target.get("provider") or "")
    owned = AuthenticatedSearchSession(client, access, platform, url)
    result = {"status": "partial", "reason": "session_unavailable", "pages": 0, "listings": 0,
              "authentication_verified": False, "lifecycle_verified": False,
              "destination_verified": False}
    try:
        opening = await owned.open()
        if opening["status"] != "ok":
            result = {**result, **opening, "authentication_verified": False}
        else:
            observed = await owned.observe(url)
            port = LegacyAuthenticatedSearchPort(lambda requested: observed if requested == url else {},
                                                 receipts=receipts)
            discovery = port.discover(str(target["provider"]), target)
            receipt_available = discovery.complete or bool(discovery.listings)
            result = {"status": "partial", "reason": discovery.reason,
                      "pages": discovery.pages, "listings": len(discovery.listings),
                      "receipt_coverage_complete": discovery.complete,
                      "job_evidence_source": "independent_source_receipt" if receipt_available else "unavailable",
                      "authentication_verified": False,
                      "lifecycle_verified": observed["lifecycle_verified"],
                      "destination_verified": observed["destination_verified"]}
    except AccountMcpError as exc:
        result = {**result, "status": "blocked", "reason": str(exc), "authentication_verified": False}
    finally:
        try:
            await owned.close()
        except AccountMcpError:
            result["cleanup"] = "unverified"
            result["status"] = "partial"
    return result
