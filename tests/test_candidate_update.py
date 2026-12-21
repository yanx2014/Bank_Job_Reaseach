from __future__ import annotations
import copy
import csv
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.candidate_sources import load_projection, validate_sources
from scripts.phase5_cdpq_experience import load_experience
from scripts.phase5_cdpq_resume_source import job_title_before_comma
from scripts.select_cover_letter_evidence import (
    ROOT, load_catalog, select_evidence, validate_coverage, validate_draft,
)
from scripts.generate_motivation_messages import generate


class CandidateUpdateTests(unittest.TestCase):
    def test_search_reference_is_generated_from_active_policy(self):
        from scripts.job_search_policy import render, OUTPUT
        text = render(ROOT)
        self.assertEqual((ROOT / OUTPUT).read_text(encoding="utf-8"), text)
        self.assertIn("Le mois passé", text)
        self.assertIn("minimum_two_verified_skills", text)

    def test_salary_selection_policy_passes_undisclosed_and_crossing_ranges(self):
        from scripts.job_search_policy import render
        text = render(ROOT)
        self.assertIn("salaire est non communiqué (PASS)", text)
        self.assertIn("maximum de la fourchette atteint le seuil", text)
        self.assertIn("maximum de la fourchette est inférieur au seuil", text)
        self.assertIn("salary_minimum_or_undisclosed", text)
        for path in ("config/eligibility_policy.json",
                     "recherche_emploi/config/job_search_keywords.json"):
            data = json.loads((ROOT / path).read_text(encoding="utf-8"))
            scope = next(value for value in data.values() if isinstance(value, dict)
                         and "minimum_annual_base_salary_by_market" in value)
            self.assertEqual(scope["minimum_annual_base_salary_by_market"], {
                "US": {"amount": 120000, "currency": "USD"},
                "FR": {"amount": 48000, "currency": "EUR"},
                "GB": {"amount": 48000, "currency": "GBP"},
            })
            self.assertEqual(scope["max_confirmed_applications_per_legal_entity_city"], 2)
            self.assertEqual(scope["salary_unknown"], "pass")
            self.assertEqual(scope["salary_range_basis"], "maximum")

    def test_search_experience_preferences_match_across_projections(self):
        for path, key in (
            ("config/eligibility_policy.json", "search_preferences"),
            ("recherche_emploi/config/job_search_keywords.json", "scope"),
            ("profile/job_application/candidate_profile.json", "career_preferences"),
        ):
            scope = json.loads((ROOT / path).read_text(encoding="utf-8"))[key]
            self.assertEqual(scope["experience_years"], {"minimum": 0, "maximum": 1})
            self.assertEqual(scope["experience_range_basis"], "minimum")
        from scripts.job_search_policy import render
        self.assertIn("mandatory_experience_at_most_1_year", render(ROOT))

    def test_bilingual_projection_matches_validated_pdfs(self):
        self.assertEqual(validate_sources(ROOT)["experience_records"], 4)
        for lang in ("fr", "en"):
            projection = load_projection(ROOT, lang)
            self.assertEqual([x["company"] for x in projection["experience"]],
                             ["TechNFirms", "Safran Transmission Systems"])
            self.assertEqual([x["institution"] for x in projection["education"]], ["ECE Paris"])
            school = projection["education"][0]
            self.assertEqual((school["start"], school["end"]), ("2022-09", "2026-06"))
            self.assertTrue(all(x["location"].endswith(", France") for x in projection["experience"]))
            self.assertEqual(load_experience(ROOT, lang), projection["experience"])
            tech, safran = projection["experience"]
            self.assertEqual(tech["title"], {"fr": "Fondateur", "en": "Founder"}[lang])
            self.assertIn("LinkedIn", tech["description"])
            self.assertIn("650", tech["description"])
            self.assertIn("87", tech["description"])
            self.assertIn("37", tech["description"])
            self.assertIn("14", tech["description"])
            self.assertEqual(len(safran["description"].splitlines()), 3)
            self.assertEqual(safran["end"], ["11", "2025"])
            self.assertEqual(projection["interests"][-1], {"fr": "voyages", "en": "travel"}[lang])

    def test_education_dates_must_match_the_reusable_answers(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in ("profile/job_application", "recherche_emploi/cv/pdf"):
                shutil.copytree(ROOT / relative, root / relative)
            path = root / "profile/job_application/reusable_form_answers.csv"
            data = path.read_text(encoding="utf-8")
            old = "education.ece_end,date,2026-06"
            self.assertIn(old, data)
            path.write_text(data.replace(old, "education.ece_end,date,2025-06"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "candidate_education_dates_conflict"):
                validate_sources(root)

    def test_pdf_hash_and_projection_conflicts_are_blocked(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in ("profile/job_application", "recherche_emploi/cv/pdf"):
                shutil.copytree(ROOT / relative, root / relative)
            path = root / "recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf"
            path.write_bytes(path.read_bytes() + b"changed")
            with self.assertRaisesRegex(ValueError, "cv_source_changed"):
                load_projection(root)

    def test_explicit_titles_preserve_genuine_slashes(self):
        self.assertEqual(job_title_before_comma("Founder | AI Solutions and Automation"), "Founder")
        self.assertEqual(job_title_before_comma("Analyst / Risk, Details"), "Analyst / Risk")

    def test_all_story_sources_are_classified(self):
        self.assertGreaterEqual(validate_coverage(ROOT), 10)
        _, catalog, index = load_catalog(ROOT)
        self.assertEqual(len(catalog["professional_stories"]), 17)
        self.assertTrue(index["agentwatch_mcp_servers"]["cover_letter_eligible"])
        self.assertFalse(index["agentwatch_mcp_servers"]["ats_form_eligible"])
        self.assertTrue(index["technfirms_voice_assistant_crm"]["cover_letter_eligible"])
        self.assertFalse(index["ece_student_ambassador"]["cover_letter_eligible"])
        self.assertFalse(index["technfirms_ai_website_generator"]["cover_letter_eligible"])
        self.assertTrue(index["technfirms_b2b_prospecting_campaign"]["cover_letter_eligible"])
        self.assertFalse(index["ece_student_ambassador"]["ats_form_eligible"])
        self.assertFalse(index["education_esigelec_top_10_percent"]["ats_form_eligible"])
        self.assertTrue(all("evidence_id" in item for item in index.values()))

    def test_selector_uses_direct_then_transferable_and_blocks_missing_mandatory(self):
        selected = select_evidence({"language": "en", "needs": [
            {"skill": "OCR", "mandatory": True}, {"skill": "workflow design", "mandatory": False}]})
        self.assertEqual(selected["evidence_ids"][0], "safran_ocr_cost_avoidance")
        self.assertEqual(len(selected["evidence_ids"]), 2)
        self.assertEqual(selected["selection"][1]["matches"][0]["match_type"], "transferable")
        with self.assertRaisesRegex(ValueError, "mandatory_skill_not_demonstrated"):
            select_evidence({"language": "en", "needs": [{"skill": "unverified banking system", "mandatory": True}]})

    def test_new_agentwatch_evidence_is_selected(self):
        for language in ("fr", "en"):
            result = select_evidence({"language": language, "needs": [
                {"skill": "MCP servers", "mandatory": True},
                {"skill": "Langfuse", "mandatory": True}]})
            self.assertEqual(set(result["evidence_ids"]), {"agentwatch_mcp_servers", "agentwatch_evaluation"})
            self.assertEqual(result["word_range"], [250, 320])

    @staticmethod
    def draft(kind="letter", language="en"):
        _, _, index = load_catalog()
        claim = index["safran_ocr_cost_avoidance"]["allowed_formulations"][language][-1]
        company = "Your organisation supports operational data teams." if language == "en" else "Votre organisation accompagne les équipes de données opérationnelles."
        filler = "I can apply these methods to reliable reporting and practical process analysis." if language == "en" else "Je peux appliquer ces méthodes au reporting fiable et à l’analyse concrète des processus."
        if kind == "letter":
            paragraphs = [company + " " + (filler + " ") * 6, claim + " " + (filler + " ") * 7,
                          (filler + " ") * 6, "I would welcome an interview to discuss your team's priorities."]
        else:
            paragraphs = [company + " " + (filler + " ") * 4, claim + " " + (filler + " ") * 2,
                          "I would welcome an interview to discuss your team's priorities and possible practical contributions."]
        return {"language": language, "offer_language": language, "paragraphs": paragraphs,
                "evidence_ids": ["safran_ocr_cost_avoidance"],
                "candidate_claims": [{"evidence_id": "safran_ocr_cost_avoidance", "text": claim, "match_type": "direct"}],
                "company_claims": [{"text": company, "source_url": "https://example.invalid/about"}],
                "offer": {"language": language, "needs": [{"skill": "OCR", "mandatory": True}]}}

    def test_letter_structure_length_and_claim_trace(self):
        draft = self.draft()
        result = validate_draft(draft)
        self.assertEqual(result["paragraphs"], 4)
        self.assertGreaterEqual(result["word_count"], 250)
        bad = copy.deepcopy(draft)
        bad["candidate_claims"][0]["text"] = "Invented accomplishment."
        bad["paragraphs"][1] += " Invented accomplishment."
        with self.assertRaisesRegex(ValueError, "formulation_unverified"):
            validate_draft(bad)
        bad = copy.deepcopy(draft)
        bad["paragraphs"][2] += " I obtained 9999 contracts."
        with self.assertRaisesRegex(ValueError, "numeric_claim_unverified"):
            validate_draft(bad)
        bad = copy.deepcopy(draft)
        bad["paragraphs"][2] += " I led an investment banking division."
        with self.assertRaisesRegex(ValueError, "candidate_claim_untraced"):
            validate_draft(bad)
        with self.assertRaisesRegex(ValueError, "paragraph_count"):
            validate_draft(dict(draft, paragraphs=draft["paragraphs"][:3]))
        with self.assertRaisesRegex(ValueError, "language_mismatch"):
            validate_draft(dict(draft, offer_language="fr"))

    def test_short_message_templates_in_both_languages(self):
        for lang in ("fr", "en"):
            draft = self.draft("message", lang)
            message, manifest = generate(draft)
            self.assertEqual(manifest["paragraphs"], 3)
            self.assertNotIn("[", message)
            self.assertTrue(manifest["document_path"].endswith(".pdf"))
            bad = copy.deepcopy(draft)
            bad["paragraphs"][0] += " Contact: person@example.invalid"
            with self.assertRaisesRegex(ValueError, "contact_details_forbidden"):
                generate(bad)

    def test_private_csvs_cannot_reenter_tracking_allowlist(self):
        private = {"data/contacts_bancaires.csv", "data/job_tracking/recruiter_actions.csv"}
        contract = json.loads((ROOT / "config/post_application_capture_contract.json").read_text(encoding="utf-8"))
        self.assertFalse(private & set(contract["github_sync"]["allowed_paths"]))
        self.assertFalse(private & {x["path"] for x in contract["csv_inventory"]})
        self.assertTrue(all(not (ROOT / path).exists() for path in private))
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertTrue(all(path in ignore for path in private))


if __name__ == "__main__":
    unittest.main()
