"""Conservative source-scoped deterministic prefilters.

Rules select predefined, tested handlers rather than executing model-generated
regular expressions. Thresholds come from the canonical eligibility projection.
"""
from __future__ import annotations

import json
import re
from datetime import date
from decimal import Decimal
from pathlib import Path

from .checklist import result
from .identity import normalize_url, digest


CONTEXT_KINDS = {"mandatory_experience", "explicit_no_sponsorship", "annual_base_salary"}
SOURCE_NAMES = {"company_site", "linkedin", "indeed", "greenhouse", "lever", "ashby", "workday"}
_EXPERIENCE = re.compile(
    r"^(?:minimum(?: of)?|at least|required(?: experience)?[: ]|"
    r"expérience minimale(?: de)?|au moins)\s+(\d+(?:\.\d+)?)\s*(?:\+\s*)?(?:years?|ans?)"
    r"(?:\s+of\s+(?:relevant |professional |work )?experience|\s+d['’]expérience)[.!]?$", re.I
)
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
    if meta.get("publication_date"):
        try:
            age = (today - date.fromisoformat(meta["publication_date"])).days
        except (ValueError, TypeError):
            age = -1
        if age > rules["max_age_days"]:
            return reject("publication_age", "POSTING_TOO_OLD", "recency",
                          meta["publication_date"], age=age)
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
        if (entry["kind"] not in CONTEXT_KINDS or entry["id"] in seen or not entry["sources"]
                or not set(entry["sources"]) <= SOURCE_NAMES):
            raise ValueError("Invalid contextual rule")
        seen.add(entry["id"])
    return rules
