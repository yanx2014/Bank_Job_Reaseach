"""Conservative source-scoped deterministic prefilters.

Rules select predefined, tested handlers rather than executing model-generated
regular expressions. Thresholds come from the canonical eligibility projection.
"""
from __future__ import annotations

import json
import re
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

from .checklist import result
from .identity import normalize_url, digest


CONTEXT_KINDS = {"mandatory_experience", "explicit_no_sponsorship", "annual_base_salary",
                 "mandatory_qualification_bullet_years"}
SOURCE_NAMES = {"company_site", "linkedin", "indeed", "greenhouse", "lever", "ashby", "workday"}
_EXPERIENCE = re.compile(
    r"^(?:minimum(?: of)?|at least|required(?: experience)?[: ]|"
    r"expérience minimale(?: de)?|au moins)\s+(\d+(?:\.\d+)?)\s*(?:\+\s*)?(?:years?|ans?)"
    r"(?:\s+of\s+(?:relevant |professional |work )?experience|\s+d['’]expérience)[.!]?$", re.I
)
# Verified Thread AI Ashby layout separates qualifications from optional items.
_QUALIFICATION_HEADING = re.compile(r"what we['’]re looking for:?", re.I)
_OPTIONAL_HEADING = re.compile(r"nice to haves?:?", re.I)
_FIRST_EXPERIENCE_BULLET = re.compile(r"[-•]\s+(\d+(?:\.\d+)?)\+\s+years?\s+of\s+"
                                     r"(?:[^\n]*?\bexperience\b)[^\n]*", re.I)
_EXPERIENCE_WAIVER = re.compile(r"\b(?:equivalent|comparable|alternative|instead|waiv\w*|"
                                r"not required|not a hard requirement|not (?:essential|mandatory|strictly required)|"
                                r"(?:less|fewer) (?:years? (?:of )?)?experience|flexible|may substitute|degree in lieu)\b", re.I)
_OPTIONAL_BULLET = re.compile(r"\b(?:or|preferred|ideally|bonus|nice to have|desirable|"
                              r"optional|a plus|helpful|not required)\b", re.I)
_NO_SPONSORSHIP = re.compile(
    r"^(?:(?:visa\s+)?sponsorship (?:is |will be )?not (?:available|provided|offered|supported)|"
    r"(?:visa\s+)?sponsorship (?:is )?unavailable|"
    r"we (?:do not|will not|cannot|can't) (?:provide|offer) (?:visa\s+)?sponsorship|"
    r"no visa sponsorship (?:is )?(?:available|offered|provided)|"
    r"aucun sponsoring de visa (?:n'est |ne sera )?(?:disponible|fourni))[.!]?$", re.I
)
_ANNUAL_BASE = re.compile(
    r"^(?:annual base salary|base annual salary|salaire de base annuel)[: ]+"
    r"(?P<currency>USD|EUR|GBP)\s*(?P<low>\d+(?:,\d{3})*(?:\.\d{1,2})?[kK]?)"
    r"(?:\s*[-–—]\s*(?:USD\s*|EUR\s*|GBP\s*)?(?P<high>\d+(?:,\d{3})*(?:\.\d{1,2})?[kK]?))?[.!]?$", re.I
)
# Treat full sentences or lines as scope; never match a fragment extracted from a
# sentence that also says "preferred", negates the clause or offers alternatives.
_SENTENCE = re.compile(r"(?<!\d)[.!?](?=\s+|$)|(?<=\d)[.!?](?=\s+|$)|[\n;]")


def _amount(raw: str) -> Decimal:
    value = raw.replace(",", "")
    return Decimal(value[:-1]) * 1000 if value.lower().endswith("k") else Decimal(value)


def _lines(text: str) -> list[str]:
    return [part.strip(" \t•") for part in _SENTENCE.split(text) if part.strip()]


def _market(listing: dict, snapshot: dict) -> str:
    """A search filter is not proof of actual work country/market."""
    meta = snapshot.get("metadata") or {}
    value = meta.get("market") or meta.get("location_country")
    if value in ("US", "FR", "GB") and value == listing.get("market"):
        return value
    text = snapshot.get("text", "")
    patterns = {
        "US": r"\b(?:on-site|hybrid|remote) in (?:the )?United States\b",
        "FR": r"\b(?:on-site|hybrid|remote) in France\b",
        "GB": r"\b(?:on-site|hybrid|remote) in (?:the )?United Kingdom\b",
    }
    wanted = listing.get("market")
    observed = [code for code, pattern in patterns.items() if re.search(pattern, text, re.I)]
    return wanted if observed == [wanted] else ""


def _evidence(listing: dict, snapshot: dict, *, rule: str, reason: str, gate: str,
              excerpt: str, facts: dict) -> dict:
    return result("REFUSED", [reason], market=listing.get("market", ""), rule=rule,
                  deterministic_gate=gate, source_evidence={
                      "source": listing.get("source"), "url": listing.get("canonical_url"),
                      "excerpt": excerpt, "facts": facts, "content_hash": digest(snapshot.get("text", "")),
                  })


