from __future__ import annotations

import tempfile
import unittest
from dataclasses import replace
from datetime import date
from pathlib import Path

from ats_automation.database import WorkflowDatabase
from ats_automation.eligibility import EligibilityEngine, EligibilityPolicy, JobPosting
from ats_automation.enums import ApplicationState
from ats_automation.models import JobOffer
from ats_automation.preflight import PreflightAction, PreflightService


ROOT = Path(__file__).parents[1]


class PreflightTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = WorkflowDatabase(Path(self.temporary_directory.name) / "workflow.db")
        engine = EligibilityEngine(
            EligibilityPolicy.from_file(ROOT / "config" / "eligibility_policy.json")
        )
        self.preflight = PreflightService(self.database, engine)

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def posting(self, source_job_id: str = "phase2-100") -> JobPosting:
        return JobPosting(
            offer=JobOffer(
                source="LinkedIn",
                source_job_id=source_job_id,
                employer="Example American Technology Company",
                title="Junior Software Engineer",
                country="France",
            ),
            posting_date=date(2026, 9, 22),
            contract_type="full_time",
            description="Permanent work using Python and SQL.",
            required_skills=("Python", "SQL"),
            posting_language="English",
            employer_headquarters_country="US",
            employer_global_employee_count=1000,
            employer_evidence=("https://example.test/about",),
            work_arrangement="hybrid",
            work_country="FR",
            work_location_evidence=("https://example.test/job",),
        )

    def test_new_eligible_job_is_recorded_as_eligible(self) -> None:
        result = self.preflight.evaluate(
            self.posting(), evaluated_on=date(2026, 9, 22), record=True
        )
        self.assertEqual(result.action, PreflightAction.APPLY)
        self.assertTrue(result.recorded)
        self.assertEqual(
            self.database.get_job(result.job_key).state,
            ApplicationState.ELIGIBLE,
        )

    def test_ineligible_job_is_recorded_as_withdrawn(self) -> None:
        posting = replace(self.posting("phase2-101"), required_skills=("Python",))
        result = self.preflight.evaluate(posting, evaluated_on=date(2026, 9, 22), record=True)
        self.assertEqual(result.action, PreflightAction.SKIP)
        self.assertEqual(
            self.database.get_job(result.job_key).state,
            ApplicationState.WITHDRAWN,
        )

    def test_unfinished_job_is_reevaluated_under_new_policy(self) -> None:
        posting = self.posting("phase2-104")
        self.database.initialize()
        self.database.insert_job("linkedin:phase2-104", posting.offer, initial_state=ApplicationState.PREPARING)
        result = self.preflight.evaluate(replace(posting, employer_global_employee_count=999),
                                         evaluated_on=date(2026, 9, 22))
        self.assertEqual(result.action, PreflightAction.SKIP)

    def test_submitted_duplicate_is_blocked_before_eligibility(self) -> None:
        posting = self.posting("phase2-102")
        self.database.initialize()
        self.database.insert_job(
            "linkedin:phase2-102",
            posting.offer,
            initial_state=ApplicationState.SUBMITTED,
        )
        result = self.preflight.evaluate(posting, evaluated_on=date(2026, 9, 22))
        self.assertEqual(result.action, PreflightAction.BLOCK_ALREADY_SUBMITTED)
        self.assertIsNone(result.decision)

    def test_unfinished_duplicate_is_resumed_without_new_record(self) -> None:
        posting = self.posting("phase2-103")
        self.database.initialize()
        self.database.insert_job(
            "linkedin:phase2-103",
            posting.offer,
            initial_state=ApplicationState.PREPARING,
        )
        result = self.preflight.evaluate(
            posting, evaluated_on=date(2026, 9, 22), record=True
        )
        self.assertEqual(result.action, PreflightAction.RESUME_EXISTING)
        self.assertFalse(result.recorded)
        self.assertEqual(len(self.database.events_for(result.job_key)), 1)


if __name__ == "__main__":
    unittest.main()
