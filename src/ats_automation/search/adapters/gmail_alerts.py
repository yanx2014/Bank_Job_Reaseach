"""Read-only private URL receipt bridge for authorized Codex Gmail searches."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, quote, urlsplit

from .base import AdapterBase, DiscoveryResult, snapshot
from ..health import https_host


ROOT_FIELDS = {"version", "captured_at", "window_days", "pages", "complete", "unresolved_count", "listings"}
ROW_FIELDS = {"canonical_url", "source_job_id", "title", "company", "alert_reference",
              "market", "provider_tenant", "requisition", "verified_host"}
REQUIRED_FIELDS = {"canonical_url", "source_job_id", "title", "company", "alert_reference"}
TOKEN = re.compile(r"[A-Za-z0-9._-]{1,150}\Z")
MESSAGE_REFERENCE = re.compile(r"[a-fA-F0-9]{64}\Z")


def _identify_direct_url(url: str, item: dict) -> tuple[str, str, str]:
    """Bind the canonical URL to its provider identity and reject click URLs."""
    from ..discovery import provider_for_url
    host = https_host(url)
    parsed = urlsplit(url)
    if parsed.fragment:
        raise ValueError("unverified_url_fragment")
    provider = provider_for_url(url)
    parts = parsed.path.strip("/").split("/")
    job_id = str(item.get("source_job_id") or "")
    tenant = str(item.get("provider_tenant") or "")
    query = parse_qs(parsed.query, keep_blank_values=True)
    if provider == "greenhouse":
        if len(parts) != 3 or parts[1] != "jobs" or not parts[2].isdecimal() or query:
            raise ValueError("not_direct_greenhouse_url")
        expected_tenant, expected_id = parts[0], parts[2]
    elif provider in {"lever", "ashby"}:
        if len(parts) != 2 or not TOKEN.fullmatch(parts[1]) or query:
            raise ValueError("not_direct_posting_url")
        expected_tenant, expected_id = parts
    elif provider == "linkedin":
        if len(parts) != 3 or parts[:2] != ["jobs", "view"] or query:
            raise ValueError("not_direct_linkedin_url")
        match = re.search(r"(?:^|-)([0-9]+)$", parts[2])
        if not match:
            raise ValueError("invalid_linkedin_job_id")
        expected_tenant, expected_id = "", match.group(1)
    elif provider == "indeed":
        if parts != ["viewjob"] or set(query) != {"jk"} or len(query["jk"]) != 1:
            raise ValueError("not_direct_indeed_url")
        expected_tenant, expected_id = "", query["jk"][0]
    elif provider == "workday":
        if "job" not in parts or query or len(parts) < 3 or not parts[-1].endswith("_" + job_id):
            raise ValueError("not_direct_workday_url")
        expected_tenant, expected_id = host, job_id
    else:
        # Coordinator independently verifies the actual employer domain first.
        if (item.get("verified_host") != host or not any(
                segment.lower() in {"job", "jobs", "careers", "career", "vacancies", "position", "positions"}
                for segment in parts[:-1]) or query):
            raise ValueError("unverified_custom_job_url")
        expected_tenant, expected_id = host, job_id
    if not TOKEN.fullmatch(expected_id) or not (not expected_tenant or TOKEN.fullmatch(expected_tenant)):
        raise ValueError("invalid_provider_identity")
    if job_id != expected_id or (tenant and tenant != expected_tenant):
        raise ValueError("provider_identity_mismatch")
    return provider, expected_tenant, expected_id


class GmailReceiptConnector:
    """Load a 24-hour URL-only receipt for the authorized 30-day alert search."""

    def __init__(self, path: Path, *, now=None):
        self.path = Path(path)
        self.now = now or (lambda: datetime.now(timezone.utc))

    def discover_alerts(self, target) -> DiscoveryResult:
        try:
            if not self.path.is_file() or self.path.stat().st_size > 1_000_000:
                return DiscoveryResult(reason="gmail_receipt_missing_or_oversized")
            value = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(value, dict) or set(value) != ROOT_FIELDS:
                raise ValueError("invalid_receipt_schema")
            captured = datetime.fromisoformat(value["captured_at"].replace("Z", "+00:00"))
            if captured.tzinfo is None or captured.utcoffset() != timedelta(0):
                raise ValueError("invalid_receipt_timestamp")
            age = self.now() - captured
            if age < timedelta(0) or age >= timedelta(hours=24):
                return DiscoveryResult(reason="gmail_receipt_stale_or_future")
            counts = ("pages", "unresolved_count", "window_days")
            if (type(value["version"]) is not int or value["version"] != 1
                    or type(value["complete"]) is not bool
                    or any(type(value[f]) is not int or value[f] < 0 for f in counts)
                    or value["window_days"] != 30 or value["pages"] < 1
                    or not isinstance(value["listings"], list)):
                raise ValueError("invalid_receipt_coverage")
            rows = []
            rejected = value["unresolved_count"]
            seen = set()
            for item in value["listings"]:
                try:
                    if not isinstance(item, dict) or not REQUIRED_FIELDS <= set(item) <= ROW_FIELDS:
                        raise ValueError("invalid_receipt_row")
                    if not all(isinstance(v, str) and len(v) <= 500 for v in item.values()):
                        raise ValueError("invalid_receipt_value")
                    if (not MESSAGE_REFERENCE.fullmatch(item["alert_reference"]) or
                        not item["title"].strip() or not item["company"].strip() or
                        item.get("market", "") not in {"US", "FR", "GB", ""}):
                        raise ValueError("invalid_receipt_identity")
                    provider, tenant, job_id = _identify_direct_url(item["canonical_url"], item)
                    market = item.get("market", "")
                    selected_market = str(target.get("market") or "")
                    if market and selected_market in {"US", "FR", "GB"} and market != selected_market:
                        continue
                    key = (provider, tenant, job_id)
                    if key in seen:
                        continue
                    seen.add(key)
                    rows.append(dict(item, market=market or selected_market, detail_provider=provider,
                                     provider_tenant=tenant, source_job_id=job_id))
                except (KeyError, ValueError, TypeError):
                    rejected += 1
            complete = value["complete"] and rejected == 0
            reason = "" if complete else f"gmail_receipt_partial:{rejected}_unresolved"
            return DiscoveryResult(rows, complete, reason, value["pages"])
        except (ValueError, KeyError, TypeError, OSError, AttributeError):
            return DiscoveryResult(reason="gmail_invalid_receipt")


class GmailAlertsAdapter(AdapterBase):
    provider = "gmail_alerts"

    def discover(self, target):
        if self.connector is None:
            return DiscoveryResult(reason="authorized_gmail_connector_required")
        try:
            result = self.connector.discover_alerts(target)
            if not isinstance(result, DiscoveryResult):
                raise ValueError("invalid_connector_contract")
            listings = []
            for item in result.listings:
                https_host(item["canonical_url"])
                required = {key: item[key] for key in ("canonical_url", "source_job_id", "title", "company")}
                required.update(source=self.provider, market=str(item.get("market") or ""),
                                alert_reference=str(item.get("alert_reference") or ""))
                for key in ("detail_provider", "provider_tenant", "requisition", "verified_host"):
                    if key in item:
                        required[key] = item[key]
                listings.append(required)
            return DiscoveryResult(listings, result.complete, result.reason, result.pages)
        except (KeyError, ValueError, TypeError, OSError):
            return DiscoveryResult(reason="gmail_connector_access_or_contract_failure")

    def detail(self, listing):
        """Route vetted direct links to normal provider detail checks."""
        from ..discovery import adapter_for
        try:
            provider, tenant, job_id = _identify_direct_url(listing["canonical_url"], listing)
            if provider != listing.get("detail_provider"):
                raise ValueError("unverified_detail_provider")
            adapter = adapter_for(provider, transport=self.transport, browser=self.browser)
            direct = dict(listing, source=provider, provider_tenant=tenant, source_job_id=job_id)
            if provider == "lever":
                # Single posting endpoint avoids retrieving all descriptions.
                host = https_host(direct["canonical_url"])
                api_host = "api.eu.lever.co" if host == "jobs.eu.lever.co" else "api.lever.co"
                data = adapter.json(f"https://{api_host}/v0/postings/{quote(tenant)}/{quote(job_id)}?mode=json")
                if data.get("id") != job_id or data.get("hostedUrl") != direct["canonical_url"]:
                    raise ValueError("lever_detail_identity_mismatch")
                direct = adapter._listing(direct, data, tenant, direct["canonical_url"], job_id)
            return adapter.detail(direct)
        except (KeyError, ValueError, TypeError, OSError, AttributeError):
            return snapshot(listing, "", complete=False, reason="gmail_direct_detail_unverified")
