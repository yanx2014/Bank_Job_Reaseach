from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ats_automation.search.skills_inventory import build_inventory, load_inventory, match_skill, skill_aliases, write_inventory
from ats_automation.eligibility import EligibilityPolicy

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "config/eligibility_policy.json"

MD = """## Direct CV, project and profile evidence

| Category | Skills |
|---|---|
| Software | Python, Linux, Model Context Protocol (MCP) |

## LinkedIn skills

1. Python
2. SAP BusinessObjects
3. Claude Agent SDK

## Claude Certified Developer – Foundations

| Area | Certification-backed topics |
|---|---|
| Secure development | prompt injection defense, deterministic hooks |

## Matching policy
"""


class SkillInventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.markdown = Path(self.temp.name) / "skills.md"
        self.markdown.write_text(MD, encoding="utf-8")
        self.output = Path(self.temp.name) / "skills.json"

    def test_build_and_validate(self):
        data = write_inventory(self.markdown, POLICY, self.output)
        self.assertEqual(data["linkedin_displayed_count"], 3)
        self.assertEqual(data, build_inventory(self.markdown, POLICY))
        self.assertEqual(data, load_inventory(self.output))

    def test_alias_dedup_and_provenance(self):
        data = build_inventory(self.markdown, POLICY)
        a = match_skill(data, "MCP")
        b = match_skill(data, "Model Context Protocol (MCP)")
        self.assertEqual(a["id"], b["id"])
        self.assertTrue(match_skill(data, "Python", experience_required=True))
        self.assertIsNotNone(match_skill(data, "Claude Agent SDK"))
        self.assertIsNone(match_skill(data, "Claude Agent SDK", experience_required=True))
        self.assertIsNone(match_skill(data, "prompt injection defense", experience_required=True))
        self.assertIsNotNone(match_skill(data, "prompt injection defense"))
        self.assertIsNone(match_skill(data, "Rust"))
        self.assertNotIn("prompt injection defense", skill_aliases(data, experience_required=True))

    def test_source_change_changes_hash(self):
        first = build_inventory(self.markdown, POLICY)
        self.markdown.write_text(MD + "\nextra", encoding="utf-8")
        self.assertNotEqual(first["markdown_sha256"], build_inventory(self.markdown, POLICY)["markdown_sha256"])


if __name__ == "__main__":
    unittest.main()
