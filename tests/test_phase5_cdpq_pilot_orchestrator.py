from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from scripts.phase5_cdpq_pilot_orchestrator import (
    AnswerReference,
    PilotOrchestratorError,
    _load_json,
    _mapping_for_field,
    _validate_field_metadata,
    classify_fields,
    run_orchestrator,
)


ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"


class Phase5CdpqPilotOrchestratorTests(unittest.TestCase):
    def test_observed_cdpq_labels_map_without_manual_classification(self):
        root = Path(__file__).resolve().parents[1]
        config = _load_json(
            root / "config" / "cdpq_pilot_orchestrator.json",
            "orchestrator_config",
        )
        observed = [
            ("given_name_s", "identity.first_name"),
            ("family_name", "identity.last_name"),
            ("i_have_a_preferred_name", "identity.has_preferred_name"),
            ("street_name_and_type", "contact.address_line_1"),
            ("city", "contact.city"),
            ("postal_code", "contact.postal_code"),
        ]
        for normalized_label, expected in observed:
            with self.subTest(normalized_label=normalized_label):
                self.assertEqual(
                    _mapping_for_field(
                        {
                            "normalized_label": normalized_label,
                            "autocomplete": "",
                        },
                        config["field_rules"],
                    ),
                    expected,
                )

    def test_classifies_ready_missing_and_unknown_without_values(self):
        fields = [
            {
                "field_fingerprint": "first",
                "label": "First Name",
                "normalized_label": "first_name",
                "input_type": "text",
                "required": True,
                "autocomplete": "given-name",
            },
            {
                "field_fingerprint": "unknown",
                "label": "Custom question",
                "normalized_label": "custom_question",
                "input_type": "text",
                "required": False,
                "autocomplete": "",
            },
        ]
        rules = [
            {
                "answer_key": "identity.first_name",
                "aliases": ["first_name"],
                "autocomplete": ["given-name"],
            }
        ]
        decisions = classify_fields(
            fields,
            rules=rules,
            references=[
                AnswerReference("identity.first_name", ORIGIN, True, True)
            ],
            exact_domain=ORIGIN,
        )
        self.assertEqual(decisions[0]["status"], "ready")
        self.assertEqual(decisions[1]["status"], "decision_required")
        self.assertNotIn("value", json.dumps(decisions).casefold())

    def test_rejects_value_bearing_or_secret_field_metadata(self):
        with self.assertRaisesRegex(
            PilotOrchestratorError, "field_metadata_contains_unexpected_keys"
        ):
            _validate_field_metadata(
                {
                    "field_values_read": False,
                    "field_metadata": [
                        {
                            "field_fingerprint": "a",
                            "label": "First Name",
                            "normalized_label": "first_name",
                            "input_type": "text",
                            "required": True,
                            "autocomplete": "",
                            "value": "must-not-pass",
                        }
                    ],
                }
            )
        with self.assertRaisesRegex(
            PilotOrchestratorError, "secret_bearing_field_unexpected"
        ):
            _validate_field_metadata(
                {
                    "field_values_read": False,
                    "field_metadata": [
                        {
                            "field_fingerprint": "b",
                            "label": "Password",
                            "normalized_label": "password",
                            "input_type": "password",
                            "required": True,
                            "autocomplete": "",
                        }
                    ],
                }
            )

    def test_end_to_end_is_idempotent_and_writes_only_safe_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "config").mkdir()
            (root / "runtime").mkdir()
            config = {
                "pilot": {
                    "exact_origin": ORIGIN,
                    "job_requisition_id": "R04871",
                    "application_language": "fr",
                    "canonical_document_name": "CV_Yann-Emmanuel_BROU.pdf",
                },
                "reports": {
                    "account_verification": "verified.json",
                    "authenticated_inventory": "inventory.json",
                    "field_metadata": "metadata.json",
                },
                "private_answer_catalog": "answers.csv",
                "private_field_mappings": "private/field_mappings_private.csv",
                "field_rules": [
                    {
                        "answer_key": "identity.first_name",
                        "aliases": ["first_name"],
                        "autocomplete": ["given-name"],
                    }
                ],
            }
            (root / "config" / "cdpq_pilot_orchestrator.json").write_text(
                json.dumps(config), encoding="utf-8"
            )
            (root / "runtime" / "verified.json").write_text(
                json.dumps(
                    {
                        "status": "PASS",
                        "resolution": "already_verified",
                        "application_submitted": False,
                    }
                ),
                encoding="utf-8",
            )
            inventory = {
                "status": "PASS",
                "exact_origin": ORIGIN,
                "job_requisition_id": "R04871",
                "workflow_stage": "my_information",
                "application_submitted": False,
            }
            (root / "runtime" / "inventory.json").write_text(
                json.dumps(inventory), encoding="utf-8"
            )
            metadata = dict(inventory)
            metadata.update(
                {
                    "field_values_read": False,
                    "field_metadata": [
                        {
                            "field_index": 1,
                            "field_fingerprint": "first",
                            "label": "First Name",
                            "normalized_label": "first_name",
                            "input_type": "text",
                            "required": True,
                            "autocomplete": "given-name",
                            "mapping_status": "classification_pending",
                            "answer_key": "",
                        }
                    ],
                }
            )
            (root / "runtime" / "metadata.json").write_text(
                json.dumps(metadata), encoding="utf-8"
            )
            with (root / "runtime" / "answers.csv").open(
                "w", encoding="utf-8", newline=""
            ) as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=[
                        "normalized_question_key",
                        "ats_domain",
                        "secure_value_reference",
                        "user_validated",
                    ],
                )
                writer.writeheader()
                writer.writerow(
                    {
                        "normalized_question_key": "identity.first_name",
                        "ats_domain": ORIGIN,
                        "secure_value_reference": "keyring:identity.first_name",
                        "user_validated": "true",
                    }
                )

            first = run_orchestrator(root)
            second = run_orchestrator(root)
            self.assertEqual(first["checkpoint"], "ready_for_controlled_fill")
            self.assertEqual(second["field_decisions"], first["field_decisions"])
            safe_output = (
                root / "runtime" / "phase5_cdpq_pilot_status.json"
            ).read_text(encoding="utf-8")
            self.assertNotIn("keyring:identity.first_name", safe_output)
            self.assertFalse(first["application_submitted"])


if __name__ == "__main__":
    unittest.main()