def _verified_snapshot(listing: dict, snapshot: dict) -> bool:
    try:
        return bool(snapshot.get("complete") and isinstance(snapshot.get("text"), str)
                    and snapshot["text"].strip()
                    and normalize_url(snapshot.get("url", "")) == normalize_url(listing["canonical_url"]))
    except (ValueError, KeyError, TypeError, AttributeError):
        return False


def valid_context_scope(rule: dict) -> bool:
    """The learned handler supports only the observed tenant and source layout."""
    if (rule.get("kind") not in CONTEXT_KINDS or not isinstance(rule.get("sources"), list)
            or not rule["sources"] or not set(rule["sources"]) <= SOURCE_NAMES):
        return False
    if rule.get("market") not in (None, "", "US", "FR", "GB"):
        return False
    if rule["kind"] == "mandatory_qualification_bullet_years":
        return rule["sources"] == ["ashby"] and rule.get("tenant") == "thread-ai"
    return "tenant" not in rule


def _qualification_bullet(listing: dict, text: str, rule: dict):
    url = urlsplit(listing["canonical_url"])
    identifier = listing.get("source_job_id", "")
    if (not valid_context_scope(rule) or listing.get("provider_tenant") != rule["tenant"]
            or url.netloc.lower() != "jobs.ashbyhq.com" or not isinstance(identifier, str)
            or not re.fullmatch(r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}", identifier)
            or url.path.strip("/").split("/") != [rule["tenant"], identifier]):
        return None
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    headings = [index for index, line in enumerate(lines) if _QUALIFICATION_HEADING.fullmatch(line)]
    if len(headings) != 1:
        return None
    start = headings[0] + 1
    ends = [index for index in range(start, len(lines)) if _OPTIONAL_HEADING.fullmatch(lines[index])]
    if len(ends) != 1 or not start < ends[0]:
        return None
    section = lines[start:ends[0]]
    if (not all(line.startswith(("- ", "• ")) for line in section)
            or _EXPERIENCE_WAIVER.search(text) or _OPTIONAL_BULLET.search(section[0])
            or any(re.match(r"[-•]\s+or\b", line, re.I) for line in section[1:])
            or any(re.search(r"\bor\s+(?:\d+|one|two|three|four|five|six|an?\s+degree|equivalent)\b",
                                line, re.I) for line in section[1:])):
        return None
    match = _FIRST_EXPERIENCE_BULLET.fullmatch(section[0])
    if not match:
        return None
    return match[1], lines[start - 1] + "\n" + section[0]


def _publication_age(listing: dict, snapshot: dict, today: date) -> tuple[str, str, int] | None:
    """Use publication metadata only; creation, edit and unknown dates are inconclusive."""
    meta = snapshot.get("metadata") or {}
    source = listing.get("source")
    url = urlsplit(listing["canonical_url"])
    tenant, identifier = listing.get("provider_tenant"), listing.get("source_job_id")
    provider_field = None
    if source == "greenhouse" and url.netloc.lower() in {
        "boards.greenhouse.io", "job-boards.greenhouse.io", "job-boards.eu.greenhouse.io"
    } and tenant and identifier and str(identifier).isdecimal():
        if url.path.strip("/").split("/") == [tenant, "jobs", str(identifier)]:
            provider_field = "first_published"
    elif source == "ashby" and url.netloc.lower() == "jobs.ashbyhq.com" and tenant and identifier:
        if url.path.strip("/").split("/") == [tenant, str(identifier)]:
            provider_field = "publishedAt"
    fields = ["publication_date", "datePosted"]
    if provider_field:
        fields.insert(0, provider_field)
    values = [(field, meta[field]) for field in fields if meta.get(field) not in (None, "")]
    if not values:
        return None
    dates = set()
    for _, value in values:
        if not isinstance(value, str):
            return None
        try:
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                dates.add(date.fromisoformat(value))
            elif re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", value):
                timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
                dates.update((timestamp.date(), timestamp.astimezone(timezone.utc).date()))
            else:
                return None
        except ValueError:
            return None
    # Conflicting or timezone-ambiguous publication dates are sent to analysis.
    if len(dates) != 1:
        return None
    age = (today - next(iter(dates))).days
    return values[0][0], values[0][1], age


