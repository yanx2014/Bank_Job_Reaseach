from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.phase5_workday_cdpq_acceptance import (
    EXPECTED_ORIGIN,
    EXPECTED_REQUISITION,
    assert_exact_origin,
    load_pilot,
)


class WorkdayCdpqAcceptanceConfigurationTests(unittest.TestCase):
    def test_repository_pilot_configuration_is_exact_and_non_secret(self) -> None:
        root = Path(__file__).resolve().parents[1]
        pilot = load_pilot(root / "config" / "workday_pilots.json")
        self.assertEqual(pilot.exact_origin, EXPECTED_ORIGIN)
        self.assertEqual(pilot.job_requisition_id, EXPECTED_REQUISITION)
        self.assertEqual(pilot.approved_entry_mode, "Apply Manually")
        self.assertEqual(len(pilot.workflow_stages), 5)

    def test_cross_tenant_url_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "approved CDPQ origin"):
            assert_exact_origin(
                "https://another.wd10.myworkdayjobs.com/en-US/OTHER/job/R04871",
                EXPECTED_ORIGIN,
            )

    def test_duplicate_pilot_configuration_is_rejected(self) -> None:
        pilot = {
            "exact_origin": EXPECTED_ORIGIN,
            "job_path": "/en-US/CDPQ/job/R04871",
            "job_requisition_id": EXPECTED_REQUISITION,
            "job_title": "Analyst, Private Equity Infrastructure",
            "approved_entry_mode": "Apply Manually",
            "workflow_stages": [
                "account",
                "my_information",
                "my_experience",
                "application_questions",
                "review",
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pilots.json"
            path.write_text(json.dumps({"pilots": [pilot, pilot]}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "must be unique"):
                load_pilot(path)


if __name__ == "__main__":
    unittest.main()
