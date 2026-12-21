"""Strict evidence contract and mandatory qualification hook.

The analyst extracts facts; the shared eligibility engine and history lookup decide.
Missing fields are never silently defaulted to a pass.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
from datetime import date
from pathlib import Path
from typing import Any

from ..eligibility import EligibilityEngine, EligibilityPolicy, JobPosting, EligibilityStatus
from .identity import city_key, normalized, normalize_url
from .skills_inventory import load_inventory, with_inventory

REQUIRED = {
    "active", "posting_date", "role_family", "contract_type", "employer_headquarters_country",
    "employer_global_employee_count", "employer_employee_band", "legal_entity", "city",
    "region", "market", "work_arrangement", "work_country", "mandatory_experience_years",
    "verified_relevant_experience_years", "salary_disclosure", "salary_base_annual_max",
    "salary_currency", "salary_conversion_rate", "salary_conversion_evidence",
    "required_skills", "language_requirements", "indispensable_requirements",
    "posting_language", "sponsorship_available", "fit", "evidence",
}
REQUIRED_EVIDENCE = {"active", "posting_date", "role_family", "contract_type",
                     "employer_headquarters_country", "legal_entity", "city", "market",
                     "work_arrangement", "work_country", "required_skills", "posting_language"}
ROLE_KEYS = ("priority_roles", "secondary_roles", "additional_roles")


def result(outcome: str, reasons: list[str], **extra: Any) -> dict:
    return {"outcome": outcome, "reasons": reasons, **extra}


COUNTRIES = {
    "US": ("US", "USA", "United States", "États-Unis"),
    "FR": ("FR", "France"),
    "GB": ("GB", "UK", "United Kingdom", "Great Britain", "Royaume-Uni"),
}


def _country(value: str) -> str:
    key = normalized(value)
    return next((code for code, values in COUNTRIES.items()
                 if key in {normalized(v) for v in values}), key.upper())


def _words(text: str, phrase: str) -> bool:
    # Normalize case, Unicode accents, spaces and punctuation with word boundaries.
    value = normalized(phrase)
    return bool(value and re.search(r"(?:^|-)" + re.escape(value) + r"(?:-|$)", normalized(text)))


def _same_url(left: str, right: str) -> bool:
    try:
        return bool(left and right and normalize_url(left) == normalize_url(right))
    except ValueError:
        return False


def _same_origin(left: str, right: str) -> bool:
    from urllib.parse import urlsplit
    return bool(left and right and urlsplit(left).hostname and
                urlsplit(left).hostname == urlsplit(right).hostname)


def _same_offer(row: dict, listing: dict) -> bool:
    url = row.get("canonical_job_url") or row.get("source_url") or ""
    if _same_url(url, listing["canonical_url"]):
        return True
    if _same_url(row.get("application_url") or row.get("external_application_url") or "",
                 listing["canonical_url"]):
        return True
    source = normalized(row.get("source_platform") or row.get("source") or "")
    sid = row.get("source_job_id")
    if sid and source == normalized(listing["source"]) and sid == listing.get("source_job_id"):
        company = normalized(row.get("company_name") or row.get("company") or "")
        if source in {"linkedin", "indeed"} or (company and company == normalized(listing.get("company", ""))
                and _same_origin(url, listing["canonical_url"])):
            return True
    requisition = row.get("ats_requisition_id")
    if requisition and listing.get("requisition") == requisition and _same_origin(url, listing["canonical_url"]):
        tenant = listing.get("provider_tenant") or ""
        if tenant and _words(urlsplit_path(url), tenant):
            return True
    return False


def urlsplit_path(url: str) -> str:
    from urllib.parse import urlsplit
    return urlsplit(url).path


def _confirmed_history(root: Path, listing: dict, facts: dict) -> tuple[int, bool, bool]:
    """Read canonical and legacy history, without treating missing history as empty."""
    history = root / "data/job_tracking"
    offers_path, applications_path = history / "job_offers.csv", history / "applications.csv"
    legacy_path = root / "data/job_application_registry.csv"
    if not all(path.is_file() for path in (offers_path, applications_path, legacy_path)):
        return 0, False, True
    with offers_path.open(encoding="utf-8-sig", newline="") as stream:
        offers = {row["offer_id"]: row for row in csv.DictReader(stream)}
    key = city_key(_country(facts["market"]), facts["region"], facts["city"])
    entity = normalized(facts["legal_entity"])
    count = 0
    ambiguous = False
    duplicate = False
    counted = []
    with applications_path.open(encoding="utf-8-sig", newline="") as stream:
        for record in csv.DictReader(stream):
            offer = offers.get(record["offer_id"])
            if not offer:
                ambiguous = True
                continue
            confirmed = record.get("is_applied", "").lower() == "true"
            if confirmed:
                counted.append(offer)
            pending = record.get("application_status") in {"SUBMISSION_UNKNOWN", "SUBMITTING"}
            if (confirmed or pending) and _same_offer(offer, listing):
                duplicate = True
            same_entity = normalized(offer.get("legal_entity", "")) == entity
            if confirmed and same_entity:
                if not offer.get("location_city") or not offer.get("location_country"):
                    ambiguous = True
                elif city_key(_country(offer["location_country"]), offer.get("location_region", ""),
                              offer["location_city"]) == key:
                    count += 1
                elif (city_key(_country(offer["location_country"]), "", offer["location_city"])
                      == city_key(_country(facts["market"]), "", facts["city"])
                      and not (offer.get("location_region") and facts["region"])):
                    ambiguous = True
            elif confirmed and not offer.get("legal_entity") and normalized(
                    offer.get("company_name", "")) in {entity, normalized(listing.get("company", ""))}:
                ambiguous = True
    with legacy_path.open(encoding="utf-8-sig", newline="") as stream:
        for record in csv.DictReader(stream):
            if record.get("application_status", "").casefold() not in {"submitted", "submission_unknown"}:
                continue
            if _same_offer(record, listing):
                duplicate = True
            if normalized(record.get("company", "")) not in {entity, normalized(listing.get("company", ""))}:
                continue
            if _country(record.get("country", "")) != _country(facts["market"]):
                continue
            # Legacy rows lack a verified legal entity/city; canonical duplicates
            # already counted above must not consume the quota twice.
            if not any(_same_offer(record, {
                    "canonical_url": offer.get("canonical_job_url", ""),
                    "source": offer.get("source_platform", ""),
                    "source_job_id": offer.get("source_job_id", ""),
            }) for offer in counted):
                ambiguous = True
    return count, duplicate, ambiguous


_NUM = re.compile(r"(?<![A-Za-z0-9])\d+(?:[ ,.]\d{3})*(?:\.\d+)?\s*[kKmM]?(?![A-Za-z0-9])")
_EXP = re.compile(r"(?P<lower>\d+(?:\.\d+)?)\s*(?:[-–—]\s*\d+(?:\.\d+)?\s*)?\+?\s*(?:years?|ans?)\b", re.I)
_SALARY = re.compile(r"\b(?:salary|salaire|compensation|rémunération|pay range|base pay)\b|[$€£]", re.I)
_SPONSOR = re.compile(r"\b(?:visa|sponsor(?:ship|ing|ed|s)?|sponsoring|parrainage)\b", re.I)
_NEGATIVE_SPONSOR = re.compile(
    r"(?:\b(?:no|not|cannot|unable|won't|will not|does not|sans|aucun)\b[^.\n]{0,80}\bsponsor(?:ship|ing|ed)?\b)"
    r"|(?:\bsponsor(?:ship|ing|ed)?\b[^.\n]{0,40}\b(?:unavailable|not available|not provided|not offered|not supported|not eligible)\b)",
    re.I,
)


def _amounts(value: str) -> list[float]:
    amounts = []
    for match in _NUM.finditer(value):
        raw = match.group().strip().replace(",", "").replace(" ", "")
        multiplier = 1000 if raw[-1:].lower() == "k" else 1000000 if raw[-1:].lower() == "m" else 1
        if multiplier != 1:
            raw = raw[:-1]
        try:
            amounts.append(float(raw)*multiplier)
        except ValueError:
            continue
    return amounts


def _quote_matches(quote: Any, source: str) -> bool:
    return isinstance(quote, str) and bool(quote.strip()) and " ".join(
        quote.split()).casefold() in " ".join(source.split()).casefold()


def _metadata_source_values(meta: dict, paths: tuple[str, ...]) -> list[tuple[str, Any]]:
    """Resolve only the explicit source metadata paths allowed for a gate."""
    result = []
    for path in paths:
        value: Any = meta
        for part in path.split("."):
            if not isinstance(value, dict):
                value = None
                break
            value = value.get(part)
        if value is not None:
            result.append((path, value))
    return result


def _metadata_citation_matches(quote: Any, path: str, value: Any) -> bool:
    """Match exact scalar or exact labelled source value, never arbitrary prose."""
    if not isinstance(quote, str):
        return False
    accepted = {json.dumps(value, ensure_ascii=False)}
    if isinstance(value, str):
        accepted.add(value)
    labels = {path, path.rsplit(".", 1)[-1]}
    labels |= {prefix + name for name in tuple(labels) for prefix in ("metadata.", "snapshot.metadata.")}
    flat = set(accepted)
    for label in labels:
        for spelling in (label, json.dumps(label)):
            for scalar in accepted:
                for sep in (":", "=", ": ", " = "):
                    flat.add(spelling + sep + scalar)
    return " ".join(quote.split()) in {" ".join(item.split()) for item in flat}


def _postal_location_consistent(meta: dict, facts: dict) -> bool:
    """Use explicit postal components without inferring actual remote work geography.

    Provider values at Ashby's postalAddress paths are the primary posting
    location. They can establish an on-site/hybrid location only when each
    asserted component agrees with the typed source. Remote roles may permit
    another work country, which still requires independent posting evidence.
    """
    city = _metadata_source_values(meta, ("location_city", "address.addressLocality",
                                         "address.postalAddress.addressLocality"))
    region = _metadata_source_values(meta, ("location_region", "address.addressRegion",
                                           "address.postalAddress.addressRegion"))
    country = _metadata_source_values(meta, ("location_country", "address.addressCountry",
                                            "address.postalAddress.addressCountry"))
    market = _country(facts["market"])
    if any(not isinstance(value, str) or _country(value) != market for _, value in country):
        return False
    if city and any(not isinstance(value, str) or
                    city_key(market, "", value) != city_key(market, "", facts["city"])
                    for _, value in city):
        return False
    if region and any(not isinstance(value, str) or not isinstance(facts["region"], str)
                      or normalized(value) != normalized(facts["region"]) for _, value in region):
        return False
    return True


def _contract_code(value: Any) -> str:
    """Map known provider contract labels; keep unrecognized values unresolved."""
    if not isinstance(value, str):
        return ""
    key = normalized(value).replace("-", "")
    return {"fulltime": "full_time", "tempsplein": "full_time", "parttime": "part_time",
            "tempspartiel": "part_time", "internship": "internship",
            "apprenticeship": "apprenticeship", "contract": "contract",
            "temporary": "temporary", "permanent": "permanent", "cdi": "cdi", "cdd": "cdd"}.get(key, "")


def _publication_date(value: Any) -> str:
    """Accept only known publication date fields' ISO date/time values."""
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?)?", value):
        try:
            return date.fromisoformat(value[:10]).isoformat()
        except ValueError:
            return ""
    return ""

