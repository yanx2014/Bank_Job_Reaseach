import unittest
from types import SimpleNamespace

from scripts.phase5_cdpq_controlled_fill_core import ControlledFillError
from scripts.phase5_cdpq_experience import date_readback
from scripts.phase5_cdpq_resume_source import parse_dates, extract_experience, job_title_before_comma


class ExperienceSourceTests(unittest.TestCase):
    def test_title_prefix_rule_in_both_languages(self):
        for source, expected in (
            ("Data analyst apprentice, Additional detail", "Data analyst apprentice"),
            ("Analyste de données en alternance, Précision, Autre détail", "Analyste de données en alternance"),
            ("  Exact title  ", "Exact title"),
        ):
            with self.subTest(language_independent=True):
                self.assertEqual(job_title_before_comma(source), expected)
        for source in ("", "  , Detail"):
            with self.assertRaises(ValueError):
                job_title_before_comma(source)

    def test_date_display_can_hold_committed_value_while_editor_is_empty(self):
        control = SimpleNamespace(input_value=lambda: "", get_attribute=lambda key: None)
        display = SimpleNamespace(count=lambda: 1, inner_text=lambda: "09")
        verified, states = date_readback(control, display, "9")
        self.assertTrue(verified)
        self.assertFalse(states['input']['numeric'])
        self.assertTrue(states['display']['matches_expected'])
        control.input_value = lambda: "10"
        self.assertFalse(date_readback(control, display, "9")[0])

    def test_resume_dates_and_shared_year(self):
        self.assertEqual(parse_dates("Oct. 2023 - Nov. 2025"), [("10", "2023"), ("11", "2025")])
        self.assertEqual(parse_dates("Jul. - Sep. 2023"), [("07", "2023"), ("09", "2023")])
        for invalid in ("Oct. 2023 - present", "December - January 2023", "Oct. 2026 - Nov. 2025"):
            with self.assertRaises(ValueError):
                parse_dates(invalid)

    def test_exact_pdf_titles_locations_descriptions_without_enrichment(self):
        def row(text, top, right=None):
            words = [{"text": text, "x0": 20, "x1": 260}]
            if right:
                words.append({"text": right, "x0": 400, "x1": 520})
            return {"text": text + (" " + right if right else ""), "top": top, "words": words}
        rows = [row("PROFESSIONAL EXPERIENCE", 10), row("Example A, City A", 30, "Oct. 2023 - Nov. 2025"),
                row("Exact title, Exact qualifier", 44), row("Exact description", 60), row("continued verbatim.", 72),
                row("Example B, Exact second title, City B", 100, "Jul. - Sep. 2023"), row("SKILLS", 130)]
        records = extract_experience(rows, ["Example A", "Example B"])
        self.assertEqual(records[0]["title"], "Exact title")
        self.assertEqual(records[0]["location"], "City A")
        self.assertEqual(records[0]["description"], "Exact description continued verbatim.")
        self.assertEqual(records[1]["title"], "Exact second title")
        self.assertEqual(records[1]["location"], "City B")
        self.assertEqual(records[1]["description"], "")


if __name__ == "__main__":
    unittest.main()
