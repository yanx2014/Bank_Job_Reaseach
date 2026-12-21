"""Authenticated MCP observation port with independently verified receipt evidence.

The legacy account MCP exposes generic body text, without a result-card DOM,
native filters, expanded section state or verified account identity. An
observation can prove only that the expected destination was reported by the
scoped client. The existing receipt parser is the sole source of job evidence.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping

from .base import DiscoveryResult, snapshot
from .source_receipt import PROVIDERS, SourceReceiptPort, scope_for
from ..platform_access import url_scope


class LegacyAuthenticatedSearchPort:
    """Bridge a worker-owned synchronous observer to the existing BrowserPort.

    observe(url) obtains the sanitized result of an authorized client page read
    after navigating to that exact URL. It never needs the raw title or body.
    The client must already have validated destination and session ownership.
    A SourceReceiptPort can provide independent browser evidence for the same
    target/listing; its scope, age, native filter, detail and hash checks continue
    to apply. This port cannot create a receipt from a generic page read.
    """

    def __init__(self, observe: Callable[[str], Mapping], *,
                 receipts: SourceReceiptPort | None = None):
        self.observe = observe
        self.receipts = receipts

    def _observe(self, url: str) -> str:
        """Classify a scoped read. Return a fixed safe reason, never its body."""
        try:
            url_scope(url)
            result = self.observe(url)
            if not isinstance(result, Mapping) or result.get("status") != "ok":
                return "mcp_page_access_unverified"
            if result.get("destination_verified") is not True:
                return "mcp_destination_unverified"
            if type(result.get("truncated")) is not bool:
                return "mcp_page_observation_invalid"
            if result["truncated"]:
                return "mcp_page_truncated"
            return "mcp_native_scope_or_detail_unverified"
        except Exception:
            return "mcp_page_access_unverified"

    def discover(self, provider: str, target: Mapping) -> DiscoveryResult:
        """Discover only receipt-backed listings after a verified page observation."""
        try:
            if provider not in PROVIDERS:
                return DiscoveryResult(reason="mcp_provider_evidence_unsupported")
            # Scope validation rejects unrecognized provider origins and malformed
            # target IDs before the observer can access them.
            scope = scope_for(provider, target)
            url = str(target.get("url") or target.get("career_url") or "")
            if not url:
                return DiscoveryResult(reason="mcp_destination_unverified")
            reason = self._observe(url)
            if reason not in {"mcp_native_scope_or_detail_unverified", "mcp_page_truncated"}:
                return DiscoveryResult(reason=reason)
            if self.receipts is not None:
                corroboration = self.receipts.discover(provider, scope)
                if corroboration.complete or corroboration.listings:
                    return corroboration
            # A count of result cards or text matching search terms cannot
            # identify a canonical offer or native filter scope.
            return DiscoveryResult(reason=reason, pages=1)
        except (ValueError, KeyError, TypeError, OSError):
            return DiscoveryResult(reason="mcp_search_scope_invalid")

    def detail(self, provider: str, listing: Mapping) -> dict:
        """Return clean receipt-backed details, otherwise an empty partial snapshot."""
        url = str(listing.get("canonical_url") or listing.get("url") or "")
        if provider not in PROVIDERS:
            return snapshot(listing, "", complete=False, reason="mcp_provider_evidence_unsupported")
        # A known listing must carry validated source evidence before accessing
        # its detail. This avoids turning a guessed offer URL into an observation.
        if self.receipts is not None:
            corroboration = self.receipts.detail(provider, listing)
            if corroboration["complete"] is True:
                reason = self._observe(url)
                if reason in {"mcp_native_scope_or_detail_unverified", "mcp_page_truncated"}:
                    return corroboration
                return snapshot(listing, "", complete=False, reason=reason)
        return snapshot(listing, "", complete=False, reason="mcp_detail_receipt_unverified")
