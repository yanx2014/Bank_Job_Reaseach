from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ats_automation.database import WorkflowDatabase
from ats_automation.models import JobOffer
from ats_automation.security import SecretDetectedError


class DatabaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = WorkflowDatabase(Path(self.temporary_directory.name) / "workflow.db")
        self.database.initialize()

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_duplicate_job_is_not_inserted_twice(self) -> None:
        offer = JobOffer(
            source="LinkedIn",
            source_job_id="123",
            employer="Example",
            title="Analyst",
            country="France",
        )
        self.assertTrue(self.database.insert_job("linkedin:123", offer))
        self.assertFalse(self.database.insert_job("linkedin:123", offer))
        self.assertEqual(len(self.database.events_for("linkedin:123")), 1)

    def test_secret_metadata_never_reaches_sqlite(self) -> None:
        offer = JobOffer(
            source="LinkedIn",
            source_job_id="124",
            employer="Example",
            title="Analyst",
            country="France",
            metadata={"password": "forbidden"},
        )
        with self.assertRaises(SecretDetectedError):
            self.database.insert_job("linkedin:124", offer)

    def test_integrity_check_scans_stored_json(self) -> None:
        offer = JobOffer(
            source="LinkedIn",
            source_job_id="125",
            employer="Example",
            title="Analyst",
            country="France",
        )
        self.database.insert_job("linkedin:125", offer)
        self.assertEqual(self.database.integrity_check(), "ok")


if __name__ == "__main__":
    unittest.main()

