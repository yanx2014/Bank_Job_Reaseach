import unittest
from types import SimpleNamespace
from unittest.mock import patch
import json

from scripts.phase5_cdpq_controlled_fill_core import ControlledFillError
from scripts.phase5_cdpq_questions import classify_question, wait_for_choice, load_question_answers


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

    def test_old_consent_does_not_cover_newly_discovered_provider_clause(self):
        from pathlib import Path
        payload = {"exact_origin": "https://fixture.invalid", "job_requisition_id": "R00000",
                   "scope": "this_application_only"}
        with patch.object(Path, "read_text", return_value=json.dumps(payload)):
            with self.assertRaisesRegex(ControlledFillError, "full_ai_consent_scope_needs_user_answer"):
                load_question_answers(Path("."), "https://fixture.invalid", "R00000")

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
