from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from ats_automation.search.identity import digest
from ats_automation.search.rule_promotion import _hash, stage_reviewed_rule
from ats_automation.search.rule_learning import proposals

ROOT = Path(__file__).resolve().parents[1]
URL = "https://example.test/jobs/123"


class RulePromotionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        config = self.root / "config"
        config.mkdir()
        shutil.copyfile(ROOT / "config/eligibility_policy.json", config / "eligibility_policy.json")
        self.active = config / "search_elimination_rules.json"
        # Deliberately omit the salary handler so this represents a genuinely
        # new covered pattern instead of a duplicate of an already active rule.
        payload = json.loads((ROOT / "config/search_elimination_rules.json").read_text(encoding="utf-8"))
        payload["context_rules"] = [r for r in payload["context_rules"] if r["kind"] != "annual_base_salary"]
        self.active.write_text(json.dumps(payload), encoding="utf-8")
        self.before = self.active.read_bytes()
        listing = {"source":"company_site","market":"US","canonical_url":URL}
        text = "On-site in United States. Annual base salary USD 100000."
        negative = "On-site in United States. Annual base salary USD 150000."
        self.fixtures = [
            {"id":"historical-low","offer_id":"o1","listing":listing,
             "snapshot":{"complete":True,"text":text,"metadata":{},"url":URL},
             "evaluated_on":"2026-12-21","expected_reject":True},
            {"id":"historical-high","offer_id":"o2","listing":listing,
             "snapshot":{"complete":True,"text":negative,"metadata":{},"url":URL},
             "evaluated_on":"2026-12-21","expected_reject":False},
        ]
        self.proposal, = proposals([{
            "outcome":"REFUSED","offer_id":"o1","market":"US","canonical_url":URL,
            "reason":json.dumps(["salary:below"]), "listing":json.dumps(listing),
            "evidence":json.dumps({"source_snapshot":{"content_hash":digest(text)},
              "facts":{"salary_base_annual_max":100000,"salary_currency":"USD",
                       "evidence":{"salary_base_annual_max":"Annual base salary USD 100000"}}})}])
        self.review = {"proposal_id":self.proposal["proposal_id"],"reviewer":"qa","author":"developer",
                       "decision":"APPROVED","test_report":"reviewed QA receipt fixture",
                       "tests_passed":True,"approved":True,"reviewed_scope":self.proposal["scope"],
                       "proposal_sha256":_hash(self.proposal),"fixture_sha256":_hash(self.fixtures),
                       "baseline_sha256":hashlib.sha256(self.before).hexdigest()}

    def test_stage_replays_and_keeps_active_unchanged(self):
        path = stage_reviewed_rule(self.root,self.proposal,self.review,self.fixtures)
        candidate = json.loads((path/"candidate_rules.json").read_text(encoding="utf-8"))
        report = json.loads((path/"replay-report.json").read_text(encoding="utf-8"))
        self.assertEqual(candidate["context_rules"][-1]["kind"],"annual_base_salary")
        self.assertEqual(report["state"],"STAGED_REQUIRES_GOVERNED_RELEASE")
        self.assertEqual(report["positive_count"],1)
        self.assertEqual(report["negative_count"],1)
        self.assertTrue(report["passed"])
        self.assertEqual(self.active.read_bytes(), self.before)
        self.assertTrue(path.is_relative_to(self.root/"runtime/private/search/rule_staging"))

    def test_unbound_review_and_invalid_replay_fail_closed(self):
        with self.assertRaises(ValueError):
            stage_reviewed_rule(self.root,self.proposal,{},self.fixtures)
        with self.assertRaises(ValueError):
            stage_reviewed_rule(self.root,self.proposal,{**self.review,"reviewer":"developer"},self.fixtures)
        self.fixtures[1]["snapshot"]["text"]=self.fixtures[0]["snapshot"]["text"]
        self.review["fixture_sha256"]=_hash(self.fixtures)
        with self.assertRaisesRegex(ValueError,"replay failed"):
            stage_reviewed_rule(self.root,self.proposal,self.review,self.fixtures)
        self.assertEqual(self.active.read_bytes(), self.before)

    def test_duplicate_existing_rule_and_missing_negative_replay(self):
        self.fixtures.pop()
        self.review["fixture_sha256"]=_hash(self.fixtures)
        with self.assertRaisesRegex(ValueError, "negative"):
            stage_reviewed_rule(self.root,self.proposal,self.review,self.fixtures)


if __name__ == "__main__":
    unittest.main()
