from datetime import date
from pathlib import Path
import json
import tempfile
import unittest

from ats_automation.search.prefilter import prefilter, load_rules

ROOT = Path(__file__).resolve().parents[1]
RULE = {"id": "test-qualification-tenant", "kind": "mandatory_qualification_bullet_years",
        "sources": ["ashby"], "tenant": "thread-ai"}
URL = "https://jobs.ashbyhq.com/thread-ai/7e4c3f81-9471-415a-9a05-9b97b0a65d5d"
BODY = "What We're Looking For\n\n - 6+ years of backend software development experience\n\n - Python\n\nNice To Have\n - Java"


class QualificationBulletTests(unittest.TestCase):
    def evaluate(self, text=BODY, *, source="ashby", tenant="thread-ai", url=URL,
                 complete=True, snapshot_url=None, rule=RULE, identifier=URL.rsplit("/", 1)[-1]):
        rules = load_rules(ROOT / "config/search_elimination_rules.json")
        rules["context_rules"] = [rule]
        return prefilter({"source": source, "provider_tenant": tenant, "canonical_url": url, "market": "US",
                          "source_job_id": identifier},
                         {"text": text, "complete": complete, "metadata": {}, "url": snapshot_url or url},
                         rules, today=date(2026, 12, 21))

    def test_exact_source_scoped_qualification(self):
        self.assertEqual(self.evaluate()["rule"], RULE["id"])
        self.assertEqual(self.evaluate(BODY.replace("6+", "2+"))["rule"], RULE["id"])
        self.assertEqual(self.evaluate(BODY.replace("We're", "We’re"))["rule"], RULE["id"])

    def test_ambiguity_falls_through(self):
        cases = [BODY.replace("6+", "1+"), BODY.replace("6+", "0–6"), BODY.replace("6+", "6 months – 3"),
                 BODY.replace("What We're Looking For", "Preferred Qualifications"),
                 BODY.replace("Nice To Have", "Other qualifications"),
                 BODY.replace("6+ years", "Minimum 6+ years"),
                 BODY.replace("experience\n", "experience preferred\n"),
                 BODY.replace("experience\n", "experience or a relevant degree\n"),
                 BODY.replace("experience\n", "experience, or 1 year with a qualification\n"),
                 BODY.replace(" - Python", " - Comparable evidence is acceptable"),
                 BODY.replace(" - Python", " - Or 1 year of backend experience"),
                 BODY.replace(" - Python", " - A professional degree or 1 year of relevant experience"),
                 BODY.replace("experience\n", "experience (not a hard requirement)\n"),
                 BODY + "\nWe will consider candidates with less experience.",
                 BODY.replace(" - Python", "Other responsibilities\n - Python"),
                 BODY.replace(" - 6+", " - Python\n - 6+"),
                 BODY.replace("Nice To Have", "What We're Looking For\nNice To Have"),
                 BODY + "\nEquivalent experience is welcome.",
                 BODY.replace("experience\n", "experience ideally\n"),
                 BODY.replace("experience\n", "experience or related field\n")]
        for case in cases:
            with self.subTest(case=case):
                self.assertIsNone(self.evaluate(case))

    def test_source_identity_and_complete_snapshot(self):
        self.assertIsNone(self.evaluate(tenant="other"))
        self.assertIsNone(self.evaluate(identifier="other"))
        self.assertIsNone(self.evaluate(source="lever"))
        self.assertIsNone(self.evaluate(url=URL.replace("thread-ai", "other")))
        self.assertIsNone(self.evaluate(url=URL.replace("jobs.ashbyhq.com", "other.test")))
        self.assertIsNone(self.evaluate(complete=False))
        self.assertIsNone(self.evaluate(snapshot_url=URL + "-other"))

    def test_validated_scope(self):
        path = ROOT / "config/search_elimination_rules.json"
        raw = json.loads(path.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            (directory / "eligibility_policy.json").write_bytes((path.parent / "eligibility_policy.json").read_bytes())
            stub = directory / path.name
            for bad in ({**RULE, "tenant": "other"}, {**RULE, "sources": ["ashby", "lever"]},
                        {key: value for key, value in RULE.items() if key != "tenant"}):
                stub.write_text(json.dumps({**raw, "context_rules": [bad]}), encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_rules(stub)


if __name__ == "__main__":
    unittest.main()
