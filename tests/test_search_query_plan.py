"""Policy query tactic and receipt coverage regression tests."""
import json
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest

from ats_automation.search.query_plan import planned_targets
from ats_automation.search.adapters.source_receipt import SourceReceiptPort, scope_for, receipt_path

POLICY = {
    "scope": {"maximum_posting_age_days": 30},
    "priority_roles": ["Forward Deployed Engineer", "Applied AI Engineer", "Software Engineer"],
    "role_terms": ["Forward Deployed Engineer", "Applied AI Engineer", "Software Engineer", "AI Agent Engineer"],
}


def target(provider):
    return {"id": provider, "provider": provider, "name": provider, "market": "all",
            "url": f"https://www.{provider}.com/jobs"}


class QueryPlanningTests(unittest.TestCase):
    def test_platform_market_role_filters_and_unique_tactics(self):
        rows = planned_targets([target("linkedin"), target("indeed")], POLICY)
        self.assertEqual(len(rows), 3 * (2 * 4 + 4 * 2))
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        self.assertEqual([r["market"] for r in rows], sorted([r["market"] for r in rows],
            key=("US", "FR", "GB").index))
        french = [r for r in rows if r["provider"] == "indeed" and r["market"] == "FR"]
        self.assertTrue(all(r["url"].startswith("https://fr.indeed.com/jobs?") for r in french))
        self.assertTrue(any(r["query_plan"]["native_filters"]["date_posted"] == "past_14_days"
                            for r in french))
        self.assertTrue(any(r["query_plan"]["native_filters"]["date_posted"] == "unrestricted"
                            for r in french))
        linkedin = [r for r in rows if r["provider"] == "linkedin"]
        self.assertTrue(any(r["query_plan"]["native_filters"]["easy_apply"] == "enabled"
                            for r in linkedin))
        self.assertTrue(any(r["query_plan"]["native_filters"] == {
            "job_type": "full_time", "date_posted": "past_month", "experience_level": "unrestricted",
            "easy_apply": "enabled"} for r in linkedin))

    def test_deferred_gmail_does_not_generate_targets(self):
        self.assertEqual(planned_targets([target("gmail_alerts")], POLICY), [])

    def test_direct_company_target_not_rewritten(self):
        row = dict(target("company_site"), url="https://careers.example.com/jobs", id="company")
        result = planned_targets([row], POLICY)
        self.assertEqual(len(result), 3)
        self.assertEqual({r["url"] for r in result}, {row["url"]})
        self.assertFalse(any("query_plan" in r for r in result))

    def test_receipt_requires_filter_and_page_coverage(self):
        first, second = planned_targets([target("linkedin")], POLICY)[:2]
        now = datetime.now(timezone.utc)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            scope = scope_for("linkedin", first)
            self.assertNotEqual(receipt_path(path,"linkedin",first), receipt_path(path,"linkedin",second))
            query = first["query_plan"]
            observed = {key: query[key] for key in ("keywords", "location", "native_filters")}
            receipt = {"version":1,"scope":scope,"captured_at":now.isoformat(),
                       "capture_method":"authorized_codex_readonly_browser",
                       "coverage":{"complete":True,"pages":1,"terminal":"empty_results",
                         "terminal_evidence":"No results","terminal_url":scope["url"],
                         "observed_scope": observed,
                         "page_observations":[{"number":1,"url":scope["url"],
                                               "fingerprint":"a"*64,"exact_count":0, "observed_scope": observed}]},
                       "listings":[]}
            filename = receipt_path(path, "linkedin", first)
            port = SourceReceiptPort(path)
            def persist():
                filename.write_text(json.dumps(receipt), encoding="utf-8")
            persist()
            self.assertTrue(port.discover("linkedin",first).complete)
            self.assertFalse(port.discover("linkedin",second).complete)
            receipt["coverage"]["page_observations"][0]["observed_scope"] = {**observed, "native_filters": {}}
            persist()
            self.assertFalse(port.discover("linkedin",first).complete)
            receipt["coverage"]["page_observations"][0]["observed_scope"] = observed
            receipt["coverage"]["observed_scope"] = {**observed, "location":"United Kingdom"}
            persist()
            self.assertFalse(port.discover("linkedin",first).complete)
            receipt["coverage"]["observed_scope"] = observed
            receipt["coverage"]["page_observations"][0]["url"] = scope["url"].replace("United+States", "France")
            persist()
            self.assertFalse(port.discover("linkedin",first).complete)
            receipt["coverage"]["page_observations"][0]["url"] = scope["url"]
            # Native LinkedIn UI uses verified geoId rather than the location label.
            actual_url = scope["url"].replace("&location=United+States", "")
            receipt["coverage"]["page_observations"][0]["url"] = actual_url
            receipt["coverage"]["terminal_url"] = actual_url
            persist()
            self.assertTrue(port.discover("linkedin",first).complete)
            receipt["coverage"]["page_observations"][0]["url"] = actual_url.replace("103644278", "105015875")
            receipt["coverage"]["terminal_url"] = receipt["coverage"]["page_observations"][0]["url"]
            persist()
            self.assertFalse(port.discover("linkedin",first).complete)
            receipt["coverage"]["page_observations"][0]["url"] = scope["url"]
            receipt["coverage"]["terminal_url"] = scope["url"]
            receipt["coverage"]["page_observations"][0]["exact_count"] = 1
            persist()
            self.assertFalse(port.discover("linkedin",first).complete)
            receipt["coverage"]["complete"] = False
            receipt["coverage"]["terminal"] = "incomplete"
            persist()
            self.assertFalse(port.discover("linkedin",first).complete)
            self.assertEqual(port.discover("linkedin",first).reason, "incomplete")

    def test_repeated_page_url_cannot_prove_complete_pagination(self):
        row = planned_targets([target("linkedin")], POLICY)[0]
        scope = scope_for("linkedin", row)
        observed = {key: row["query_plan"][key] for key in ("keywords", "location", "native_filters")}
        base = {"url": scope["url"], "exact_count": 0, "observed_scope": observed}
        first = {**base, "number": 1, "fingerprint": "a" * 64}
        second = {**base, "number": 2, "fingerprint": "b" * 64}
        receipt = {"version": 1, "scope": scope, "captured_at": datetime.now(timezone.utc).isoformat(),
                   "capture_method": "authorized_codex_readonly_browser",
                   "coverage": {"complete": True, "pages": 2, "terminal": "exhausted",
                                "terminal_evidence": "Last page", "terminal_url": scope["url"],
                                "observed_scope": observed, "page_observations": [first, second]},
                   "listings": []}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            filename = receipt_path(path, "linkedin", row)
            port = SourceReceiptPort(path)
            def persist():
                filename.write_text(json.dumps(receipt), encoding="utf-8")
            persist()
            self.assertFalse(port.discover("linkedin", row).complete)
            receipt["coverage"]["complete"] = False
            receipt["coverage"]["terminal"] = "incomplete"
            persist()
            self.assertEqual(port.discover("linkedin", row).reason, "incomplete")
            receipt["coverage"]["complete"] = True
            receipt["coverage"]["terminal"] = "exhausted"
            second["url"] = scope["url"] + "&start=25"
            receipt["coverage"]["terminal_url"] = second["url"]
            persist()
            self.assertTrue(port.discover("linkedin", row).complete)
