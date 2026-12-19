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

    def test_internship_in_title_or_description_is_rejected(self) -> None:
        title_offer = replace(self.posting().offer, title="Data Analyst Internship")
        self.assertEqual(
            self.evaluate(self.posting(offer=title_offer)).status,
            EligibilityStatus.INELIGIBLE,
        )
        self.assertEqual(
            self.evaluate(self.posting(description="This is a stage in data analytics.")).status,
            EligibilityStatus.INELIGIBLE,
        )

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
                sponsorship_available=SponsorshipAvailability.NOT_AVAILABLE,
            )
        )
        self.assertEqual(decision.status, EligibilityStatus.INELIGIBLE)
        self.assertEqual(decision.sponsorship_required, "unknown")

    def test_uk_offer_remains_outside_target_countries(self) -> None:
        offer = replace(self.posting().offer, country="United Kingdom")
        decision = self.evaluate(self.posting(offer=offer))
        self.assertEqual(decision.status, EligibilityStatus.INELIGIBLE)

    def test_30_day_full_time_scope(self) -> None:
        self.assertEqual(self.evaluate(self.posting(posting_date=date(2026, 8, 23))).status, EligibilityStatus.ELIGIBLE)
        self.assertEqual(self.evaluate(self.posting(contract_type="contract")).status, EligibilityStatus.INELIGIBLE)

    def test_us_offer_needs_review_until_status_is_verified(self) -> None:
        offer = replace(self.posting().offer, country="United States")
        decision = self.evaluate(self.posting(offer=offer))
        self.assertEqual(decision.status, EligibilityStatus.NEEDS_REVIEW)


if __name__ == "__main__":
    unittest.main()
