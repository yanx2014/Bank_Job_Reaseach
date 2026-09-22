from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ats_automation.database import DatabaseError, WorkflowDatabase
from ats_automation.enums import ApplicationState
from ats_automation.models import JobOffer
from ats_automation.service import WorkflowError, WorkflowService


class ServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        database = WorkflowDatabase(Path(self.temporary_directory.name) / "workflow.db")
        self.service = WorkflowService(database)
        self.service.initialize()
        self.job_key, _ = self.service.register_job(
            JobOffer(
                source="LinkedIn",
                source_job_id="9001",
                employer="Example Bank",
                title="Junior Data Analyst",
                country="France",
            )
        )

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def _prepare(self) -> None:
        for target in (
            ApplicationState.SCREENED,
            ApplicationState.ELIGIBLE,
            ApplicationState.PREPARING,
            ApplicationState.PREPARED,
        ):
            self.service.transition(self.job_key, target, reason="test")

    def test_service_blocks_direct_submission_transition(self) -> None:
        self._prepare()
        with self.assertRaises(WorkflowError):
            self.service.transition(
                self.job_key,
                ApplicationState.SUBMITTING,
                reason="must not bypass approval",
            )

    def test_one_use_approval_flow(self) -> None:
        self._prepare()
        approval_id = self.service.request_submission_approval(self.job_key)
        self.service.approve_submission(approval_id)
        self.service.begin_submission(self.job_key, approval_id)
        self.assertEqual(
            self.service.database.get_job(self.job_key).state,
            ApplicationState.SUBMITTING,
        )
        with self.assertRaises((DatabaseError, WorkflowError)):
            self.service.begin_submission(self.job_key, approval_id)
        self.service.confirm_submission(self.job_key, "confirmation-page:fixture-001")
        self.assertEqual(
            self.service.database.get_job(self.job_key).state,
            ApplicationState.SUBMITTED,
        )

    def test_duplicate_registration_resumes_existing_job(self) -> None:
        key, inserted = self.service.register_job(
            JobOffer(
                source="LinkedIn",
                source_job_id="9001",
                employer="Changed display name",
                title="Changed title",
                country="France",
            )
        )
        self.assertEqual(key, self.job_key)
        self.assertFalse(inserted)


if __name__ == "__main__":
    unittest.main()

