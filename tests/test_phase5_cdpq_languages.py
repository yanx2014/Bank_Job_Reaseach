import unittest
from pathlib import Path

from scripts.phase5_cdpq_controlled_fill_core import ControlledFillError
from scripts.phase5_cdpq_languages import load_language_records


class LanguagePolicyTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]
        self.answers = {
            "language.french": {"value": "native", "status": "verified", "scope": "application_form"},
            "language.english": {"value": "B2; TOEIC 800", "status": "verified", "scope": "application_form"},
        }

    def test_two_languages_and_qualitative_mapping(self):
        records = load_language_records(self.root, self.answers)
        self.assertEqual(records, [
            {"language": "French", "fluent": True, "spoken": "Expert", "written": "Expert"},
            {"language": "English", "fluent": True, "spoken": "Advanced", "written": "Advanced"},
        ])
        self.assertNotIn("B2", repr(records))
        self.assertNotIn("TOEIC", repr(records))

    def test_unverified_language_fact_blocks(self):
        self.answers["language.english"]["status"] = "inferred"
        with self.assertRaisesRegex(ControlledFillError, "english_language_fact_unverified"):
            load_language_records(self.root, self.answers)


if __name__ == "__main__":
    unittest.main()
