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
    _load_candidate_answers,
    _mapping_for_field,
    _validate_field_metadata,
    classify_fields,
    run_orchestrator,
)


ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"


class Phase5CdpqPilotOrchestratorTests(unittest.TestCase):
    def test_live_ats_english_pilot_selects_canonical_english_resume(self):
        root = Path(__file__).resolve().parents[1]
        config = _load_json(
            root / "config" / "cdpq_pilot_orchestrator.json",
            "orchestrator_config",
        )
        self.assertEqual(config["pilot"]["exact_origin"], ORIGIN)
        self.assertEqual(config["pilot"]["job_requisition_id"], "R04871")
        self.assertEqual(config["pilot"]["application_language"], "en")
        self.assertEqual(
            config["pilot"]["canonical_document_name"],
            "Resume_Yann-Emmanuel_BROU.pdf",
        )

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
        self.assertEqual(decisions[0]["status"], "ready_private")
        self.assertEqual(decisions[1]["status"], "omit_optional")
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
            (root / "profile" / "job_application").mkdir(parents=True)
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
                "candidate_profile": "profile/job_application/candidate_profile.json",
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
            (root / "profile" / "job_application" / "candidate_profile.json").write_text(
                json.dumps({"answers": {}}), encoding="utf-8"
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
            self.assertEqual(first["field_decisions"][0]["status"], "ready_private")
            self.assertEqual(second["field_decisions"], first["field_decisions"])
            safe_output = (
                root / "runtime" / "phase5_cdpq_pilot_status.json"
            ).read_text(encoding="utf-8")
            self.assertNotIn("keyring:identity.first_name", safe_output)
            self.assertFalse(first["application_submitted"])

    def test_observed_six_fields_use_profile_and_omit_optional_street(self):
        root = Path(__file__).resolve().parents[1]
        config = _load_json(
            root / "config" / "cdpq_pilot_orchestrator.json",
            "orchestrator_config",
        )
        answers = _load_candidate_answers(
            root / config["candidate_profile"]
        )
        observed = [
            ("given_name_s", True, "text"),
            ("family_name", True, "text"),
            ("i_have_a_preferred_name", False, "checkbox"),
            ("street_name_and_type", False, "text"),
            ("city", False, "text"),
            ("postal_code", False, "text"),
        ]
        fields = [
            {
                "field_fingerprint": f"field-{index}",
                "label": label,
                "normalized_label": label,
                "input_type": input_type,
                "required": required,
                "autocomplete": "",
            }
            for index, (label, required, input_type) in enumerate(observed)
        ]
        decisions = classify_fields(
            fields,
            rules=config["field_rules"],
            references=[],
            exact_domain=ORIGIN,
            candidate_answers=answers,
        )
        self.assertEqual(
            [item["status"] for item in decisions],
            [
                "ready_profile",
                "ready_profile",
                "ready_profile",
                "omit_optional",
                "ready_profile",
                "ready_profile",
            ],
        )
        self.assertNotIn("Yann-Emmanuel", json.dumps(decisions))
        self.assertNotIn("92000", json.dumps(decisions))

    def test_required_street_remains_unresolved(self):
        root = Path(__file__).resolve().parents[1]
        config = _load_json(
            root / "config" / "cdpq_pilot_orchestrator.json",
            "orchestrator_config",
        )
        decision = classify_fields(
            [{
                "field_fingerprint": "street",
                "label": "Street Name and Type",
                "normalized_label": "street_name_and_type",
                "input_type": "text",
                "required": True,
                "autocomplete": "",
            }],
            rules=config["field_rules"],
            references=[],
            exact_domain=ORIGIN,
            candidate_answers=_load_candidate_answers(
                root / config["candidate_profile"]
            ),
        )[0]
        self.assertEqual(decision["status"], "missing_private_answer")

    def test_profile_and_private_reference_conflict_blocks(self):
        root = Path(__file__).resolve().parents[1]
        config = _load_json(
            root / "config" / "cdpq_pilot_orchestrator.json",
            "orchestrator_config",
        )
        decision = classify_fields(
            [{
                "field_fingerprint": "first",
                "label": "Given Name(s)",
                "normalized_label": "given_name_s",
                "input_type": "text",
                "required": True,
                "autocomplete": "",
            }],
            rules=config["field_rules"],
            references=[AnswerReference("identity.first_name", ORIGIN, True, True)],
            exact_domain=ORIGIN,
            candidate_answers=_load_candidate_answers(
                root / config["candidate_profile"]
            ),
        )[0]
        self.assertEqual(decision["status"], "candidate_source_conflict_review")


if __name__ == "__main__":
    unittest.main()