def _language_code(value: Any) -> str:
    """Normalize declared posting-language metadata; never infer it from location."""
    if not isinstance(value, str):
        return ""
    token = normalized(value)
    if token in {"english", "anglais"} or re.fullmatch(r"en(?:-[a-z]{2})?", token):
        return "en"
    if token in {"french", "francais"} or re.fullmatch(r"fr(?:-[a-z]{2})?", token):
        return "fr"
    return ""


def _validation_audit(facts: Any) -> dict:
    """Retain diagnostic shape and a stable digest without persisting raw rejected text."""
    if not isinstance(facts, dict):
        return {"response_type": type(facts).__name__}
    evidence = facts.get("evidence")
    fields = ("required_skills", "language_requirements", "indispensable_requirements")
    return {
        "facts_sha256": hashlib.sha256(json.dumps(facts, sort_keys=True, default=str).encode()).hexdigest(),
        "present_fields": sorted(REQUIRED & facts.keys()),
        "missing_fields": sorted(REQUIRED - facts.keys()),
        "list_counts": {field: len(facts[field]) if isinstance(facts.get(field), list) else None
                        for field in fields},
        "evidence_shapes": {field: {"type": type(evidence.get(field)).__name__,
                                     "count": len(evidence[field]) if isinstance(evidence.get(field), list) else None}
                            for field in fields if isinstance(evidence, dict)},
        "posting_language": facts.get("posting_language") if facts.get("posting_language") in ("en", "fr") else "unknown",
    }

