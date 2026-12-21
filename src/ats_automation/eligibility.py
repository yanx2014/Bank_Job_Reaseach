from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from decimal import Decimal, DecimalException, InvalidOperation
from enum import StrEnum
from pathlib import Path
from typing import Any

from .models import JobOffer


class EligibilityError(ValueError):
    pass


class GateStatus(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    REVIEW = "review"


class EligibilityStatus(StrEnum):
    ELIGIBLE = "eligible"
    INELIGIBLE = "ineligible"
    NEEDS_REVIEW = "needs_review"


class SponsorshipAvailability(StrEnum):
    AVAILABLE = "available"
    NOT_AVAILABLE = "not_available"
    UNKNOWN = "unknown"
    NOT_STATED = "not_stated"


@dataclass(frozen=True, slots=True)
class LanguageRequirement:
    language: str
    mandatory: bool = True
    minimum_level: str = ""


@dataclass(frozen=True, slots=True)
class IndispensableRequirement:
    name: str
    candidate_meets: bool | None
    mandatory: bool = True


@dataclass(frozen=True, slots=True)
class JobPosting:
    offer: JobOffer
    posting_date: date
    contract_type: str
    description: str
    required_skills: tuple[str, ...]
    posting_language: str
    mandatory_experience_years: float | None = None
    verified_relevant_experience_years: float | None = None
    language_requirements: tuple[LanguageRequirement, ...] = ()
    indispensable_requirements: tuple[IndispensableRequirement, ...] = ()
    sponsorship_available: SponsorshipAvailability = SponsorshipAvailability.UNKNOWN
    employer_headquarters_country: str = ""
    employer_global_employee_count: int | None = None
    employer_employee_band: str = ""
    employer_evidence: tuple[str, ...] = ()
    work_arrangement: str = ""
    work_country: str = ""
    work_location_evidence: tuple[str, ...] = ()
    salary_disclosure: str = "not_disclosed"
    salary_base_annual_max: float | None = None
    salary_currency: str = ""
    salary_conversion_rate: float | None = None
    salary_conversion_evidence: tuple[str, ...] = ()

    @classmethod
    def from_mapping(cls, raw: dict[str, Any]) -> JobPosting:
        try:
            offer = JobOffer(
                source=str(raw["source"]),
                source_job_id=str(raw.get("source_job_id", "")),
                source_url=str(raw.get("source_url", "")),
                employer=str(raw["employer"]),
                title=str(raw["title"]),
                country=str(raw["country"]),
                application_url=str(raw.get("application_url", "")),
                ats_platform=str(raw.get("ats_platform", "unknown")),
                language=str(raw.get("posting_language", "unknown")),
            )
            posting_date = date.fromisoformat(str(raw["posting_date"]))
            required_skills = tuple(str(item) for item in raw.get("required_skills", []))
            languages = tuple(
                LanguageRequirement(
                    language=str(item["language"]),
                    mandatory=bool(item.get("mandatory", True)),
                    minimum_level=str(item.get("minimum_level", "")),
                )
                for item in raw.get("language_requirements", [])
            )
            requirements = tuple(
                IndispensableRequirement(
                    name=str(item["name"]),
                    candidate_meets=item.get("candidate_meets"),
                    mandatory=bool(item.get("mandatory", True)),
                )
                for item in raw.get("indispensable_requirements", [])
            )
            mandatory_years = raw.get("mandatory_experience_years")
            relevant_years = raw.get("verified_relevant_experience_years")
            for evidence_key in ("employer_evidence", "work_location_evidence", "salary_conversion_evidence"):
                evidence = raw.get(evidence_key, [])
                if not isinstance(evidence, (list, tuple)) or any(
                    not isinstance(item, str) or not item.strip() for item in evidence
                ):
                    raise ValueError(f"{evidence_key} must contain nonempty text evidence")
            count = raw.get("employer_global_employee_count")
            if count is not None and (type(count) is not int or count < 0):
                raise ValueError("employer_global_employee_count must be a nonnegative integer")
            return cls(
                offer=offer,
                posting_date=posting_date,
                contract_type=str(raw["contract_type"]),
                description=str(raw.get("description", "")),
                required_skills=required_skills,
                posting_language=str(raw["posting_language"]),
                mandatory_experience_years=(
                    float(mandatory_years) if mandatory_years is not None else None
                ),
                verified_relevant_experience_years=(
                    float(relevant_years) if relevant_years is not None else None
                ),
                language_requirements=languages,
                indispensable_requirements=requirements,
                employer_headquarters_country=str(raw.get("employer_headquarters_country") or ""),
                employer_global_employee_count=count,
                employer_employee_band=str(raw.get("employer_employee_band") or ""),
                employer_evidence=tuple(str(item) for item in raw.get("employer_evidence", [])),
                work_arrangement=str(raw.get("work_arrangement") or ""),
                work_country=str(raw.get("work_country") or ""),
                work_location_evidence=tuple(str(item) for item in raw.get("work_location_evidence", [])),
                salary_disclosure=str(raw.get("salary_disclosure", "not_disclosed")),
                salary_base_annual_max=raw.get("salary_base_annual_max"),
                salary_currency=str(raw.get("salary_currency", "")),
                salary_conversion_rate=raw.get("salary_conversion_rate"),
                salary_conversion_evidence=tuple(raw.get("salary_conversion_evidence", [])),
                sponsorship_available=SponsorshipAvailability(
                    raw.get("sponsorship_available", "unknown")
                ),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise EligibilityError(f"invalid job posting payload: {exc}") from exc


@dataclass(frozen=True, slots=True)
class GateResult:
    gate: str
    status: GateStatus
    reason: str
    evidence: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, Any]:
        return {
            "gate": self.gate,
            "status": self.status.value,
            "reason": self.reason,
            "evidence": list(self.evidence),
        }


@dataclass(frozen=True, slots=True)
class EligibilityDecision:
    status: EligibilityStatus
    gates: tuple[GateResult, ...]
    matched_skills: tuple[str, ...]
    application_language: str
    cv_path: str
    work_authorization: str
    sponsorship_required: str
    warnings: tuple[str, ...] = ()

    @property
    def eligible(self) -> bool:
        return self.status is EligibilityStatus.ELIGIBLE

    def as_dict(self) -> dict[str, Any]:
        return {
            "status": self.status.value,
            "gates": [gate.as_dict() for gate in self.gates],
            "matched_skills": list(self.matched_skills),
            "application_language": self.application_language,
            "cv_path": self.cv_path,
            "work_authorization": self.work_authorization,
            "sponsorship_required": self.sponsorship_required,
            "warnings": list(self.warnings),
        }


@dataclass(frozen=True, slots=True)
class EligibilityPolicy:
    target_countries: dict[str, tuple[str, ...]]
    maximum_posting_age_days: int
    allowed_contract_types: frozenset[str]
    internship_terms: tuple[str, ...]
    minimum_skill_matches: int
    verified_skills: dict[str, tuple[str, ...]]
    verified_languages: dict[str, str]
    work_authorization: dict[str, dict[str, Any]]
    cv_by_language: dict[str, str]
    language_aliases: dict[str, tuple[str, ...]] = field(default_factory=dict)
    employer_headquarters_country: str = ""
    minimum_global_employees_by_market: dict[str, int] = field(default_factory=dict)
    remote_us_employer_work_locations: tuple[str, ...] = ()
    maximum_required_experience_years: float | None = None
    minimum_annual_base_salary_by_market: dict[str, dict[str, Any]] = field(default_factory=dict)
    max_confirmed_applications_per_legal_entity_city: int = 2

    @classmethod
    def from_file(cls, path: str | Path) -> EligibilityPolicy:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(
            target_countries={
                code: tuple(aliases) for code, aliases in payload["target_countries"].items()
            },
            maximum_posting_age_days=int(payload["maximum_posting_age_days"]),
            allowed_contract_types=frozenset(
                _normalize_token(item) for item in payload["allowed_contract_types"]
            ),
            internship_terms=tuple(payload["internship_terms"]),
            minimum_skill_matches=int(payload["minimum_skill_matches"]),
            verified_skills={
                skill: tuple(aliases) for skill, aliases in payload["verified_skills"].items()
            },
            verified_languages=dict(payload["verified_languages"]),
            work_authorization=dict(payload["work_authorization"]),
            cv_by_language=dict(payload["cv_by_language"]),
            employer_headquarters_country=payload.get("search_preferences", {}).get("employer_headquarters_country", ""),
            minimum_global_employees_by_market=dict(
                payload.get("search_preferences", {}).get("minimum_global_employees_by_market", {})
            ),
            remote_us_employer_work_locations=tuple(
                payload.get("search_preferences", {}).get("remote_us_employer_work_locations", [])
            ),
            maximum_required_experience_years=payload.get("search_preferences", {}).get("experience_years", {}).get("maximum"),
            minimum_annual_base_salary_by_market=dict(payload.get("search_preferences", {}).get("minimum_annual_base_salary_by_market", {})),
            max_confirmed_applications_per_legal_entity_city=payload.get("search_preferences", {}).get("max_confirmed_applications_per_legal_entity_city", 2),
            language_aliases={
                language: tuple(aliases)
                for language, aliases in payload.get("language_aliases", {}).items()
            },
        )


_LEVELS = {
    "": 0,
    "a1": 1,
    "a2": 2,
    "b1": 3,
    "b2": 4,
    "c1": 5,
    "c2": 6,
    "native": 7,
}


def _normalize_token(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.casefold()).strip("_")


def _term_pattern(term: str) -> re.Pattern[str]:
    escaped = re.escape(term.casefold()).replace(r"\ ", r"\s+")
    return re.compile(rf"(?<![a-z]){escaped}(?![a-z])", re.IGNORECASE)


class EligibilityEngine:
    def __init__(self, policy: EligibilityPolicy) -> None:
        self.policy = policy
        self._country_index = {
            _normalize_token(alias): code
            for code, aliases in policy.target_countries.items()
            for alias in (code, *aliases)
        }
        self._skill_index = {
            _normalize_token(alias): skill
            for skill, aliases in policy.verified_skills.items()
            for alias in (skill, *aliases)
        }
        self._language_index = {
            _normalize_token(alias): language
            for language, aliases in policy.language_aliases.items()
            for alias in (language, *aliases)
        }
        for language in policy.verified_languages:
            self._language_index.setdefault(_normalize_token(language), language)

    def salary_gate(self, posting: JobPosting, market: str) -> GateResult:
        threshold = self.policy.minimum_annual_base_salary_by_market[market]
        if posting.salary_disclosure == "not_disclosed":
            if (posting.salary_base_annual_max is None and not posting.salary_currency
                    and posting.salary_conversion_rate is None and not posting.salary_conversion_evidence):
                return GateResult("salary", GateStatus.PASS, "salary not disclosed")
            return GateResult("salary", GateStatus.REVIEW, "salary disclosure conflicts with supplied values")
        if posting.salary_disclosure != "disclosed" or not re.fullmatch(r"[A-Z]{3}", posting.salary_currency):
            return GateResult("salary", GateStatus.REVIEW, "salary basis or currency needs verification")
        try:
            if isinstance(posting.salary_base_annual_max, bool):
                raise InvalidOperation
            amount = Decimal(str(posting.salary_base_annual_max))
            if not amount.is_finite() or amount < 0:
                raise InvalidOperation
            if posting.salary_currency != threshold["currency"]:
                if isinstance(posting.salary_conversion_rate, bool):
                    raise InvalidOperation
                rate = Decimal(str(posting.salary_conversion_rate))
                if not rate.is_finite() or rate <= 0 or not any(isinstance(item, str) and item.strip() for item in posting.salary_conversion_evidence):
                    raise InvalidOperation
                amount *= rate
        except (DecimalException, TypeError, ValueError):
            return GateResult("salary", GateStatus.REVIEW, "annual base maximum or conversion evidence is missing or invalid")
        minimum = Decimal(str(threshold["amount"]))
        status = GateStatus.PASS if amount >= minimum else GateStatus.FAIL
        return GateResult("salary", status,
                          f"annual base maximum {amount} {threshold['currency']}; minimum {minimum}",
                          posting.salary_conversion_evidence)

    def evaluate(
        self, posting: JobPosting, *, evaluated_on: date | None = None
    ) -> EligibilityDecision:
        evaluation_date = evaluated_on or datetime.now(UTC).date()
        gates: list[GateResult] = []
        warnings: list[str] = []

        country_code = self._country_index.get(_normalize_token(posting.offer.country))
        if country_code is None:
            gates.append(
                GateResult("country", GateStatus.FAIL, "country is outside the target-country scope")
            )
        else:
            gates.append(
                GateResult("country", GateStatus.PASS, f"country normalized to {country_code}")
            )

        if country_code is not None and self.policy.employer_headquarters_country:
            headquarters = self._country_index.get(_normalize_token(posting.employer_headquarters_country))
            if _normalize_token(posting.employer_headquarters_country) in {"", "unknown", "unverified"} or not any(item.strip() for item in posting.employer_evidence):
                gates.append(GateResult("american_employer", GateStatus.REVIEW,
                                        "verified parent headquarters evidence is required"))
            elif headquarters != self.policy.employer_headquarters_country:
                gates.append(GateResult("american_employer", GateStatus.FAIL,
                                        "parent company headquarters must be in the US", posting.employer_evidence))
            else:
                gates.append(GateResult("american_employer", GateStatus.PASS,
                                        "US parent headquarters verified", posting.employer_evidence))

            minimum = self.policy.minimum_global_employees_by_market.get(country_code, 0)
            if minimum:
                count = posting.employer_global_employee_count
                bands = {"below_501": (0, 500), "501_1000": (501, 1000),
                         "1001_5000": (1001, 5000), "5001_10000": (5001, 10000),
                         "10001_plus": (10001, float("inf"))}
                bounds = bands.get(posting.employer_employee_band)
                if not any(item.strip() for item in posting.employer_evidence) or (count is None and bounds is None):
                    size_status = GateStatus.REVIEW
                elif count is not None:
                    if type(count) is not int or count < 0 or (bounds and not bounds[0] <= count <= bounds[1]):
                        size_status = GateStatus.REVIEW
                    else:
                        size_status = GateStatus.PASS if count >= minimum else GateStatus.FAIL
                elif bounds[0] >= minimum:
                    size_status = GateStatus.PASS
                elif bounds[1] < minimum:
                    size_status = GateStatus.FAIL
                else:
                    size_status = GateStatus.REVIEW
                gates.append(GateResult("company_size", size_status,
                                        f"verified global workforce must be at least {minimum}",
                                        posting.employer_evidence))

        authorization_country = country_code
        if country_code and self.policy.remote_us_employer_work_locations:
            arrangement = _normalize_token(posting.work_arrangement)
            actual_country = self._country_index.get(_normalize_token(posting.work_country))
            if not arrangement or not posting.work_country or not any(item.strip() for item in posting.work_location_evidence) or arrangement == "unknown" or _normalize_token(posting.work_country) == "unknown":
                gates.append(GateResult("work_location", GateStatus.REVIEW,
                                        "verified work arrangement and actual work country required"))
            elif arrangement not in {"remote", "hybrid", "on_site"}:
                gates.append(GateResult("work_location", GateStatus.FAIL, "unsupported work arrangement"))
            else:
                allowed_locations = (
                    self.policy.remote_us_employer_work_locations
                    if country_code == "US" and arrangement == "remote" else (country_code,)
                )
                if actual_country not in allowed_locations:
                    gates.append(GateResult("work_location", GateStatus.FAIL, "actual work country outside allowed market"))
                else:
                    authorization_country = actual_country
                    gates.append(GateResult("work_location", GateStatus.PASS,
                                            f"verified {arrangement} work from {actual_country}",
                                            posting.work_location_evidence))

        age = (evaluation_date - posting.posting_date).days
        if age < 0:
            gates.append(
                GateResult("recency", GateStatus.REVIEW, "posting date is in the future")
            )
        elif age > self.policy.maximum_posting_age_days:
            gates.append(
                GateResult(
                    "recency",
                    GateStatus.FAIL,
                    f"posting is {age} days old; maximum is {self.policy.maximum_posting_age_days}",
                )
            )
        else:
            gates.append(GateResult("recency", GateStatus.PASS, f"posting is {age} days old"))

        contract = _normalize_token(posting.contract_type)
        searchable_text = posting.offer.title
        internship_hits = tuple(
            term
            for term in self.policy.internship_terms
            if _term_pattern(term).search(searchable_text)
        )
        if internship_hits:
            gates.append(
                GateResult(
                    "contract",
                    GateStatus.FAIL,
                    "internship terminology appears in the job title",
                    internship_hits,
                )
            )
        elif contract not in self.policy.allowed_contract_types:
            gates.append(
                GateResult(
                    "contract",
                    GateStatus.FAIL,
                    f"unsupported contract type: {posting.contract_type}",
                )
            )
        else:
            gates.append(GateResult("contract", GateStatus.PASS, f"allowed contract: {contract}"))

        if country_code in self.policy.minimum_annual_base_salary_by_market:
            gates.append(self.salary_gate(posting, country_code))

        matched_skills = tuple(
            dict.fromkeys(
                self._skill_index[normalized]
                for skill in posting.required_skills
                if (normalized := _normalize_token(skill)) in self._skill_index
            )
        )
        if len(matched_skills) < self.policy.minimum_skill_matches:
            gates.append(
                GateResult(
                    "skills_overlap",
                    GateStatus.FAIL,
                    f"{len(matched_skills)} verified matches; "
                    f"minimum is {self.policy.minimum_skill_matches}",
                    matched_skills,
                )
            )
        else:
            gates.append(
                GateResult(
                    "skills_overlap",
                    GateStatus.PASS,
                    f"{len(matched_skills)} verified skill matches",
                    matched_skills,
                )
            )

        if posting.mandatory_experience_years is None:
            gates.append(
                GateResult("experience", GateStatus.PASS, "no mandatory duration was stated")
            )
        elif (not math.isfinite(posting.mandatory_experience_years)
              or posting.mandatory_experience_years < 0):
            gates.append(GateResult("experience", GateStatus.REVIEW,
                                    "mandatory duration must be finite and nonnegative"))
        elif (self.policy.maximum_required_experience_years is not None
              and posting.mandatory_experience_years > self.policy.maximum_required_experience_years):
            gates.append(GateResult("experience", GateStatus.FAIL,
                                    f"mandatory minimum exceeds {self.policy.maximum_required_experience_years:g} year(s)"))
        elif posting.mandatory_experience_years == 0:
            gates.append(GateResult("experience", GateStatus.PASS, "no minimum experience required"))
        elif (posting.verified_relevant_experience_years is None
              or not math.isfinite(posting.verified_relevant_experience_years)
              or posting.verified_relevant_experience_years < 0):
            gates.append(
                GateResult(
                    "experience",
                    GateStatus.REVIEW,
                    "mandatory duration exists but relevant experience has not been calculated",
                )
            )
        elif posting.verified_relevant_experience_years < posting.mandatory_experience_years:
            gates.append(
                GateResult(
                    "experience",
                    GateStatus.FAIL,
                    "verified relevant experience is "
                    f"{posting.verified_relevant_experience_years:g} "
                    f"years; {posting.mandatory_experience_years:g} required",
                )
            )
        else:
            gates.append(
                GateResult(
                    "experience",
                    GateStatus.PASS,
                    "verified relevant experience meets "
                    f"{posting.mandatory_experience_years:g} years",
                )
            )

        language_failures: list[str] = []
        language_reviews: list[str] = []
        for requirement in posting.language_requirements:
            language = self._language_index.get(_normalize_token(requirement.language))
            verified_level = self.policy.verified_languages.get(language or "")
            if not requirement.mandatory:
                if verified_level is None:
                    warnings.append(f"preferred language not verified: {requirement.language}")
                continue
            if verified_level is None:
                language_failures.append(
                    f"{requirement.language} is mandatory and not verified"
                )
                continue
            minimum = _normalize_token(requirement.minimum_level)
            if minimum and minimum not in _LEVELS:
                language_reviews.append(
                    f"unrecognized required level {requirement.minimum_level} "
                    f"for {requirement.language}"
                )
            elif minimum and _LEVELS[_normalize_token(verified_level)] < _LEVELS[minimum]:
                language_failures.append(
                    f"{requirement.language} {requirement.minimum_level} required; "
                    f"verified level is {verified_level}"
                )
        if language_failures:
            gates.append(
                GateResult("mandatory_languages", GateStatus.FAIL, "; ".join(language_failures))
            )
        elif language_reviews:
            gates.append(
                GateResult("mandatory_languages", GateStatus.REVIEW, "; ".join(language_reviews))
            )
        else:
            gates.append(
                GateResult("mandatory_languages", GateStatus.PASS, "mandatory languages are met")
            )

        missing = tuple(
            requirement.name
            for requirement in posting.indispensable_requirements
            if requirement.mandatory and requirement.candidate_meets is False
        )
        unknown = tuple(
            requirement.name
            for requirement in posting.indispensable_requirements
            if requirement.mandatory and requirement.candidate_meets is None
        )
        if missing:
            gates.append(
                GateResult(
                    "indispensable_requirements",
                    GateStatus.FAIL,
                    "mandatory requirements are not met",
                    missing,
                )
            )
        elif unknown:
            gates.append(
                GateResult(
                    "indispensable_requirements",
                    GateStatus.REVIEW,
                    "mandatory requirements require verification",
                    unknown,
                )
            )
        else:
            gates.append(
                GateResult(
                    "indispensable_requirements",
                    GateStatus.PASS,
                    "all stated mandatory requirements are met",
                )
            )

        work_authorization = "unknown"
        sponsorship_required = "unknown"
        if country_code is None:
            gates.append(
                GateResult(
                    "work_authorization",
                    GateStatus.FAIL,
                    "work authorization cannot be resolved outside the target countries",
                )
            )
        else:
            authorization = self.policy.work_authorization[authorization_country]
            work_authorization = str(authorization["status"])
            sponsorship_required = str(authorization["sponsorship_required"])
            if work_authorization == "unknown":
                gates.append(
                    GateResult(
                        "work_authorization",
                        GateStatus.REVIEW,
                        str(authorization["reason"]),
                    )
                )
            elif sponsorship_required == "yes":
                if posting.sponsorship_available is SponsorshipAvailability.NOT_AVAILABLE:
                    gates.append(
                        GateResult(
                            "work_authorization",
                            GateStatus.FAIL,
                            "sponsorship is required and the employer rules it out",
                        )
                    )
                elif posting.sponsorship_available is SponsorshipAvailability.UNKNOWN:
                    gates.append(GateResult("work_authorization", GateStatus.REVIEW,
                                            "required employer sponsorship has not been confirmed"))
                elif posting.sponsorship_available is SponsorshipAvailability.NOT_STATED:
                    gates.append(GateResult("work_authorization", GateStatus.PASS,
                                            "employer sponsorship is not stated in the complete posting"))
                else:
                    gates.append(
                        GateResult(
                            "work_authorization",
                            GateStatus.PASS,
                            "required employer sponsorship is available",
                        )
                    )
            else:
                gates.append(
                    GateResult("work_authorization", GateStatus.PASS, str(authorization["reason"]))
                )

        posting_language = _normalize_token(posting.posting_language)
        language_code = {"english": "en", "french": "fr", "en": "en", "fr": "fr"}.get(
            posting_language
        )
        if language_code is None or language_code not in self.policy.cv_by_language:
            gates.append(
                GateResult(
                    "application_language",
                    GateStatus.REVIEW,
                    f"unsupported or ambiguous posting language: {posting.posting_language}",
                )
            )
            application_language = "unknown"
            cv_path = ""
        else:
            application_language = language_code
            cv_path = self.policy.cv_by_language[language_code]
            gates.append(
                GateResult(
                    "application_language",
                    GateStatus.PASS,
                    f"application locked to {language_code}",
                    (cv_path,),
                )
            )

        statuses = {gate.status for gate in gates}
        if GateStatus.FAIL in statuses:
            final_status = EligibilityStatus.INELIGIBLE
        elif GateStatus.REVIEW in statuses:
            final_status = EligibilityStatus.NEEDS_REVIEW
        else:
            final_status = EligibilityStatus.ELIGIBLE
        return EligibilityDecision(
            status=final_status,
            gates=tuple(gates),
            matched_skills=matched_skills,
            application_language=application_language,
            cv_path=cv_path,
            work_authorization=work_authorization,
            sponsorship_required=sponsorship_required,
            warnings=tuple(warnings),
        )
