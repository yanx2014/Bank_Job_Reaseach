"""Common read-only discovery, browser and posting snapshot contracts."""

from __future__ import annotations

from dataclasses import dataclass, field
from html import unescape
from html.parser import HTMLParser
import json
import re
from typing import Mapping, Protocol
from urllib.parse import urlsplit

from ..health import SourceAccessError, blocked_page, get_response, https_host
from ..concurrency import transient_reason


@dataclass
class DiscoveryResult:
    listings: list[dict] = field(default_factory=list)
    complete: bool = False
    reason: str = ""
    pages: int = 0


class SearchAdapter(Protocol):
    def discover(self, target: Mapping) -> DiscoveryResult: ...
    def detail(self, listing: Mapping) -> dict: ...


class BrowserPort(Protocol):
    """Approved read-only surface must return coverage and verified full details."""

    def discover(self, provider: str, target: Mapping) -> DiscoveryResult: ...
    def detail(self, provider: str, listing: Mapping) -> dict: ...


class _Text(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript"}:
            self.skip += 1
        if tag in {"p", "div", "br", "li", "h1", "h2", "h3"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript"} and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def plain_text(markup: str) -> str:
    """Convert provider description HTML into stable, readable evidence text."""
    parser = _Text()
    parser.feed(unescape(markup))
    return "\n".join(line.strip() for line in "".join(parser.parts).splitlines() if line.strip())


def tenant_token(target: Mapping, hosts: set[str]) -> str:
    """Derive a tenant only from an approved provider-specific board URL."""
    url = str(target.get("url") or target.get("career_url") or "")
    host = https_host(url)
    if host not in hosts:
        raise SourceAccessError("unverified_provider_host")
    parts = [part for part in urlsplit(url).path.split("/") if part]
    if not parts or not re.fullmatch(r"[A-Za-z0-9_-]+", parts[0]):
        raise SourceAccessError("missing_provider_tenant")
    tenant = parts[0]
    provided = target.get("provider_tenant") or target.get("tenant")
    if provided and tenant != provided:
        raise SourceAccessError("tenant_mismatch")
    return tenant


def listing_record(source: str, target: Mapping, *, source_id, url, title,
                   tenant="", requisition="", updated="", metadata=None, text="",
                   detail_url="") -> dict:
    """Normalize source data; location filters are search context, not job facts."""
    if not isinstance(url, str) or not isinstance(title, str) or not title.strip():
        raise ValueError("invalid_listing")
    https_host(url)
    return {
        "source": source, "source_job_id": str(source_id or ""),
        "canonical_url": url, "title": title.strip(), "company": str(target.get("company") or target.get("name") or ""),
        "market": str(target.get("market") or ""), "provider_tenant": tenant,
        "requisition": str(requisition or ""), "listing_updated_at": str(updated or ""),
        "metadata": metadata or {}, "text": text, "detail_url": detail_url,
    }


def snapshot(listing: Mapping, text: str, *, complete: bool, metadata=None, reason="") -> dict:
    return {"url": str(listing.get("canonical_url") or listing.get("url") or ""),
            "text": text, "complete": complete and bool(text.strip()),
            "metadata": dict(metadata or listing.get("metadata") or {}), "reason": reason}


def _has_boundary(value: Mapping) -> bool:
    return value.get("exact_result") is False or value.get("broadened") is True


def access_failure(error: Exception, fallback: str) -> str:
    """Preserve only recognized, secret-free transport classifications."""
    if isinstance(error, SourceAccessError) and str(error) in {
            "http_429", "http_500", "http_502", "http_503", "http_504"}:
        return str(error)
    name = type(error).__name__
    return name if transient_reason(name) else fallback


class AdapterBase:
    provider = "company_site"

    def __init__(self, *, transport=None, browser: BrowserPort | None = None, connector=None):
        self.transport, self.browser, self.connector = transport, browser, connector

    def json(self, url: str):
        result = get_response(self.transport, url)
        if result.status != 200 or blocked_page(result.body):
            raise SourceAccessError(f"http_{result.status}" if result.status != 200 else "access_blocked")
        return json.loads(result.body)

    def discover(self, target: Mapping) -> DiscoveryResult:
        """A missing approved browser is explicitly incomplete."""
        if self.browser is None:
            return DiscoveryResult(reason="approved_browser_required")
        try:
            result = self.browser.discover(self.provider, target)
            if not isinstance(result, DiscoveryResult):
                raise ValueError("invalid_browser_contract")
            listings = []
            for item in result.listings:
                if self.provider == "linkedin" and _has_boundary(item):
                    return DiscoveryResult(listings, True, "exact_result_boundary", result.pages)
                url = item.get("canonical_url")
                https_host(url)
                if not all(isinstance(item.get(key), str) and item[key].strip()
                           for key in ("canonical_url", "title")):
                    return DiscoveryResult(listings, False, "invalid_browser_listing", result.pages)
                if self.provider in {"linkedin", "indeed"}:
                    # External ATS URLs need independent approval, not a result-card link.
                    host = https_host(url)
                    suffixes = ("linkedin.com",) if self.provider == "linkedin" else ("indeed.com", "indeed.co.uk", "indeed.fr")
                    if not any(host == suffix or host.endswith("." + suffix) for suffix in suffixes):
                        return DiscoveryResult(listings, False, "unverified_browser_result_origin", result.pages)
                if self.provider == "workday" and not https_host(url).endswith(".myworkdayjobs.com"):
                    return DiscoveryResult(listings, False, "unverified_workday_tenant", result.pages)
                listings.append(dict(item, source=self.provider))
            return DiscoveryResult(listings, result.complete, result.reason, result.pages)
        except (ValueError, KeyError, TypeError, OSError, AttributeError) as error:
            return DiscoveryResult(reason=access_failure(error, "browser_access_or_contract_failure"))

    def detail(self, listing: Mapping) -> dict:
        if self.browser is None:
            return snapshot(listing, "", complete=False, reason="approved_browser_required")
        try:
            value = self.browser.detail(self.provider, listing)
            url = str(value["url"])
            expected = str(listing.get("canonical_url") or listing.get("url"))
            if https_host(url) != https_host(expected) or url != expected:
                return snapshot(listing, "", complete=False, reason="unverified_detail_identity")
            text = value.get("text")
            if not isinstance(text, str) or value.get("complete") is not True:
                reason = str(value.get("reason", ""))
                if not re.fullmatch(r"(?:browser_detail_incomplete:)?[A-Za-z_]+", reason) or not transient_reason(reason):
                    reason = "incomplete_browser_snapshot"
                return snapshot(listing, "", complete=False, reason=reason)
            return snapshot(listing, text, complete=True, metadata=value.get("metadata"))
        except (ValueError, KeyError, TypeError, OSError) as error:
            return snapshot(listing, "", complete=False, reason=access_failure(error, "browser_access_or_contract_failure"))
