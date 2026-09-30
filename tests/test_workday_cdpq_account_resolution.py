from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ats_automation.database import WorkflowDatabase
from scripts.phase5_workday_cdpq_acceptance import load_pilot
from scripts.phase5_workday_cdpq_account_resolution import (
    ACCOUNT_KEY,
    JOB_KEY,
    _ensure_metadata,
    classify_account_result_text,
)


class WorkdayCdpqAccountResolutionTests(unittest.TestCase):
    def test_repository_pilot_can_register_account_resolution_metadata(self) -> None:
        root = Path(__file__).resolve().parents[1]
        pilot = load_pilot(root / "config" / "workday_pilots.json")
        with tempfile.TemporaryDirectory() as directory:
            database = WorkflowDatabase(Path(directory) / "workflow.db")
            _ensure_metadata(
                database,
                pilot=pilot,
                candidate_email="candidate@example.test",
            )

            job = database.get_job(JOB_KEY)
            account = database.get_account(ACCOUNT_KEY)
            self.assertIsNotNone(job)
            self.assertIsNotNone(account)
            self.assertEqual(job.offer.employer, "La Caisse")
            self.assertEqual(account.employer, "La Caisse")
            self.assertEqual(account.exact_origin, pilot.exact_origin)

    def test_existing_account_requires_explicit_server_message(self) -> None:
        self.assertEqual(
            classify_account_result_text(
                "An account with this email address already exists. Sign in instead."
            ),
            "existing_account",
        )
        self.assertEqual(
            classify_account_result_text(
                "Already have an account? Sign In"
            ),
            "",
        )

    def test_verification_screen_is_classified_after_creation(self) -> None:
        self.assertEqual(
            classify_account_result_text(
                "Check your email to continue. Enter the verification code."
            ),
            "verification_required",
        )

    def test_unrelated_or_unknown_text_fails_closed(self) -> None:
        self.assertEqual(
            classify_account_result_text("Create Account Email Address Password"),
            "",
        )
        self.assertEqual(classify_account_result_text("Unexpected server response"), "")


if __name__ == "__main__":
    unittest.main()
