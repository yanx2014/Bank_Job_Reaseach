from __future__ import annotations

import json
import unittest
from pathlib import Path

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
CV_DIR = ROOT / "recherche_emploi" / "cv" / "pdf"
SOURCE_DIR = ROOT / "recherche_emploi" / "cv" / "source"
EXPECTED = {"fr": "CV_Yann-Emmanuel_BROU.pdf", "en": "CV_Yann-Emmanuel_BROU_EN.pdf"}
FORBIDDEN_ACTIVE_NAMES = {
    "CV_Yann_Emmanuel_Brou_Business_Analyst_Finance_Risques.pdf",
    "CV_Yann_Emmanuel_Brou_Business_Analyst_Paiements.pdf",
    "CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf",
    "CV_Yann_Emmanuel_Brou_Risques_Operationnels.pdf",
    "CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf",
    "Resume_Yann-Emmanuel_BROU.pdf",
}


class CanonicalCvConfigurationTests(unittest.TestCase):
    def test_configuration_allows_only_two_language_cvs(self) -> None:
        config = json.loads(
            (ROOT / "recherche_emploi/config/cv_variants.json").read_text(encoding="utf-8")
        )
        self.assertTrue(config["canonical_only"])
        self.assertEqual(set(config["canonical_cvs"]), set(EXPECTED))
        for language, filename in EXPECTED.items():
            self.assertEqual(config["canonical_cvs"][language]["filename"], filename)
            self.assertEqual(config["canonical_cvs"][language]["path"], f"cv/pdf/{filename}")

    def test_active_pdf_directory_contains_only_canonical_pdfs(self) -> None:
        active_names = {path.name for path in CV_DIR.glob("*.pdf")}
        self.assertEqual(active_names, set(EXPECTED.values()))
        self.assertFalse(active_names & FORBIDDEN_ACTIVE_NAMES)

    def test_pdfs_are_one_page_with_selectable_text_and_linkedin_link(self) -> None:
        for language, filename in EXPECTED.items():
            with self.subTest(language=language):
                reader = PdfReader(CV_DIR / filename)
                self.assertEqual(len(reader.pages), 1)
                text = "\n".join(page.extract_text() or "" for page in reader.pages)
                self.assertIn("Yann-Emmanuel Brou", text)
                self.assertIn("OpenAI Agents SDK", text)
                links = []
                for page in reader.pages:
                    for annotation in page.get("/Annots", []):
                        action = annotation.get_object().get("/A")
                        if action and action.get("/URI"):
                            links.append(action.get("/URI"))
                self.assertIn("https://www.linkedin.com/in/yann-emmanuel-brou/", links)

    def test_removed_content_is_absent_from_active_sources(self) -> None:
        combined = "\n".join(
            (SOURCE_DIR / name).read_text(encoding="utf-8")
            for name in ("CV_Yann-Emmanuel_BROU.tex", "CV_Yann-Emmanuel_BROU_EN.tex")
        )
        for forbidden in (
            "3e sur 19", "3rd out of 19", "Agent de prospection LinkedIn",
            "LinkedIn and email prospecting agent", "La Providence",
            "OMNES Education London", "Vapi", "API REST", "user enablement",
            "governance and compliance",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, combined)
        self.assertIn(r"\fontsize{15.5pt}{18.5pt}", combined)

    def test_active_configuration_does_not_reference_old_cv_names(self) -> None:
        paths = (
            ROOT / "config/ats_automation.example.toml",
            ROOT / "recherche_emploi/config/cv_variants.json",
            ROOT / "scripts/build_all_personalization.py",
            ROOT / "scripts/generate_motivation_messages.py",
            ROOT / "docs/PERSONNALISATION_SCHEMA.md",
        )
        combined = "\n".join(path.read_text(encoding="utf-8") for path in paths)
        for forbidden in FORBIDDEN_ACTIVE_NAMES:
            self.assertNotIn(forbidden, combined)


if __name__ == "__main__":
    unittest.main()
