import unittest
from types import SimpleNamespace
from unittest.mock import patch
import json
import tempfile
from pathlib import Path

from scripts.phase5_cdpq_controlled_fill_core import ControlledFillError
from scripts.phase5_cdpq_questions import (
    classify_question, wait_for_choice, load_question_answers, load_reusable_defaults,
    OPTIONAL_DEFAULT_KEY, REQUIRED_ACK_KEY, MARKETING_DEFAULT_KEY, option_semantic,
)


class QuestionScopeTests(unittest.TestCase):
    def test_delayed_dropdown_readback_waits_without_another_click(self):
        timer = [0.0]
        guards = []
        button = SimpleNamespace(inner_text=lambda: "Yes" if timer[0] >= 0.3 else "Select One")
        wait_for_choice(button, "Yes", lambda: guards.append(True), clock=lambda: timer[0],
                        pause=lambda step: timer.__setitem__(0, timer[0] + step))
        self.assertAlmostEqual(timer[0], 0.45)
        self.assertGreaterEqual(len(guards), 4)

    def test_unconfirmed_choice_stops_without_another_click(self):
        timer = [0.0]
        button = SimpleNamespace(inner_text=lambda: "Select One")
        with self.assertRaisesRegex(ControlledFillError, "question_readback_mismatch"):
            wait_for_choice(button, "Yes", lambda: None, timeout=0.4, clock=lambda: timer[0],
                            pause=lambda step: timer.__setitem__(0, timer[0] + step))

    def test_consent_option_semantics_are_narrow(self):
        self.assertEqual(option_semantic("I consent to the use described above"), "positive")
        self.assertEqual(option_semantic("I do not consent to this use"), "negative")
        self.assertEqual(option_semantic("Select One"), "placeholder")
        self.assertEqual(option_semantic("Prefer not to answer"), "unknown")
        timer = [0.0]
        button = SimpleNamespace(inner_text=lambda: "I do not consent" if timer[0] >= 0.3 else "Select One")
        wait_for_choice(button, "No", lambda: None, semantic="negative", clock=lambda: timer[0],
                        pause=lambda step: timer.__setitem__(0, timer[0] + step))

    def test_old_consent_does_not_cover_newly_discovered_provider_clause(self):
        payload = {"exact_origin": "https://fixture.invalid", "job_requisition_id": "R00000",
                   "scope": "this_application_only"}
        with patch.object(Path, "read_text", return_value=json.dumps(payload)):
            with self.assertRaisesRegex(ControlledFillError, "full_ai_consent_scope_needs_user_answer"):
                load_question_answers(Path("."), "https://fixture.invalid", "R00000")

    def test_reusable_defaults_are_scoped_and_explicit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "profile/job_application/reusable_form_answers.csv"
            path.parent.mkdir(parents=True)
            header = "schema_version,normalized_question_key,original_question_label,answer_type,answer,scope,source,user_validated,verified_at\n"
            rows = [
                f"1,{OPTIONAL_DEFAULT_KEY},Optional,boolean,false,optional non-factual,user,true,2026-10-08",
                f"1,{REQUIRED_ACK_KEY},Required,boolean,true,mandatory acknowledgement only,user,true,2026-10-08",
                f"1,{MARKETING_DEFAULT_KEY},Marketing,boolean,false,promotional opt-in,user,true,2026-10-08",
                "1,application.answer_capture_policy,Capture,policy,record reusable answers,all,user,true,2026-10-08",
            ]
            path.write_text(header + "\n".join(rows) + "\n", encoding="utf-8")
            self.assertEqual(load_reusable_defaults(root), {
                OPTIONAL_DEFAULT_KEY: False, REQUIRED_ACK_KEY: True, MARKETING_DEFAULT_KEY: False})

    def test_explicit_pledge_question_identity(self):
        self.assertEqual(classify_question('Have you heard about our employer pledge “Invested in the community?”*'), 'employer_pledge_awareness')

    def test_consent_is_not_generalized_to_other_processing(self):
        approved = ('With your consent, your application may be managed using artificial intelligence tools. '
                    'This consent is optional and does not affect your application.')
        self.assertEqual(classify_question(approved), 'optional_ai_screening_consent')
        with self.assertRaises(ControlledFillError):
            classify_question('With your consent, your application may be managed by sharing it with other employers.')
        with self.assertRaises(ControlledFillError):
            classify_question('Do you consent to marketing?')


if __name__ == '__main__':
    unittest.main()
