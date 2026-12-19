from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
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
        searchable_text = f"{posting.offer.title}\n{posting.description}"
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
                    "internship terminology appears in the title or description",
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
        elif posting.verified_relevant_experience_years is None:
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
            authorization = self.policy.work_authorization[country_code]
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
                else:
                    gates.append(
                        GateResult(
                            "work_authorization",
                            GateStatus.PASS,
                            "sponsorship is required and the employer has not ruled it out",
                        )
                    )
                    if posting.sponsorship_available is SponsorshipAvailability.UNKNOWN:
                        warnings.append("employer sponsorship availability is not confirmed")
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