def _verified_experience(root: Path, facts: dict) -> bool:
    """Bound a claimed relevant duration by dated, CV-backed evidence references."""
    supplied = facts["verified_relevant_experience_years"]
    reference = facts["evidence"].get("verified_relevant_experience_years", "")
    if type(supplied) not in (int, float) or not isinstance(reference, str):
        return False
    profile_path = root / "profile/job_application/candidate_profile.json"
    if not profile_path.is_file():
        return False
    records = json.loads(profile_path.read_text(encoding="utf-8")).get("canonical_experiences", [])
    months: set[int] = set()
    for record in records:
        if not record.get("cv_visible") or not record.get("evidence_id") or not _words(reference, record["evidence_id"]):
            continue
        description = " ".join(
            presentation.get("source_value", "") for presentation in record.get("presentations", {}).values()
        )
        if not any(_words(description, skill) for skill in facts["required_skills"]):
            continue
        start_year, start_month = map(int, record["start"].split("-"))
        end_year, end_month = map(int, record["end"].split("-"))
        start, end = start_year * 12 + start_month, end_year * 12 + end_month
        # The CV gives month-level dates. Exclude boundary months to avoid rounding up.
        months.update(range(start + 1, end))
    return supplied >= facts["mandatory_experience_years"] and len(months) >= supplied * 12


