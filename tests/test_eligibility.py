from __future__ import annotations

import unittest
from dataclasses import replace
from datetime import date
from pathlib import Path

from ats_automation.eligibility import (
    EligibilityEngine,
    EligibilityPolicy,
    EligibilityStatus,
    JobPosting,
    LanguageRequirement,
    SponsorshipAvailability,
)
from ats_automation.models import JobOffer


ROOT = Path(__file__).parents[1]


class EligibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = EligibilityEngine(
            EligibilityPolicy.from_file(ROOT / "config" / "eligibility_policy.json")
        )

    def posting(self, **changes) -> JobPosting:
        base = JobPosting(
            offer=JobOffer(
                source="LinkedIn",
                source_job_id="phase2-001",
                employer="Example Bank",
                title="Junior Data Analyst",
                country="France",
                ats_platform="Greenhouse",
            ),
            posting_date=date(2026, 9, 20),
            contract_type="full_time",
            description="Permanent role using Python, SQL and reporting.",
            required_skills=("Python", "SQL", "Reporting"),
            posting_language="English",
            employer_headquarters_country="US",
            employer_global_employee_count=1000,
            employer_evidence=("https://example.test/about",),
            work_arrangement="hybrid",
            work_country="FR",
            work_location_evidence=("https://example.test/job",),
            language_requirements=(LanguageRequirement("English", True, "B2"),),
        )
        return replace(base, **changes)

    def evaluate(self, posting: JobPosting):
        return self.engine.evaluate(posting, evaluated_on=date(2026, 9, 22))

    def test_eligible_offer_selects_english_cv(self) -> None:
        decision = self.evaluate(self.posting())
        self.assertEqual(decision.status, EligibilityStatus.ELIGIBLE)
        self.assertEqual(decision.application_language, "en")
        self.assertTrue(decision.cv_path.endswith("Resume_Yann-Emmanuel_BROU.pdf"))
        self.assertEqual(decision.matched_skills, ("Python", "SQL", "reporting"))

    def test_eligible_french_offer_selects_french_cv(self) -> None:
        decision = self.evaluate(
            self.posting(
                posting_language="French",
                language_requirements=(LanguageRequirement("French", True, "native"),),
            )
        )
        self.assertEqual(decision.status, EligibilityStatus.ELIGIBLE)
        self.assertEqual(decision.application_language, "fr")
        self.assertTrue(decision.cv_path.endswith("CV_Yann-Emmanuel_BROU.pdf"))

    def test_language_policy_contains_only_canonical_document_names(self) -> None:
        policy = (ROOT / "config" / "APPLICATION_LANGUAGE_POLICY.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("CV_Yann-Emmanuel_BROU.pdf", policy)
        self.assertIn("Resume_Yann-Emmanuel_BROU.pdf", policy)
        self.assertNotIn("CV_Yann-Emmanuel_BROU_EN.pdf", policy)

    def test_internship_job_type_or_title_is_rejected(self) -> None:
        title_offer = replace(self.posting().offer, title="Data Analyst Internship")
        self.assertEqual(
            self.evaluate(self.posting(offer=title_offer)).status,
            EligibilityStatus.INELIGIBLE,
        )
        self.assertEqual(
            self.evaluate(self.posting(contract_type="internship", description="This is a stage in data analytics.")).status,
            EligibilityStatus.INELIGIBLE,
        )

    def test_mentoring_interns_does_not_reject_full_time_offer(self):
        self.assertEqual(self.evaluate(self.posting(description="Mentor interns and junior engineers.")).status,
                         EligibilityStatus.ELIGIBLE)

    def test_market_salary(self):
        for country, currency, threshold in (("France", "EUR", 48000), ("United Kingdom", "GBP", 48000),
                                             ("United States", "USD", 120000)):
            base = self.posting(offer=replace(self.posting().offer, country=country), work_country=country,
                               sponsorship_available=SponsorshipAvailability.NOT_STATED)
            for amount, expected in ((threshold, EligibilityStatus.ELIGIBLE),
                                     (threshold - 1, EligibilityStatus.INELIGIBLE)):
                item = replace(base, salary_disclosure="disclosed", salary_currency=currency,
                               salary_base_annual_max=amount)
                self.assertEqual(self.evaluate(item).status, expected)
            self.assertEqual(self.evaluate(base).status, EligibilityStatus.ELIGIBLE)
            self.assertEqual(self.evaluate(replace(base, salary_disclosure="unknown")).status,
                             EligibilityStatus.NEEDS_REVIEW)
        base = self.posting(salary_disclosure="disclosed", salary_currency="USD",
                           salary_base_annual_max=60000, salary_conversion_rate=0.8)
        self.assertEqual(self.evaluate(base).status, EligibilityStatus.NEEDS_REVIEW)
        self.assertEqual(self.evaluate(replace(base, salary_conversion_evidence=("Verified FX source and date",))).status,
                         EligibilityStatus.ELIGIBLE)

    def test_internal_does_not_match_intern(self) -> None:
        decision = self.evaluate(self.posting(description="Work with internal reporting teams."))
        self.assertEqual(decision.status, EligibilityStatus.ELIGIBLE)

    def test_fewer_than_two_verified_skills_is_rejected(self) -> None:
        decision = self.evaluate(self.posting(required_skills=("Python", "Rust")))
        self.assertEqual(decision.status, EligibilityStatus.INELIGIBLE)

    def test_mandatory_unsupported_language_is_rejected(self) -> None:
        decision = self.evaluate(
            self.posting(language_requirements=(LanguageRequirement("German", True, "B2"),))
        )
        self.assertEqual(decision.status, EligibilityStatus.INELIGIBLE)

    def test_optional_unsupported_language_is_only_a_warning(self) -> None:
        decision = self.evaluate(
            self.posting(language_requirements=(LanguageRequirement("German", False, ""),))
        )
        self.assertEqual(decision.status, EligibilityStatus.ELIGIBLE)
        self.assertIn("preferred language not verified: German", decision.warnings)

    def test_experience_requirement_is_enforced(self) -> None:
        decision = self.evaluate(
            self.posting(
                mandatory_experience_years=4,
                verified_relevant_experience_years=2,
            )
        )
        self.assertEqual(decision.status, EligibilityStatus.INELIGIBLE)

    def test_one_year_required_experience_boundary(self):
        for years in (0, 0.5, 1):
            with self.subTest(years=years):
                self.assertEqual(self.evaluate(self.posting(mandatory_experience_years=years,
                    verified_relevant_experience_years=2)).status, EligibilityStatus.ELIGIBLE)
        for years in (1.01, 2, 3):
            with self.subTest(years=years):
                for actual in (3, None):
                    self.assertEqual(self.evaluate(self.posting(mandatory_experience_years=years,
                        verified_relevant_experience_years=actual)).status, EligibilityStatus.INELIGIBLE)
        self.assertEqual(self.evaluate(self.posting(mandatory_experience_years=0)).status,
                         EligibilityStatus.ELIGIBLE)
        self.assertEqual(self.evaluate(self.posting(mandatory_experience_years=1)).status,
                         EligibilityStatus.NEEDS_REVIEW)
        self.assertEqual(self.evaluate(self.posting(mandatory_experience_years=1,
                         verified_relevant_experience_years=0.5)).status, EligibilityStatus.INELIGIBLE)
        for invalid in (-1, float("nan"), float("inf")):
            self.assertEqual(self.evaluate(self.posting(mandatory_experience_years=invalid,
                             verified_relevant_experience_years=3)).status, EligibilityStatus.NEEDS_REVIEW)

    def test_posted_experience_ranges_use_lower_endpoint(self):
        import json
        raw = json.loads((ROOT / "examples/job_preflight.example.json").read_text(encoding="utf-8"))
        for lower, upper, status in (
            (0, 3, EligibilityStatus.ELIGIBLE),
            (0, 5, EligibilityStatus.ELIGIBLE),
            (1, 3, EligibilityStatus.ELIGIBLE),
            (1, 5, EligibilityStatus.ELIGIBLE),
            (2, 5, EligibilityStatus.INELIGIBLE),
        ):
            with self.subTest(lower=lower, upper=upper):
                posting = JobPosting.from_mapping({**raw, "description": f"Requires {lower}–{upper} years of experience.",
                    "mandatory_experience_years": lower, "verified_relevant_experience_years": 2})
                self.assertEqual(self.evaluate(posting).status, status)

    def test_unstated_experience_passes(self) -> None:
        self.assertEqual(self.evaluate(self.posting()).status, EligibilityStatus.ELIGIBLE)

    def test_old_posting_is_rejected(self) -> None:
        decision = self.evaluate(self.posting(posting_date=date(2026, 8, 22)))
        self.assertEqual(decision.status, EligibilityStatus.INELIGIBLE)

    def test_uk_offer_fails_when_sponsorship_is_ruled_out(self) -> None:
        offer = replace(self.posting().offer, country="United Kingdom")
        decision = self.evaluate(
            self.posting(
                offer=offer,
                work_country="GB",
                sponsorship_available=SponsorshipAvailability.NOT_AVAILABLE,
            )
        )
        self.assertEqual(decision.status, EligibilityStatus.INELIGIBLE)
        self.assertEqual(decision.sponsorship_required, "yes")

    def test_uk_offer_distinguishes_ambiguous_and_undisclosed_sponsorship(self) -> None:
        for country in ("United Kingdom", "GB", "UK", "Great Britain", "Royaume-Uni"):
            base = self.posting(offer=replace(self.posting().offer, country=country), work_country="GB")
            self.assertEqual(self.evaluate(base).status, EligibilityStatus.NEEDS_REVIEW)
            self.assertEqual(self.evaluate(replace(base, sponsorship_available=SponsorshipAvailability.NOT_STATED)).status, EligibilityStatus.ELIGIBLE)
            sponsored = replace(base, sponsorship_available=SponsorshipAvailability.AVAILABLE)
            self.assertEqual(self.evaluate(sponsored).status, EligibilityStatus.ELIGIBLE)

    def test_france_and_uk_employer_criteria(self) -> None:
        for country in ("France", "United Kingdom"):
            base = self.posting(offer=replace(self.posting().offer, country=country),
                                work_country=country, sponsorship_available=SponsorshipAvailability.AVAILABLE)
            for count, status in ((999, EligibilityStatus.INELIGIBLE),
                                  (1000, EligibilityStatus.ELIGIBLE),
                                  (None, EligibilityStatus.NEEDS_REVIEW)):
                self.assertEqual(self.evaluate(replace(base, employer_global_employee_count=count)).status, status)
            for band, status in (("501_1000", EligibilityStatus.NEEDS_REVIEW),
                                 ("1001_5000", EligibilityStatus.ELIGIBLE),
                                 ("below_501", EligibilityStatus.INELIGIBLE)):
                posting = replace(base, employer_global_employee_count=None, employer_employee_band=band)
                self.assertEqual(self.evaluate(posting).status, status)
            self.assertEqual(self.evaluate(replace(base, employer_headquarters_country="France")).status,
                             EligibilityStatus.INELIGIBLE)
            self.assertEqual(self.evaluate(replace(base, employer_evidence=())).status,
                             EligibilityStatus.NEEDS_REVIEW)

    def test_us_size_unrestricted_but_american_employer_required(self) -> None:
        base = self.posting(offer=replace(self.posting().offer, country="United States"),
                            work_country="US", employer_global_employee_count=10)
        gates = {gate.gate: gate.status.value for gate in self.evaluate(base).gates}
        self.assertEqual(gates["american_employer"], "pass")
        self.assertNotIn("company_size", gates)
        self.assertEqual(self.evaluate(replace(base, employer_headquarters_country="France")).status,
                         EligibilityStatus.INELIGIBLE)

    def test_invalid_employer_and_location_evidence_is_rejected(self):
        import json
        from ats_automation.eligibility import EligibilityError
        raw = json.loads((ROOT / "examples/job_preflight.example.json").read_text(encoding="utf-8"))
        for key in ("employer_evidence", "work_location_evidence"):
            for value in ("not a list", [""], [None]):
                with self.assertRaises(EligibilityError):
                    JobPosting.from_mapping({**raw, key: value})

    def test_us_remote_from_france_uses_french_authorization_and_no_size_limit(self):
        offer = replace(self.posting().offer, country="United States")
        base = self.posting(offer=offer, work_arrangement="remote", work_country="FR",
                            employer_global_employee_count=20)
        self.assertEqual(self.evaluate(base).status, EligibilityStatus.ELIGIBLE)
        self.assertEqual(self.evaluate(replace(base, work_country="CA")).status, EligibilityStatus.INELIGIBLE)
        self.assertEqual(self.evaluate(replace(base, work_arrangement="hybrid")).status, EligibilityStatus.INELIGIBLE)
        self.assertEqual(self.evaluate(replace(base, work_location_evidence=())).status, EligibilityStatus.NEEDS_REVIEW)

    def test_30_day_full_time_scope(self) -> None:
        self.assertEqual(self.evaluate(self.posting(posting_date=date(2026, 8, 23))).status, EligibilityStatus.ELIGIBLE)
        self.assertEqual(self.evaluate(self.posting(contract_type="contract")).status, EligibilityStatus.INELIGIBLE)

    def test_us_offer_ambiguous_sponsorship_needs_review(self) -> None:
        offer = replace(self.posting().offer, country="United States")
        decision = self.evaluate(self.posting(offer=offer, work_country="US"))
        self.assertEqual(decision.status, EligibilityStatus.NEEDS_REVIEW)
        self.assertEqual(decision.work_authorization, "authorized")
        self.assertEqual(decision.sponsorship_required, "yes")
        self.assertEqual(self.evaluate(self.posting(offer=offer, work_country="US",
                        sponsorship_available=SponsorshipAvailability.NOT_STATED)).status,
                         EligibilityStatus.ELIGIBLE)
        self.assertEqual(self.evaluate(self.posting(offer=offer, work_country="US",
                        sponsorship_available=SponsorshipAvailability.NOT_AVAILABLE)).status,
                         EligibilityStatus.INELIGIBLE)


if __name__ == "__main__":
    unittest.main()
