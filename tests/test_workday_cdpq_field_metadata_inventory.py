from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.phase5_workday_cdpq_field_metadata_inventory import (
    FieldMetadataInventoryGateError,
    _load_inventory_precondition,
    _normalize_field_metadata,
    _safe_one_field_metadata,
)


ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"


class WorkdayCdpqFieldMetadataInventoryTests(unittest.TestCase):
    def test_preferred_section_disambiguates_repeated_legal_name_labels(self):
        fields = _normalize_field_metadata([
            {"label": "Given Name(s)", "input_type": "text",
             "field_context": "formField-legalName--firstName"},
            {"label": "Given Name(s)", "input_type": "text",
             "field_context": "formField-preferredName--firstName"},
        ], exact_origin=ORIGIN)
        self.assertNotEqual(fields[0]["field_fingerprint"], fields[1]["field_fingerprint"])
        self.assertEqual(fields[1]["normalized_label"], "preferred_given_name_s")
        self.assertEqual(fields[1]["semantic_scope"], "preferred_name")

    def test_single_field_identity_never_carries_a_value(self):
        class Locator:
            def evaluate(self, script, **kwargs):
                self.script = script
                return {"label": "Given Name(s)", "input_type": "text",
                        "required": True, "autocomplete": "given-name",
                        "value": "private-value-must-be-discarded"}

        locator = Locator()
        field = _safe_one_field_metadata(locator, exact_origin=ORIGIN)
        self.assertEqual(field["normalized_label"], "given_name_s")
        self.assertNotIn("value", field)
        self.assertNotIn(".value", locator.script)

    def test_requires_passed_secret_free_authenticated_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "inventory.json"
            payload = {
                "status": "PASS",
                "exact_origin": ORIGIN,
                "job_requisition_id": "R04871",
                "workflow_stage": "my_information",
                "field_inventory": {"text_inputs": 5, "checkboxes": 1},
                "personal_data_entered": False,
                "resume_uploaded": False,
                "application_submitted": False,
            }
            path.write_text(json.dumps(payload), encoding="utf-8")
            loaded = _load_inventory_precondition(
                path,
                exact_origin=ORIGIN,
                job_requisition_id="R04871",
            )
            self.assertEqual(loaded["workflow_stage"], "my_information")

            payload["personal_data_entered"] = True
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(
                FieldMetadataInventoryGateError,
                "authenticated_inventory_precondition_failed",
            ):
                _load_inventory_precondition(
                    path,
                    exact_origin=ORIGIN,
                    job_requisition_id="R04871",
                )

    def test_metadata_is_stable_and_never_returns_field_values(self):
        fields = _normalize_field_metadata(
            [
                {
                    "label": " First   Name ",
                    "input_type": "text",
                    "required": True,
                    "autocomplete": "given-name",
                    "value": "must-not-be-returned",
                },
                {
                    "label": "I have a preferred name",
                    "input_type": "checkbox",
                    "required": False,
                    "value": True,
                },
            ],
            exact_origin=ORIGIN,
        )

        self.assertEqual(fields[0]["normalized_label"], "first_name")
        self.assertEqual(fields[0]["autocomplete"], "given-name")
        self.assertEqual(fields[1]["input_type"], "checkbox")
        serialized = json.dumps(fields)
        self.assertNotIn("must-not-be-returned", serialized)
        self.assertNotIn('"value"', serialized)
        self.assertEqual(
            fields,
            _normalize_field_metadata(
                [
                    {
                        "label": " First   Name ",
                        "input_type": "text",
                        "required": True,
                        "autocomplete": "given-name",
                    },
                    {
                        "label": "I have a preferred name",
                        "input_type": "checkbox",
                        "required": False,
                    },
                ],
                exact_origin=ORIGIN,
            ),
        )

    def test_password_field_fails_closed(self):
        with self.assertRaisesRegex(
            FieldMetadataInventoryGateError,
            "secret_bearing_field_unexpected",
        ):
            _normalize_field_metadata(
                [{"label": "Password", "input_type": "password"}],
                exact_origin=ORIGIN,
            )


if __name__ == "__main__":
    unittest.main()
