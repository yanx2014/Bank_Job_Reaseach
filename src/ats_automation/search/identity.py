"""Canonical URL and scoped source identity for indexed search storage."""
from __future__ import annotations

import hashlib
import re
import unicodedata
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode


def normalize_url(value: str) -> str:
    """Remove only known tracking parameters while preserving requisition parameters."""
    raw = urlsplit(value.strip())
    if raw.scheme.lower() != "https" or not raw.hostname or raw.username or raw.password:
        raise ValueError("Offer URL requires an absolute HTTPS origin")
    query = [(key, val) for key, val in parse_qsl(raw.query, keep_blank_values=True)
             if not key.lower().startswith("utm_") and key.lower() not in
             {"trackingid", "refid", "trk", "fbclid", "gclid"}]
    return urlunsplit(("https", raw.netloc.lower(), raw.path.rstrip("/") or "/",
                       urlencode(sorted(query)), ""))


def normalized(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", value)
                  .encode("ascii", "ignore").decode().casefold()).strip("-")


def city_key(country: str, region: str, city: str) -> str:
    """Include geographic scope so identically named cities do not share quotas."""
    name = normalized(city)
    if name in {"nyc", "new-york-city"} and country.upper() == "US":
        name = "new-york"
    return ":".join((country.upper(), normalized(region), name))


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def aliases(listing: dict) -> set[str]:
    result = {"url:" + normalize_url(listing["canonical_url"])}
    source = listing.get("source", "")
    if listing.get("source_job_id"):
        # ATS identifiers are tenant-specific, unlike global board identifiers.
        scope = listing.get("provider_tenant") or urlsplit(listing["canonical_url"]).hostname
        result.add(f"source:{source}:{scope}:{listing['source_job_id']}")
    if listing.get("requisition") and listing.get("provider_tenant"):
        result.add(f"req:{source}:{listing['provider_tenant']}:{listing['requisition']}")
    return result