def _validate(root: Path, facts: dict, snapshot: dict, listing: dict, policy: EligibilityPolicy) -> list[str]:
    if not isinstance(facts, dict):
        return ["INVALID_CHECKLIST"]
    missing = REQUIRED - facts.keys()
    if missing:
        return ["MISSING_CHECKLIST:" + ",".join(sorted(missing))]
    if not snapshot.get("complete") or not isinstance(snapshot.get("text"), str) or not snapshot["text"].strip():
        return ["INCOMPLETE_POSTING"]
    if snapshot.get("url") and not _same_url(snapshot["url"], listing["canonical_url"]):
        return ["UNVERIFIED_POSTING_IDENTITY"]
    if not isinstance(facts["evidence"], dict):
        return ["INVALID_EVIDENCE"]
    if type(facts["active"]) is not bool or type(facts["fit"]) not in (int, float) or not 0 <= facts["fit"] <= 100:
        return ["INVALID_TYPED_VALUE"]
    text = snapshot["text"]
    meta = snapshot.get("metadata") or {}
    source = facts["evidence"]
    # Allow quotes from the complete posting or matching source metadata only.
    metadata_keys = {
        "posting_date": ("publication_date", "datePosted", "first_published", "publishedAt"),
        "contract_type": ("employment_type", "employmentType", "categories.commitment"),
        "employer_global_employee_count": ("employer_global_employee_count",),
        "employer_employee_band": ("employer_employee_band",),
        "employer_headquarters_country": ("employer_headquarters_country",),
        "city": ("location_city", "jobLocation", "location.name", "address.addressLocality", "address.postalAddress.addressLocality", "categories.location", "location"),
        "region": ("location_region", "jobLocation", "location.name", "address.addressRegion", "address.postalAddress.addressRegion"),
        "market": ("location_country", "jobLocation", "location.name", "address.addressCountry", "address.postalAddress.addressCountry"),
        "work_country": ("work_country", "jobLocation"),
        "work_arrangement": ("work_arrangement", "jobLocationType", "workplaceType"),
        "salary_base_annual_max": ("baseSalary",),
        "salary_currency": ("baseSalary",),
        "active": ("active",),
        "posting_language": ("language", "inLanguage", "posting_language"),
    }

    # Postal address is the actual place of work only for non-remote roles.
    # Never infer a remote work authorization country from the board location.
    if facts["work_arrangement"] in ("on_site", "hybrid"):
        metadata_keys["work_country"] += ("address.addressCountry", "address.postalAddress.addressCountry")
    if not _postal_location_consistent(meta, facts):
        return ["CONFLICTING_POSTING_LOCATION"]
    def quotes(field: str) -> tuple[str, ...]:
        value = source.get(field)
        evidence = [text]
        metadata = _metadata_source_values(meta, metadata_keys.get(field, ()))
        evidence.extend(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
                        for _, value in metadata)
        if field == "role_family":
            evidence.append(listing.get("title", ""))
        # Distinct qualifications often occur in separate bullets. Validate each
        # excerpt against the source before looking for a skill in any excerpt.
        list_fields = {"required_skills", "language_requirements", "indispensable_requirements"}
        excerpts = value if field in list_fields and isinstance(value, list) else [value]
        if excerpts and all(any(_quote_matches(excerpt, item) for item in evidence)
                            or any(_metadata_citation_matches(excerpt, path, value) for path, value in metadata)
                            for excerpt in excerpts):
            return tuple(excerpts)
        return ()

    def quote(field: str) -> str:
        excerpts = quotes(field)
        return excerpts[0] if excerpts else ""

    def fail(field: str) -> list[str]:
        return ["MISSING_OR_UNSUPPORTED_EVIDENCE:" + field]

    for field in sorted(REQUIRED_EVIDENCE):
        if not quotes(field):
            return fail(field)
    for field in ("city", "legal_entity", "role_family"):
        if not isinstance(facts[field], str) or not _words(quote(field), facts[field]):
            return fail(field)
    if facts["region"] and (not isinstance(facts["region"], str)
                            or not (_words(text, facts["region"]) or _words(quote("region"), facts["region"]))):
        return fail("region")
    for field in ("market", "work_country", "employer_headquarters_country"):
        code = _country(facts[field]) if isinstance(facts[field], str) else ""
        if code not in COUNTRIES or not any(_words(quote(field), alias) for alias in COUNTRIES[code]):
            return fail(field)
    if _country(facts["market"]) != facts["market"]:
        return ["INVALID_MARKET_CODE"]
    hq = meta.get("employer_headquarters_country")
    if hq is not None:
        if (not isinstance(hq, str) or _country(hq) != _country(facts["employer_headquarters_country"])
                or not (_metadata_citation_matches(quote("employer_headquarters_country"), "employer_headquarters_country", hq)
                        or re.search(r"\b(?:hq|headquarters|headquartered|siège)\b", quote("employer_headquarters_country"), re.I))):
            return fail("employer_headquarters_country")
    elif not re.search(r"\b(?:hq|headquarters|headquartered|siège)\b", quote("employer_headquarters_country"), re.I):
        # An office location or bare “based in” does not establish headquarters.
        return fail("employer_headquarters_country")
    if meta.get("active") is not None:
        # Only a verified provider boolean can establish metadata active status.
        if (type(meta["active"]) is not bool or facts["active"] != meta["active"]
                or not (_metadata_citation_matches(quote("active"), "active", meta["active"])
                        or re.search(r"\b(?:apply|applications?|postuler|candidature|closed|inactive)\b",
                                     quote("active"), re.I))):
            return fail("active")
    if not re.search(r"\b(?:apply|applications?|postuler|candidature|closed|inactive)\b", quote("active"), re.I) and type(meta.get("active")) is not bool:
        return fail("active")
    if facts["active"] and re.search(r"\b(?:no longer accepting|applications closed|position closed|not accepting applications|poste pourvu)\b", text, re.I):
        return fail("active")
    if not facts["active"] and not re.search(r"closed|inactive|not accepting|no longer|pourvu", quote("active"), re.I) and meta.get("active") is not False:
        return fail("active")
    if not isinstance(facts["posting_date"], str) or facts["posting_date"] not in quote("posting_date"):
        return fail("posting_date")
    metadata_dates = _metadata_source_values(meta, metadata_keys["posting_date"])
    if metadata_dates and any(_publication_date(value) != facts["posting_date"] for _, value in metadata_dates):
        return fail("posting_date")
    contracts = _metadata_source_values(meta, metadata_keys["contract_type"])
    if contracts:
        if (any(_contract_code(value) != facts["contract_type"] for _, value in contracts)
                or not any(_metadata_citation_matches(quote("contract_type"), path, value)
                           for path, value in contracts)):
            return fail("contract_type")
    elif not _words(quote("contract_type"), facts["contract_type"]):
        return fail("contract_type")
    arrangements = _metadata_source_values(meta, metadata_keys["work_arrangement"])
    if arrangements:
        wanted = normalized(facts["work_arrangement"]).replace("-", "")
        if (any(not isinstance(value, str) or normalized(value).replace("-", "") != wanted
                for _, value in arrangements)
                or not any(_metadata_citation_matches(quote("work_arrangement"), path, value)
                           for path, value in arrangements)):
            return fail("work_arrangement")
    elif not _words(quote("work_arrangement"), facts["work_arrangement"]):
        return fail("work_arrangement")
    language = {"en": ("English", "anglais"), "fr": ("French", "français")}.get(facts["posting_language"], ())
    declared = [meta[key] for key in metadata_keys["posting_language"] if meta.get(key) is not None]
    if declared:
        # A provider language code is valid evidence only if the cited value is
        # exactly the declared metadata and all language declarations agree.
        if (not language or any(_language_code(value) != facts["posting_language"] for value in declared)
                or not any(_metadata_citation_matches(quote("posting_language"), path, value)
                           for path, value in _metadata_source_values(meta, metadata_keys["posting_language"]))):
            return fail("posting_language")
    elif not any(_words(quote("posting_language"), name) for name in language):
        return fail("posting_language")
    count = facts["employer_global_employee_count"]
    if count is not None:
        evidence = quote("employer_global_employee_count")
        if type(count) is not int or count < 0 or count not in _amounts(evidence):
            return fail("employer_global_employee_count")
        if meta.get("employer_global_employee_count") is not None and count != meta["employer_global_employee_count"]:
            return fail("employer_global_employee_count")
        if not meta.get("employer_global_employee_count") and not re.search(r"employee|headcount|salarié|workforce", evidence, re.I):
            return fail("employer_global_employee_count")
    band = facts["employer_employee_band"]
    if band and band != "unknown":
        if not quote("employer_employee_band") or normalized(band) not in normalized(quote("employer_employee_band")):
            return fail("employer_employee_band")
    for field in ("required_skills", "language_requirements", "indispensable_requirements"):
        if not isinstance(facts[field], list):
            return ["INVALID_TYPED_VALUE:" + field]
    skill_aliases = {normalized(name): (name, *aliases)
                     for name, aliases in policy.verified_skills.items()}
    for skill in facts["required_skills"]:
        if not isinstance(skill, str) or not skill.strip():
            return ["INVALID_SKILL"]
        candidates = [skill]
        for aliases in skill_aliases.values():
            if normalized(skill) in {normalized(alias) for alias in aliases}:
                candidates.extend(aliases)
        if not any(_words(excerpt, candidate) for excerpt in quotes("required_skills")
                   for candidate in candidates):
            return fail("required_skills:" + skill)
    for field in ("language_requirements", "indispensable_requirements"):
        for item in facts[field]:
            if not isinstance(item, dict) or type(item.get("mandatory")) is not bool:
                return ["INVALID_REQUIREMENT:" + field]
            label = item.get("language" if field == "language_requirements" else "name")
            if not isinstance(label, str) or not any(_words(excerpt, label) for excerpt in quotes(field)):
                return fail(field)
            if field == "indispensable_requirements":
                if item.get("candidate_meets") is not None and type(item.get("candidate_meets")) is not bool:
                    return ["INVALID_REQUIREMENT:" + field]
                # No generic model assertion establishes candidate experience or met requirements.
                if item.get("mandatory") and item.get("candidate_meets") is True:
                    if not any(normalized(label) in {normalized(alias) for alias in (name,*aliases)}
                               for name, aliases in policy.verified_skills.items()):
                        return fail("indispensable_requirements_candidate:" + label)
    for field in ("mandatory_experience_years", "verified_relevant_experience_years", "salary_base_annual_max"):
        if facts[field] is not None and (type(facts[field]) not in (int, float)
                                       or not math.isfinite(facts[field]) or facts[field] < 0):
            return ["INVALID_TYPED_VALUE:" + field]
    minimum = facts["mandatory_experience_years"]
    if minimum is None:
        for sentence in re.split(r"[.\n;]", text):
            if _EXP.search(sentence) and not re.search(r"\b(?:preferred|desirable|nice to have|souhaité|apprécié|atout)\b", sentence, re.I):
                return fail("mandatory_experience_years")
    if minimum is not None:
        match = _EXP.search(quote("mandatory_experience_years"))
        if (match is None or float(match["lower"]) != minimum
                or re.search(r"\b(?:preferred|desirable|nice to have|souhaité|apprécié)\b", quote("mandatory_experience_years"), re.I)):
            return fail("mandatory_experience_years")
        # Do not let a single preferred or zero-year clause hide another
        # independently mandatory experience requirement in the posting.
        for sentence in re.split(r"[.\n;]", text):
            durations = list(_EXP.finditer(sentence))
            if any(float(item["lower"]) > minimum for item in durations) and not re.search(
                    r"\b(?:preferred|desirable|nice to have|souhaité|apprécié|atout)\b", sentence, re.I):
                return fail("mandatory_experience_years")
        if minimum > 0 and minimum <= (policy.maximum_required_experience_years or 0):
            if not _verified_experience(root, facts):
                return fail("verified_relevant_experience_years")
    disclosure = facts["salary_disclosure"]
    if disclosure not in {"disclosed", "not_disclosed", "unknown"}:
        return ["INVALID_SALARY_DISCLOSURE"]
    if disclosure == "not_disclosed":
        # A qualitative statement ("competitive salary") discloses no amount.
        amount_disclosed = any(_SALARY.search(sentence) and _amounts(sentence)
                               for sentence in re.split(r"[.\n;]", text))
        if amount_disclosed or meta.get("baseSalary"):
            return fail("salary_disclosure")
    if disclosure == "disclosed":
        evidence = quote("salary_base_annual_max")
        currency = facts["salary_currency"]
        currencies = {"USD": ("USD", "$"), "GBP": ("GBP", "£"), "EUR": ("EUR", "€")}
        if currency not in currencies or not any(symbol in evidence for symbol in currencies[currency]):
            return fail("salary_currency")
        amounts = _amounts(evidence)
        if re.search(r"\b(?:bonus|equity|stock|ote|total compensation|commission|hourly|per hour)\b", evidence, re.I):
            return fail("salary_base_annual_max")
        if (not re.search(r"\b(?:base|annuel|annual|per year|par an)\b", evidence, re.I)
                and not meta.get("baseSalary")) or not amounts or max(amounts) != facts["salary_base_annual_max"]:
            return fail("salary_base_annual_max")
        # No model-generated FX estimate is an independently verified conversion.
        if currency != policy.minimum_annual_base_salary_by_market.get(facts["market"], {}).get("currency"):
            return fail("salary_conversion_evidence")
    sponsorship = facts["sponsorship_available"]
    if sponsorship not in {"available", "not_available", "not_stated", "unknown"}:
        return ["INVALID_SPONSORSHIP"]
    explicit_negative = _NEGATIVE_SPONSOR.search(text)
    if sponsorship == "not_stated" and _SPONSOR.search(text):
        return fail("sponsorship_available")
    if sponsorship == "available":
        evidence = quote("sponsorship_available")
        if explicit_negative or not _SPONSOR.search(evidence) or not re.search(r"available|provide|offer|support|eligible|provided", evidence, re.I):
            return fail("sponsorship_available")
    if sponsorship == "not_available":
        evidence = quote("sponsorship_available")
        if (not _NEGATIVE_SPONSOR.search(evidence) or re.search(
                r"sponsor(?:ship|ing)?\s+(?:is\s+)?(?:not required|not needed|unnecessary)", evidence, re.I)):
            return fail("sponsorship_available")
    # Missing mandatory language/qualification evidence cannot be assumed absent.
    required_languages = re.findall(
        r"\b(English|French|German|Spanish|Mandarin|Japanese|anglais|français|allemand|espagnol)[^.\n]{0,30}\b(?:required|mandatory|obligatoire|requis)", text, re.I)
    declared_languages = {normalized(item["language"]) for item in facts["language_requirements"] if item.get("mandatory")}
    aliases = {"anglais":"english","francais":"french","allemand":"german","espagnol":"spanish"}
    if any(aliases.get(normalized(language), normalized(language)) not in
           {aliases.get(language, language) for language in declared_languages} for language in required_languages):
        return fail("language_requirements")
    if not facts["indispensable_requirements"] and re.search(r"\b(?:degree required|security clearance|must hold|must have a degree|citizenship required)\b", text, re.I):
        return fail("indispensable_requirements")
    return []


