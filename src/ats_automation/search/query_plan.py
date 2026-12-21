"""Deterministic, policy-derived query tactics for approved job platforms.

The URL supplies a search seed, not proof that native filter controls were honored.
Every tactic carries explicit instructions and a distinct identity for source receipts.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit, urlunsplit

from .catalog import DEFERRED_PROVIDERS

MARKETS = {"US": ("United States", "www.indeed.com"),
           "FR": ("France", "fr.indeed.com"),
           "GB": ("United Kingdom", "uk.indeed.com")}
LINKEDIN_GEOGRAPHIES = {"United States": "103644278", "France": "105015875",
                        "United Kingdom": "101165590"}
ROLE_KEYS = ("priority_roles", "secondary_roles", "additional_roles")
VERSION = 1


def load_query_policy(root: Path) -> dict:
    file = root / "recherche_emploi/config/job_search_keywords.json"
    return json.loads(file.read_text(encoding="utf-8"))


def _roles(policy: dict) -> list[str]:
    roles = policy.get("role_terms") or [role for key in ROLE_KEYS for role in policy.get(key, [])]
    if not isinstance(roles, list) or not roles or any(not isinstance(role, str) or not role.strip()
                                                      for role in roles):
        raise ValueError("invalid_role_query_policy")
    return list(dict.fromkeys(roles))


def _with_query(url: str, values: dict[str, str]) -> str:
    parsed = urlsplit(url)
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urlencode(values), ""))


def _tactic(entry: dict, market: str, *, url: str, query: str, name: str,
            native_filters: dict, max_age: int, terminal: str) -> dict:
    planned = {
        "version": VERSION, "name": name, "keywords": query, "location": MARKETS[market][0],
        "native_filters": native_filters, "maximum_age_days": max_age, "terminal": terminal,
    }
    marker = hashlib.sha256(json.dumps({"url": url, "market": market, "plan": planned},
                                      sort_keys=True).encode()).hexdigest()[:16]
    return {**entry, "id": f"{entry['id']}-{marker}", "catalog_id": entry["id"], "url": url,
            "market": market, "company": entry.get("company") or entry.get("name", ""),
            "query_plan": planned}


def planned_targets(rows: list[dict], policy: dict) -> list[dict]:
    """Expand platform tactics in policy market order; direct ATS feeds remain broad."""
    roles = _roles(policy)
    max_age = policy.get("scope", {}).get("maximum_posting_age_days")
    if type(max_age) is not int or max_age < 14:
        raise ValueError("invalid_posting_age_policy")
    targets = []
    for market, (location, indeed_host) in MARKETS.items():
        for entry in rows:
            if entry.get("market") not in (market, "all"):
                continue
            provider = entry["provider"]
            if provider in DEFERRED_PROVIDERS:
                continue
            if provider == "linkedin":
                primary = policy.get("priority_roles", [])
                common = " OR ".join(primary)
                queries = list(dict.fromkeys(([common] if common else []) + [
                    role for role in roles if role not in primary]))
                for query in queries:
                    # Native selectors, including entry level, can change. Use
                    # actual observed labels as receipt evidence, not guessed
                    # platform-internal filter codes.
                    url = _with_query("https://www.linkedin.com/jobs/search/", {
                        "keywords": query, "location": location, "geoId": LINKEDIN_GEOGRAPHIES[location]})
                    for profile, easy, experience in (
                        ("easy_apply_entry_level", "enabled", "entry_level"),
                        ("classic_entry_level", "unrestricted", "entry_level"),
                        ("easy_apply_unrestricted_seniority", "enabled", "unrestricted"),
                        ("classic_unrestricted_seniority", "unrestricted", "unrestricted"),
                    ):
                        targets.append(_tactic(entry, market, url=url, query=query,
                            name=profile, native_filters={"job_type": "full_time",
                            "date_posted": "past_month", "experience_level": experience,
                            "easy_apply": easy}, max_age=max_age,
                            terminal="exact_result_boundary_or_exhaustion"))
            elif provider == "indeed":
                for query in roles:
                    url = _with_query(f"https://{indeed_host}/jobs", {"q": query, "l": location})
                    for profile, date_filter, sort in (
                        ("recent_14_days", "past_14_days", "date"),
                        ("date_order_to_policy_window", "unrestricted", "date"),
                    ):
                        targets.append(_tactic(entry, market, url=url, query=query, name=profile,
                            native_filters={"job_type": "full_time", "date_posted": date_filter,
                                            "sort": sort, "experience_level": "unrestricted"},
                            max_age=max_age, terminal="exhaustive_pagination"))
            else:
                targets.append({**entry, "market": market,
                                "company": entry.get("company") or entry.get("name", "")})
    return targets


def verify_observed_scope(plan: dict, observed: dict) -> bool:
    """Compare normalized native UI observations to every required tactic field."""
    if not isinstance(observed, dict) or set(observed) != {"keywords", "location", "native_filters"}:
        return False
    return (observed["keywords"] == plan["keywords"] and observed["location"] == plan["location"]
            and observed["native_filters"] == plan["native_filters"])


def verify_pages(plan: dict, pages: list, coverage: dict, rows: list) -> bool:
    """Require one observed page/cursor identity and exact-result count per page.

    Provider receipts may report partial coverage; full coverage requires page
    accounting, actual native filters and an evidenced terminal indicator.
    """
    if not isinstance(pages, list) or len(pages) != coverage["pages"]:
        return False
    seen = set()
    seen_urls = set()
    for i, page in enumerate(pages, 1):
        if not isinstance(page, dict) or not {"number", "url", "fingerprint", "exact_count"} <= set(page) <= {"number", "url", "fingerprint", "exact_count", "observed_scope"}:
            return False
        if type(page["number"]) is not int or page["number"] != i:
            return False
        if not isinstance(page["url"], str):
            return False
        if coverage["complete"] and page["url"] in seen_urls:
            return False
        seen_urls.add(page["url"])
        parsed = urlsplit(page["url"])
        query = parse_qs(parsed.query)
        # A complete observation must remain scoped to the planned term. The
        # receipt may preserve provider-specific pagination and filter params.
        location = query.get("l", []) + query.get("location", [])
        geography = query.get("geoId", [])
        expected_geo = LINKEDIN_GEOGRAPHIES.get(plan["location"])
        linkedin = parsed.hostname == "linkedin.com" or (parsed.hostname or "").endswith(".linkedin.com")
        expected_indeed = next((host for label, host in MARKETS.values() if label == plan["location"]), "")
        if linkedin:
            scope_matches = geography == [expected_geo] and (not location or location == [plan["location"]])
        else:
            scope_matches = parsed.hostname == expected_indeed and location == [plan["location"]] and not geography
        if coverage["complete"] and (query.get("q", []) + query.get("keywords", []) != [plan["keywords"]]
                or not scope_matches or not verify_observed_scope(plan, page.get("observed_scope"))):
            return False
        fingerprint = page["fingerprint"]
        if (not isinstance(fingerprint, str) or len(fingerprint) != 64
                or any(c not in "0123456789abcdef" for c in fingerprint) or fingerprint in seen):
            return False
        seen.add(fingerprint)
        if type(page["exact_count"]) is not int or page["exact_count"] < 0:
            return False
        if coverage["complete"] and page["exact_count"] != sum(row["page"] == i for row in rows):
            return False
    if coverage["complete"] and (not pages or pages[-1]["url"] != coverage["terminal_url"]):
        return False
    return True
