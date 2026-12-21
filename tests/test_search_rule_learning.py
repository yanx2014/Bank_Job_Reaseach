from __future__ import annotations

import json
import unittest
from datetime import date
from pathlib import Path

from ats_automation.search.prefilter import prefilter, load_rules
from ats_automation.search.rule_learning import proposals, reviewed_rule

ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / "config/search_elimination_rules.json"
URL = "https://example.test/jobs/123"


class RuleLearningTests(unittest.TestCase):
    def decision(self, text, *, source="company_site", market="US", complete=True, metadata=None):
        listing = {"source": source, "market": market, "canonical_url": URL}
        snapshot = {"text": "On-site in United States. " + text, "complete": complete,
                    "metadata": metadata or {}, "url": URL}
        return prefilter(listing, snapshot, load_rules(RULES), today=date(2026, 12, 21))

    def test_exact_mandatory_minimum_and_counterexamples(self):
        self.assertEqual(self.decision("Minimum 3 years of professional experience.")["rule"],
                         "mandatory_experience")
        for text in ("3 years preferred.", "Minimum 0-3 years of experience.",
                     "Minimum 3 years of experience or a degree.", "Minimum 1 year.",
                     "We prefer a minimum of 3 years of experience."):
            with self.subTest(text=text):
                self.assertIsNone(self.decision(text))
        self.assertIsNone(self.decision("Minimum 3 years of experience.", complete=False))

    def test_explicit_sponsorship_with_work_country(self):
        self.assertEqual(self.decision("Visa sponsorship is not available.")["rule"],
                         "explicit_no_sponsorship")
        for text in ("Visa sponsorship is not required.", "Sponsorship available.",
                     "No sponsorship needed for already authorized employees."):
            self.assertIsNone(self.decision(text))
        self.assertIsNone(self.decision("Visa sponsorship is not available.", market="FR"))

    def test_market_salary_and_compensation_context(self):
        self.assertEqual(self.decision("Annual base salary USD 119,999.")["rule"], "annual_base_salary")
        for text in ("Annual base salary USD 120,000.", "Annual base salary USD 100k–150k.",
                     "Annual base salary USD 100k including bonus.",
                     "Total compensation USD 100k.", "Annual base salary GBP 48k.",
                     "Annual base salary USD 100k. Annual base salary USD 150k."):
            with self.subTest(text=text):
                self.assertIsNone(self.decision(text))
        self.assertEqual(self.decision("Annual base salary EUR 47000.", market="FR",
                                      metadata={"market":"FR"})["rule"], "annual_base_salary")

    def test_source_and_metadata_required(self):
        self.assertIsNone(self.decision("Minimum 4 years.", source="gmail_alerts"))
        self.assertIsNotNone(self.decision("Text", metadata={"employment_type": "internship"}))
        self.assertIsNone(self.decision("We mentor interns."))
        self.assertIsNone(self.decision("Text", metadata={"employment_type": "Full-time"}))

    def test_promotion_requires_scoped_review_and_evidence(self):
        rows = [{"outcome":"REFUSED", "offer_id":"o1", "market":"US", "canonical_url":URL,
                 "reason":json.dumps(["salary:below"]), "listing":json.dumps({"source":"company_site"}),
                 "evidence":json.dumps({"source_snapshot":{"content_hash":"abc"},
                                        "facts":{"salary_base_annual_max":100000,"salary_currency":"USD",
                                                 "evidence":{"salary_base_annual_max":"Annual base salary USD 100000"}}})}]
        proposal, = proposals(rows)
        self.assertEqual(proposal["scope"]["kind"], "annual_base_salary")
        self.assertEqual(proposal["observations"][0]["excerpt"], "Annual base salary USD 100000")
        with self.assertRaises(ValueError):
            reviewed_rule(proposal, {})
        approval = {"proposal_id":proposal["proposal_id"], "reviewer":"qa", "author":"developer",
                    "decision":"APPROVED", "test_report":"test_search_rule_learning passed",
                    "tests_passed":True,"approved":True,"reviewed_scope":proposal["scope"]}
        rule = reviewed_rule(proposal, approval)
        self.assertEqual(rule["sources"], ["company_site"])
        with self.assertRaises(ValueError):
            reviewed_rule(proposal, {**approval,"reviewer":"developer"})
        with self.assertRaises(ValueError):
            reviewed_rule(proposal, {**approval,"reviewed_scope":{**proposal["scope"],"sources":["linkedin"]}})


if __name__ == "__main__":
    unittest.main()