def qualify(root: Path, listing: dict, snapshot: dict, facts: dict, *,
            evaluated_on: date | None = None, history=None, policy: EligibilityPolicy | None = None) -> dict:
    """The only promotion path; validate completeness before shared business rules."""
    try:
        effective = policy or EligibilityPolicy.from_file(root / "config/eligibility_policy.json")
        inventory_path = root / "runtime/private/search/candidate_skills.json"
        if inventory_path.is_file():
            effective = with_inventory(effective, load_inventory(inventory_path))
        errors = _validate(root, facts, snapshot, listing, effective)
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as exc:
        return result("NEEDS_REVIEW", ["INVALID_CHECKLIST:" + type(exc).__name__])
    if errors:
        return result("NEEDS_REVIEW", errors, analyst_validation=_validation_audit(facts))
    if not facts["active"]:
        return result("REFUSED", ["INACTIVE_JOB"])
    if listing.get("linkedin_fit", "").casefold() in {"low", "faible"}:
        return result("REFUSED", ["LOW_LINKEDIN_FIT"])
    if facts["market"] not in ("US", "FR", "GB"):
        return result("REFUSED", ["OUTSIDE_TARGET_MARKET"])
    keywords = json.loads((root / "recherche_emploi/config/job_search_keywords.json").read_text(encoding="utf-8"))
    roles = [role for key in ROLE_KEYS for role in keywords.get(key, [])]
    role_index = {normalized(role): index for index, role in enumerate(roles)}
    role = normalized(str(facts["role_family"]))
    if role not in role_index:
        return result("REFUSED" if role and role != "unknown" else "NEEDS_REVIEW",
                      ["ROLE_NOT_APPROVED"])
    if not facts["legal_entity"] or not facts["city"]:
        return result("NEEDS_REVIEW", ["UNRESOLVED_ENTITY_CITY"])
    try:
        # External snapshots cannot override the actual canonical identity.
        posting = JobPosting.from_mapping({
            **facts, "source": listing["source"], "source_url": listing["canonical_url"],
            "source_job_id": listing.get("source_job_id", ""), "employer": listing["company"],
            "title": listing["title"], "country": facts["market"],
            "description": snapshot["text"],
            "employer_evidence": [facts["evidence"]["employer_headquarters_country"]],
            "work_location_evidence": [facts["evidence"]["work_country"]],
        })
        decision = EligibilityEngine(effective).evaluate(posting, evaluated_on=evaluated_on)
        count, duplicate, ambiguous = (history or _confirmed_history)(root, listing, facts)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        return result("NEEDS_REVIEW", ["INVALID_CHECKLIST:" + type(exc).__name__])
    failed = [gate.gate + ":" + gate.reason for gate in decision.gates if gate.status.value == "fail"]
    review = [gate.gate + ":" + gate.reason for gate in decision.gates if gate.status.value == "review"]
    if duplicate:
        failed.append("ALREADY_APPLIED_OR_AMBIGUOUS_SUBMISSION")
    if count >= effective.max_confirmed_applications_per_legal_entity_city:
        failed.append("ENTITY_CITY_QUOTA")
    if ambiguous:
        review.append("APPLICATION_HISTORY_UNRESOLVED")
    outcome = "REFUSED" if failed else "NEEDS_REVIEW" if review else "ELIGIBLE_QUEUED"
    return result(outcome, failed + review, market=facts["market"], role_priority=role_index[role],
                  fit=facts["fit"], facts=facts, gates=[gate.as_dict() for gate in decision.gates])
