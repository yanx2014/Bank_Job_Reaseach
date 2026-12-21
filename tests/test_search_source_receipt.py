from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path

from ats_automation.search.adapters.source_receipt import SourceReceiptPort, scope_for, receipt_path
from ats_automation.search.discovery import adapter_for


class SourceReceiptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.current = datetime(2026, 12, 21, tzinfo=timezone.utc)
        self.target = {"id":"linkedin","name":"LinkedIn","url":"https://www.linkedin.com/jobs",
                       "market":"US"}
        self.scope = scope_for("linkedin", self.target)
        self.url = "https://www.linkedin.com/jobs/view/123"
        self.data = {
            "version":1,"scope":self.scope,"captured_at":self.current.isoformat(),
            "capture_method":"authorized_codex_readonly_browser",
            "coverage":{"complete":True,"pages":1,"terminal":"exact_result_boundary",
                        "terminal_evidence":"We found more results that might still be a good fit",
                        "terminal_url":"https://www.linkedin.com/jobs/search"},
            "listings":[{"canonical_url":self.url,"source_job_id":"123","title":"Software Engineer",
                         "company":"Example","page":1,"exact_result":True,
                         "snapshot":{"url":self.url,"title":"Software Engineer","complete":True,
                                     "text":"Apply now. Python and SQL. Full-time.",
                                     "completeness_evidence":"Expanded description inspected to bottom",
                                     "metadata":{"active":True,"work_country":"US"}}}],
        }
        self.port = SourceReceiptPort(self.root, now=lambda:self.current)

    def write(self):
        receipt_path(self.root,"linkedin", self.target).write_text(json.dumps(self.data), encoding="utf-8")

    def test_adapter_roundtrip_and_mutated_snapshot(self):
        self.write()
        adapter = adapter_for("linkedin", browser=self.port)
        result = adapter.discover(self.target)
        self.assertTrue(result.complete)
        self.assertEqual(len(result.listings), 1)
        self.assertTrue(adapter.detail(result.listings[0])["complete"])
        self.data["listings"][0]["snapshot"]["text"] += " Changed."
        self.write()
        self.assertFalse(adapter.detail(result.listings[0])["complete"])

    def test_partial_and_stale(self):
        self.data["coverage"].update(complete=False, terminal="unsupported_pagination")
        self.write()
        result = self.port.discover("linkedin", self.target)
        self.assertFalse(result.complete)
        self.assertEqual(len(result.listings), 1)
        self.data["captured_at"] = (self.current-timedelta(hours=25)).isoformat()
        self.write()
        self.assertEqual(self.port.discover("linkedin", self.target).listings, [])

    def test_boundary_and_sensitive_text(self):
        self.data["coverage"]["terminal_evidence"] = "Some arbitrary text"
        self.write()
        self.assertFalse(self.port.discover("linkedin", self.target).complete)
        self.data["coverage"]["terminal_evidence"] = "We found more results"
        self.data["listings"][0]["snapshot"]["text"] += " password=secret"
        self.write()
        self.assertEqual(self.port.discover("linkedin", self.target).listings, [])

    def test_scope_and_nonexact(self):
        self.write()
        self.assertFalse(self.port.discover("linkedin", {**self.target,"market":"GB"}).complete)
        self.data["listings"][0]["exact_result"] = False
        self.write()
        self.assertFalse(self.port.discover("linkedin", self.target).complete)

    def test_unverified_url_id(self):
        self.data["listings"][0]["source_job_id"] = "999"
        self.write()
        self.assertFalse(self.port.discover("linkedin", self.target).complete)

    def test_indeed_workday_direct_route(self):
        from ats_automation.search.adapters.source_receipt import _direct_job
        indeed = scope_for("indeed", {"id":"indeed","name":"Indeed","market":"FR","url":"https://fr.indeed.com/jobs"})
        self.assertEqual(_direct_job("https://fr.indeed.com/viewjob?jk=ab12","ab12",indeed),"fr.indeed.com")
        with self.assertRaises(ValueError):
            _direct_job("https://fr.indeed.com/viewjob?jk=ab12&from=tracking","ab12",indeed)
        wd = scope_for("workday", {"id":"example","name":"Example","market":"US","url":"https://example.wd1.myworkdayjobs.com/en-US/Careers"})
        direct = "https://example.wd1.myworkdayjobs.com/en-US/Careers/job/NY/Engineer_R123"
        self.assertEqual(_direct_job(direct,"R123",wd),"example.wd1.myworkdayjobs.com")
        with self.assertRaises(ValueError):
            _direct_job(direct.replace("example.wd1","other.wd1"),"R123",wd)


if __name__ == "__main__":
    unittest.main()
