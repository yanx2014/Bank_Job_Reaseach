"""Strict private browser-observation bridge for read-only job discovery.

A coordinator captures observations through an authorized browser tool, never
via fabricated selectors. This validates receipt identity, freshness, scope,
coverage and direct vacancy URLs. It cannot itself attest the observations
occurred: live acceptance requires separately verified browser evidence.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Mapping
from urllib.parse import parse_qs, urlsplit

from .base import DiscoveryResult, snapshot
from ..health import https_host
from ..identity import normalize_url, digest
from ..query_plan import verify_observed_scope, verify_pages


PROVIDERS = {"linkedin", "indeed", "workday"}
MARKETS = {"US", "FR", "GB"}
SAFE_ID = re.compile(r"[A-Za-z0-9._-]{1,160}\Z")
ROOT_FIELDS = {"version", "scope", "captured_at", "capture_method", "coverage", "listings"}
SCOPE_FIELDS = {"id", "url", "provider", "market", "company", "tenant", "query_plan"}
COVERAGE_FIELDS = {"complete", "pages", "terminal", "terminal_evidence", "terminal_url"}
TACTIC_COVERAGE_FIELDS = {"observed_scope", "page_observations"}
LISTING_FIELDS = {"canonical_url", "source_job_id", "title", "company", "provider_tenant",
                  "requisition", "linkedin_fit", "page", "exact_result", "snapshot"}
SNAPSHOT_FIELDS = {"url", "title", "text", "complete", "completeness_evidence", "metadata"}
METADATA_FIELDS = {"active", "publication_date", "employment_type", "location_city", "location_region",
                   "location_country", "market", "work_country", "work_arrangement",
                   "employer_headquarters_country", "employer_global_employee_count", "employer_employee_band"}
BLOCKED_TERMINALS = {"access_blocked", "login_required", "challenge", "unsupported_pagination",
                     "unverified_exhaustion", "incomplete", "source_error"}
COMPLETE_TERMINALS = {"exhausted", "empty_results", "exact_result_boundary"}
BOUNDARY = (
    "we found more results", "we found more jobs", "results that may not be an exact match",
    "results that might still be a good fit", "difficult to find exact matches",
    "nous avons trouvé plus de résultats", "nous avons eu du mal à trouver des correspondances exactes",
)
SENSITIVE = re.compile(
    r"(?i)(?:\b(?:password|access_token|refresh_token|session_cookie|authorization)\s*[:=]"
    r"|\bBearer\s+[A-Za-z0-9._-]{15,}|\b(?:cookie|csrf|xsrf)\s*[:=]"
    r"|https?://[^\s]+[?&](?:token|auth|session|signature|code)="
    r"|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})"
)


def scope_for(provider: str, target: Mapping) -> dict:
    if provider not in PROVIDERS:
        raise ValueError("unsupported_receipt_provider")
    scope = {
        "id": str(target.get("id") or ""),
        "url": str(target.get("url") or target.get("career_url") or ""),
        "provider": provider,
        "market": str(target.get("market") or ""),
        "company": str(target.get("company") or target.get("name") or ""),
        "tenant": str(target.get("tenant") or target.get("provider_tenant") or ""),
    }
    if not SAFE_ID.fullmatch(scope["id"]) or scope["market"] not in MARKETS or not scope["company"]:
        raise ValueError("invalid_receipt_scope")
    scope["url"] = normalize_url(scope["url"])
    if target.get("query_plan"):
        scope["query_plan"] = target["query_plan"]
    _source_host(scope["url"], scope)
    return scope


def receipt_path(directory: Path, provider: str, target: Mapping) -> Path:
    scope = scope_for(provider, target)
    identifier = digest(json.dumps(scope, sort_keys=True))
    return Path(directory) / (identifier + ".json")


def _source_host(url: str, scope: Mapping) -> str:
    host = https_host(url)
    provider = scope["provider"]
    suffixes = ("linkedin.com",) if provider == "linkedin" else (
        ("indeed.com", "indeed.co.uk", "indeed.fr") if provider == "indeed" else ())
    if suffixes:
        if not any(host == suffix or host.endswith("." + suffix) for suffix in suffixes):
            raise ValueError("wrong_provider_origin")
    elif not host.endswith(".myworkdayjobs.com") or host != https_host(scope["url"]):
        raise ValueError("wrong_workday_tenant")
    return host


def _direct_job(url: str, identifier: str, scope: Mapping) -> str:
    host = _source_host(url, scope)
    parsed = urlsplit(url)
    canonical = normalize_url(url)
    if canonical != url or parsed.fragment or not SAFE_ID.fullmatch(identifier):
        raise ValueError("noncanonical_job_url")
    parts = parsed.path.strip("/").split("/")
    query = parse_qs(parsed.query)
    provider = scope["provider"]
    if provider == "linkedin":
        if len(parts) != 3 or parts[:2] != ["jobs", "view"] or query:
            raise ValueError("non_job_linkedin_url")
        match = re.search(r"(?:^|-)([0-9]+)$", parts[2])
        if not match or match[1] != identifier:
            raise ValueError("linkedin_job_id_mismatch")
    elif provider == "indeed":
        if parts != ["viewjob"] or query != {"jk": [identifier]}:
            raise ValueError("indeed_job_id_mismatch")
    else:
        if "job" not in parts or query or len(parts) < 3 or not parts[-1].endswith("_" + identifier):
            raise ValueError("workday_job_id_mismatch")
        prefix = urlsplit(scope["url"]).path.strip("/").split("/")
        # Where the employer-specific site is supplied, keep its exact route
        # prefix. Language selectors may vary only if the capture target includes them.
        if prefix != [""] and parts[:len(prefix)] != prefix:
            raise ValueError("workday_site_scope_mismatch")
    return host


def _text(value, *, maximum: int, required: bool = True) -> str:
    if (not isinstance(value, str) or (required and not value.strip()) or len(value) > maximum
            or SENSITIVE.search(value)):
        raise ValueError("invalid_or_sensitive_receipt_text")
    return value


def _keys(value, required: set[str], allowed: set[str]):
    if not isinstance(value, dict) or not required <= value.keys() or not value.keys() <= allowed:
        raise ValueError("invalid_receipt_fields")


class SourceReceiptPort:
    """Read-only BrowserPort implementation for a verified private receipt."""

    def __init__(self, directory: Path, *, now=None):
        self.directory = Path(directory)
        self.now = now or (lambda: datetime.now(timezone.utc))

    def has_receipt(self, provider: str, target: Mapping) -> bool:
        try:
            return receipt_path(self.directory, provider, target).is_file()
        except (ValueError, KeyError, TypeError):
            return False

    def _load(self, scope: Mapping) -> tuple[dict, list[dict]]:
        path = receipt_path(self.directory, scope["provider"], scope)
        if not path.is_file() or path.stat().st_size > 5_000_000:
            raise ValueError("source_receipt_missing_or_oversized")
        raw = path.read_text(encoding="utf-8")
        receipt_hash = digest(raw)
        data = json.loads(raw)
        _keys(data, ROOT_FIELDS, ROOT_FIELDS)
        if data["version"] != 1 or data["scope"] != scope or data["capture_method"] != "authorized_codex_readonly_browser":
            raise ValueError("source_receipt_scope_or_version_mismatch")
        captured = datetime.fromisoformat(data["captured_at"])
        current = self.now()
        if captured.tzinfo is None or current - captured > timedelta(hours=24) or captured > current:
            raise ValueError("stale_or_future_source_receipt")
        coverage = data["coverage"]
        tactic = scope.get("query_plan")
        required = COVERAGE_FIELDS | TACTIC_COVERAGE_FIELDS if tactic else COVERAGE_FIELDS
        _keys(coverage, required, required)
        if type(coverage["complete"]) is not bool or type(coverage["pages"]) is not int or coverage["pages"] < 0:
            raise ValueError("invalid_source_coverage")
        expected_terminal = COMPLETE_TERMINALS if coverage["complete"] else BLOCKED_TERMINALS
        if coverage["terminal"] not in expected_terminal:
            raise ValueError("invalid_terminal_coverage")
        _text(coverage["terminal_url"], maximum=2000)
        _source_host(coverage["terminal_url"], scope)
        if normalize_url(coverage["terminal_url"]) != coverage["terminal_url"]:
            raise ValueError("noncanonical_terminal_url")
        evidence = _text(coverage["terminal_evidence"], maximum=1000)
        if coverage["complete"] and (not coverage["pages"] or not evidence):
            raise ValueError("missing_terminal_evidence")
        if coverage["terminal"] in {"exhausted", "empty_results"}:
            markers = ("no more results", "no more jobs", "last page", "next disabled", "next page disabled",
                       "no jobs found", "no results", "0 jobs", "0 results", "aucun résultat",
                       "dernière page", "aucune offre", "fin des résultats")
            if not any(marker in evidence.casefold() for marker in markers):
                raise ValueError("unverified_terminal_marker")
        if coverage["terminal"] == "exact_result_boundary":
            if scope["provider"] != "linkedin" or not any(marker in evidence.casefold() for marker in BOUNDARY):
                raise ValueError("unverified_linkedin_boundary")
        rows = data["listings"]
        if not isinstance(rows, list) or len(rows) > 2000:
            raise ValueError("invalid_receipt_listings")
        if rows and coverage["terminal"] == "empty_results":
            raise ValueError("contradictory_empty_coverage")
        if tactic:
            if not all(isinstance(row, dict) and "page" in row for row in rows):
                raise ValueError("invalid_page_listing")
            if not verify_pages(tactic, coverage["page_observations"], coverage, rows):
                raise ValueError("invalid_page_observations")
            for page in coverage["page_observations"]:
                _source_host(page["url"], scope)
                if normalize_url(page["url"]) != page["url"]:
                    raise ValueError("noncanonical_page_url")
            if coverage["complete"] and not verify_observed_scope(tactic, coverage["observed_scope"]):
                raise ValueError("unverified_native_filter_scope")
        seen = set()
        listings = []
        previous_page = 0
        for item in rows:
            required = {"canonical_url", "source_job_id", "title", "company", "page", "exact_result", "snapshot"}
            _keys(item, required, LISTING_FIELDS)
            url = _text(item["canonical_url"], maximum=2000)
            identifier = _text(item["source_job_id"], maximum=160)
            host = _direct_job(url, identifier, scope)
            if identifier in seen or type(item["page"]) is not int or not previous_page <= item["page"] <= coverage["pages"] or item["page"] < 1:
                raise ValueError("invalid_listing_identity_or_page")
            previous_page = item["page"]
            seen.add(identifier)
            if item["exact_result"] is not True:
                raise ValueError("nonexact_result_in_receipt")
            title = _text(item["title"], maximum=300)
            company = _text(item["company"], maximum=500)
            tenant = _text(item.get("provider_tenant", ""), maximum=160, required=False)
            req = _text(item.get("requisition", ""), maximum=160, required=False)
            if scope["provider"] == "workday" and tenant and tenant != host:
                raise ValueError("workday_job_tenant_mismatch")
            fit = _text(item.get("linkedin_fit", ""), maximum=30, required=False)
            if fit and (scope["provider"] != "linkedin" or fit.casefold() not in ("low","faible","medium","moyen","high","élevé")):
                raise ValueError("invalid_native_fit")
            detail = item["snapshot"]
            _keys(detail, SNAPSHOT_FIELDS, SNAPSHOT_FIELDS)
            if detail["url"] != url or detail["title"] != title or type(detail["complete"]) is not bool:
                raise ValueError("detail_identity_mismatch")
            text = _text(detail["text"], maximum=120_000, required=detail["complete"])
            _text(detail["completeness_evidence"], maximum=1000, required=detail["complete"])
            meta = detail["metadata"]
            _keys(meta, set(), METADATA_FIELDS)
            for value in meta.values():
                if value is not None and not isinstance(value, (str, bool, int)):
                    raise ValueError("unsupported_metadata_type")
                if isinstance(value, str):
                    _text(value, maximum=1000, required=False)
            listings.append({
                "source":scope["provider"], "canonical_url":url, "source_job_id":identifier,
                "title":title, "company":company, "market":scope["market"],
                "provider_tenant":tenant or (host if scope["provider"] == "workday" else ""),
                "requisition":req, "linkedin_fit":fit, "exact_result":True,
                "source_receipt_scope":dict(scope), "source_receipt_hash":receipt_hash,
            })
        return data, listings

    def discover(self, provider: str, target: Mapping) -> DiscoveryResult:
        try:
            scope = scope_for(provider, target)
            data, rows = self._load(scope)
            coverage = data["coverage"]
            return DiscoveryResult(rows, coverage["complete"], coverage["terminal"], coverage["pages"])
        except (ValueError, KeyError, OSError, TypeError, AttributeError):
            return DiscoveryResult(reason="source_receipt_missing_invalid_or_expired")

    def detail(self, provider: str, listing: Mapping) -> dict:
        try:
            scope = listing["source_receipt_scope"]
            if scope["provider"] != provider or scope["market"] != listing["market"]:
                raise ValueError("detail_source_scope_mismatch")
            data, rows = self._load(scope)
            # Recheck identity against the validated receipt; content mutation
            # between discovery and detail invalidates the observation.
            for index, row in enumerate(rows):
                if all(row[key] == listing[key] for key in ("canonical_url", "title", "source_job_id",
                                                            "company", "source_receipt_hash")):
                    detail = data["listings"][index]["snapshot"]
                    return snapshot(row, detail["text"], complete=detail["complete"],
                                    metadata=detail["metadata"], reason="verified_source_receipt")
            raise ValueError("receipt_detail_not_found")
        except (ValueError, KeyError, OSError, TypeError, AttributeError):
            return snapshot(listing, "", complete=False, reason="source_receipt_detail_invalid")
