from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from scripts.phase5_cdpq_private_answer_setup import (
    PrivateAnswerSetupError,
    configure_private_answers,
)


ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"


class Phase5CdpqPrivateAnswerSetupTests(unittest.TestCase):
    def _fixture(self, root: Path, *, required: bool = True, answer_key: str = ""):
        (root / "config").mkdir()
        (root / "runtime").mkdir()
        (root / "config" / "cdpq_pilot_orchestrator.json").write_text(
            json.dumps(
                {
                    "pilot": {"exact_origin": ORIGIN},
                    "private_answer_catalog": "private/form_answers_private.csv",
                    "private_field_mappings": "private/field_mappings_private.csv",
                    "field_rules": [
                        {
                            "answer_key": "identity.first_name",
                            "aliases": ["first_name"],
                            "autocomplete": ["given-name"],
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        with (root / "runtime" / "phase5_cdpq_missing_profile_fields.csv").open(
            "w", encoding="utf-8", newline=""
        ) as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=[
                    "field_fingerprint",
                    "label",
                    "input_type",
                    "required",
                    "answer_key",
                    "reason",
                ],
            )
            writer.writeheader()
            writer.writerow(
                {
                    "field_fingerprint": "field-1",
                    "label": "First Name",
                    "input_type": "text",
                    "required": str(required).lower(),
                    "answer_key": answer_key,
                    "reason": "missing_private_answer",
                }
            )

    def test_stores_only_reference_and_never_plain_value(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._fixture(root, answer_key="identity.first_name")
            stored: dict[str, str] = {}
            result = configure_private_answers(
                root,
                secret_input_fn=lambda _: "Private Candidate Value",
                choose_fn=lambda _: "1",
                store_fn=lambda reference, value: stored.setdefault(reference, value),
            )
            self.assertEqual(result["configured"], 1)
            self.assertEqual(list(stored.values()), ["Private Candidate Value"])
            catalog = (
                root / "runtime" / "private" / "form_answers_private.csv"
            ).read_text(encoding="utf-8")
            self.assertNotIn("Private Candidate Value", catalog)
            self.assertIn("keyring://ats-automation-form-answer/", catalog)

    def test_unknown_field_can_receive_private_custom_mapping(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._fixture(root, answer_key="")
            choices = iter(["c"])
            configure_private_answers(
                root,
                secret_input_fn=lambda _: "Private Candidate Value",
                choose_fn=lambda _: next(choices),
                store_fn=lambda _reference, _value: None,
            )
            mapping = (
                root / "runtime" / "private" / "field_mappings_private.csv"
            ).read_text(encoding="utf-8")
            self.assertIn("custom.field-1", mapping)

    def test_required_field_cannot_be_skipped(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._fixture(root, required=True, answer_key="identity.first_name")
            with self.assertRaisesRegex(
                PrivateAnswerSetupError, "required_answer_missing"
            ):
                configure_private_answers(
                    root,
                    secret_input_fn=lambda _: "",
                    choose_fn=lambda _: "1",
                    store_fn=lambda _reference, _value: None,
                )


if __name__ == "__main__":
    unittest.main()
