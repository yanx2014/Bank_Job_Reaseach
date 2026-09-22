from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ats_automation.database import WorkflowDatabase
from ats_automation.enums import ApplicationState
from ats_automation.service import WorkflowService


class LegacyImportTests(unittest.TestCase):
    def test_import_is_idempotent_and_preserves_submitted_state(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            registry = root / "registry.json"
            registry.write_text(
                json.dumps(
                    {
                        "records": [
                            {
                                "record_id": "linkedin-123",
                                "source": "LinkedIn",
                                "source_job_id": "123",
                                "source_url": "https://www.linkedin.com/jobs/view/123",
                                "company": "Example",
                                "title": "Analyst",
                                "country": "France",
                                "external_application_url": "https://jobs.example/apply",
                                "ats_platform": "Greenhouse",
                                "offer_language": "English",
                                "application_status": "submitted",
                                "screening_status": "eligible",
                                "decision_reason": "Submitted",
                                "internship_flag": False,
                                "skill_match_count": 3,
                                "experience_gate": "passed",
                                "language_gate": "passed",
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            service = WorkflowService(WorkflowDatabase(root / "workflow.db"))
            service.initialize()
            self.assertEqual(service.import_legacy_registry(registry), (1, 0))
            self.assertEqual(service.import_legacy_registry(registry), (0, 1))
            self.assertEqual(
                service.database.get_job("linkedin:123").state,
                ApplicationState.SUBMITTED,
            )


if __name__ == "__main__":
    unittest.main()