def prefilter(listing: dict, snapshot: dict, rules: dict, *, today: date) -> dict | None:
    """Only conclusive source facts are refusals; ambiguous free text falls through."""
    meta = snapshot.get("metadata") or {}
    def reject(rule, reason, gate, excerpt, **facts):
        return _evidence(listing, snapshot, rule=rule, reason=reason, gate=gate,
                         excerpt=excerpt, facts=facts)
    if listing.get("source") == "linkedin" and listing.get("linkedin_fit", "").casefold() in {"low", "faible"}:
        return reject("linkedin_explicit_low", "LOW_LINKEDIN_FIT", "native_fit", str(listing["linkedin_fit"]))
    if not _verified_snapshot(listing, snapshot):
        return None
    if meta.get("active") is False:
        return reject("inactive", "INACTIVE_JOB", "active", "active=false")
    publication = _publication_age(listing, snapshot, today)
    if publication and publication[2] > rules["max_age_days"]:
        field, value, age = publication
        return reject("publication_age", "POSTING_TOO_OLD", "recency",
                      f"{field}={value}", age=age, publication_field=field,
                      evaluated_on=today.isoformat())
    employment = str(meta.get("employment_type", "")).casefold()
    if employment in rules["excluded_employment_types"]:
        return reject("structured_employment_type", "EXCLUDED_EMPLOYMENT", "contract",
                      employment, employment_type=employment)
    text = snapshot["text"]
    source = listing.get("source")
    market = _market(listing, snapshot)
    ambiguous_experience = bool(re.search(
        r"\b(?:equivalent experience|equivalent education|or a degree|or equivalent|experience preferred|"
        r"years? (?:of experience )?preferred|not required|équivalent|ou diplôme|souhaité)\b", text, re.I))
    for rule in rules.get("context_rules", []):
        if source not in rule["sources"]:
            continue
        if rule.get("market") and rule["market"] != market:
            continue
        kind = rule["kind"]
        if kind == "mandatory_qualification_bullet_years":
            found = _qualification_bullet(listing, text, rule)
            if found and Decimal(found[0]) > rules["maximum_required_experience_years"]:
                return reject(rule["id"], "MANDATORY_EXPERIENCE_EXCEEDED", "experience", found[1],
                              minimum_years=found[0], tenant=rule["tenant"])
            continue
        for clause in _lines(text):
            if kind == "mandatory_experience":
                match = _EXPERIENCE.fullmatch(clause)
                if (match is not None and not ambiguous_experience
                        and Decimal(match[1]) > rules["maximum_required_experience_years"]):
                    return reject(rule["id"], "MANDATORY_EXPERIENCE_EXCEEDED", "experience", clause,
                                  minimum_years=match[1])
            elif kind == "explicit_no_sponsorship" and market in rules["sponsorship_required_markets"]:
                # Remote work outside the listed market changes the authorization jurisdiction.
                if (meta.get("work_country") == market or re.search(
                    r"\b(?:on-site|hybrid) in (?:the )?" +
                    ("United States" if market == "US" else "United Kingdom") + r"\b", text, re.I)):
                    if _NO_SPONSORSHIP.fullmatch(clause):
                        return reject(rule["id"], "SPONSORSHIP_UNAVAILABLE", "work_authorization", clause,
                                      work_country=market)
            elif kind == "annual_base_salary" and market in rules["minimum_annual_base_salary_by_market"]:
                match = _ANNUAL_BASE.fullmatch(clause)
                threshold = rules["minimum_annual_base_salary_by_market"][market]
                if match and match["currency"].upper() == threshold["currency"]:
                    # Multiple salary disclosures may be alternatives or show different markets.
                    if len([line for line in _lines(text) if _ANNUAL_BASE.fullmatch(line)]) != 1:
                        continue
                    if match["high"] and (_amount(match["high"]) < _amount(match["low"])):
                        continue
                    currencies = set(re.findall(r"\b(?:USD|EUR|GBP)\b", clause, re.I))
                    if len({currency.upper() for currency in currencies}) != 1:
                        continue
                    amount = _amount(match["high"] or match["low"])
                    if amount < threshold["amount"]:
                        return reject(rule["id"], "SALARY_BELOW_MARKET_MINIMUM", "salary", clause,
                                      annual_base_max=str(amount), currency=threshold["currency"])
    return None


def load_rules(path: Path) -> dict:
    rules = json.loads(path.read_text(encoding="utf-8"))
    policy = json.loads((path.parent / "eligibility_policy.json").read_text(encoding="utf-8"))
    preferences = policy["search_preferences"]
    rules["max_age_days"] = policy["maximum_posting_age_days"]
    rules["maximum_required_experience_years"] = preferences["experience_years"]["maximum"]
    rules["minimum_annual_base_salary_by_market"] = preferences["minimum_annual_base_salary_by_market"]
    rules["sponsorship_required_markets"] = [
        country for country, value in policy["work_authorization"].items()
        if country in ("US", "GB") and value["sponsorship_required"] == "yes"
    ]
    seen = set()
    for entry in rules.get("context_rules", []):
        if not valid_context_scope(entry) or entry["id"] in seen:
            raise ValueError("Invalid contextual rule")
        seen.add(entry["id"])
    return rules
