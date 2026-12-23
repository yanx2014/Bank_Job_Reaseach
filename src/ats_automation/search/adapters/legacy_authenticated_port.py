"""MCP lifecycle observations and separate, validated receipt evidence.

The account MCP can observe an exact destination during open/navigation and
verify the session lifecycle via status. It cannot provide native filters,
job cards, full descriptions or verified logged-in identity.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping

from .base import DiscoveryResult, snapshot
from .source_receipt import PROVIDERS, SourceReceiptPort, scope_for
from ..platform_access import url_scope


class LegacyAuthenticatedSearchPort:
    """Bridge a worker-owned observer and the independent receipt reader.

    The observer returns only sanitized lifecycle status and prior exact
    destination evidence. It must not infer job coverage from session status.
    """

    def __init__(self, observe: Callable[[str], Mapping], *,
                 receipts: SourceReceiptPort | None = None):
        self.observe = observe
        self.receipts = receipts

    def _observe(self, url: str) -> str:
        """Classify a scoped observation without exposing private response data."""
        try:
            url_scope(url)
            result = self.observe(url)
            if not isinstance(result, Mapping) or result.get("status") != "ok":
                return "mcp_session_access_unverified"
            if (result.get("destination_verified") is not True
                    or result.get("destination_evidence") != "prior_open_or_navigation"):
                return "mcp_destination_unverified"
            if result.get("lifecycle_verified") is not True:
                return "mcp_session_lifecycle_unverified"
            return "mcp_job_content_unavailable"
        except Exception:
            return "mcp_session_access_unverified"

    def discover(self, provider: str, target: Mapping) -> DiscoveryResult:
        """Validate a scoped session; derive all coverage only from receipts."""
        try:
            if provider not in PROVIDERS:
                return DiscoveryResult(reason="mcp_provider_evidence_unsupported")
            scope = scope_for(provider, target)
            url = str(target.get("url") or target.get("career_url") or "")
            if not url:
                return DiscoveryResult(reason="mcp_destination_unverified")
            reason = self._observe(url)
            if reason != "mcp_job_content_unavailable":
                return DiscoveryResult(reason=reason)
            if self.receipts is not None:
                corroboration = self.receipts.discover(provider, scope)
                if corroboration.complete or corroboration.listings:
                    return corroboration
            # A session observation is not a content page. Zero pages and
            # listings are the only evidence supported by the MCP alone.
            return DiscoveryResult(reason=reason)
        except (ValueError, KeyError, TypeError, OSError):
            return DiscoveryResult(reason="mcp_search_scope_invalid")

    def detail(self, provider: str, listing: Mapping) -> dict:
        """Return independently observed details or an empty partial snapshot."""
        url = str(listing.get("canonical_url") or listing.get("url") or "")
        if provider not in PROVIDERS:
            return snapshot(listing, "", complete=False, reason="mcp_provider_evidence_unsupported")
        if self.receipts is not None:
            corroboration = self.receipts.detail(provider, listing)
            if corroboration["complete"] is True:
                reason = self._observe(url)
                if reason == "mcp_job_content_unavailable":
                    return corroboration
                return snapshot(listing, "", complete=False, reason=reason)
        return snapshot(listing, "", complete=False, reason="mcp_detail_receipt_unverified")
