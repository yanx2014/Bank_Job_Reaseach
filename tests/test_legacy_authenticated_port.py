"""Authenticated MCP observation port acceptance with synthetic evidence."""
from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path

from ats_automation.search.adapters.legacy_authenticated_port import LegacyAuthenticatedSearchPort
from ats_automation.search.adapters.source_receipt import SourceReceiptPort, scope_for, receipt_path
from ats_automation.search.discovery import adapter_for
from ats_automation.search.query_plan import planned_targets


class LegacyAuthenticatedPortTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.now = datetime(2026, 12, 21, tzinfo=timezone.utc)
        policy = {"priority_roles": ["Software Engineer"],
                  "scope": {"maximum_posting_age_days": 30}}
        board = {"id": "linkedin", "provider": "linkedin", "name": "LinkedIn",
                 "market": "all", "url": "https://www.linkedin.com/jobs/"}
        self.target = planned_targets([board], policy)[0]
        scope = scope_for("linkedin", self.target)
        observed = {key: self.target["query_plan"][key]
                    for key in ("keywords", "location", "native_filters")}
        self.detail_url = "https://www.linkedin.com/jobs/view/123"
        self.data = {
            "version": 1, "scope": scope, "captured_at": self.now.isoformat(),
            "capture_method": "authorized_codex_readonly_browser",
            "coverage": {"complete": True, "pages": 1, "terminal": "exact_result_boundary",
                         "terminal_evidence": "We found more results",
                         "terminal_url": scope["url"], "observed_scope": observed,
                         "page_observations": [{"number": 1, "url": scope["url"],
                                                "fingerprint": "a" * 64, "exact_count": 1,
                                                "observed_scope": observed}]},
            "listings": [{"canonical_url": self.detail_url, "source_job_id": "123",
                          "title": "Software Engineer", "company": "Example", "page": 1,
                          "exact_result": True,
                          "snapshot": {"url": self.detail_url, "title": "Software Engineer",
                                       "text": "Python and SQL. Full-time.", "complete": True,
                                       "completeness_evidence": "Expanded description checked",
                                       "metadata": {"active": True, "work_country": "US"}}}],
        }
        self.response = {"status": "ok", "destination_verified": True,
                         "destination_evidence": "prior_open_or_navigation",
                         "lifecycle_verified": True,
                         "authentication_verified": False, "coverage": "partial"}
        self.calls = []
        self.receipts = SourceReceiptPort(self.root, now=lambda: self.now)
        self.port = LegacyAuthenticatedSearchPort(self.observe, receipts=self.receipts)

    def write(self):
        receipt_path(self.root, "linkedin", self.target).write_text(
            json.dumps(self.data), encoding="utf-8"
        )

    def observe(self, url):
        self.calls.append(url)
        return self.response

    def test_status_cannot_prove_listing_scope_or_completeness(self):
        self.response.update(title="synthetic@example.invalid", body="Apply now. Python. 123",
                             native_filters=self.target["query_plan"]["native_filters"],
                             complete=True, authentication_verified=True)
        result = self.port.discover("linkedin", self.target)
        self.assertEqual(self.calls, [self.target["url"]])
        self.assertFalse(result.complete)
        self.assertEqual(result.listings, [])
        self.assertEqual(result.pages, 0)
        self.assertEqual(result.reason, "mcp_job_content_unavailable")
        self.assertNotIn("synthetic", repr(result))
        detail = self.port.detail("linkedin", {"canonical_url": self.detail_url})
        self.assertFalse(detail["complete"])
        self.assertEqual(detail["text"], "")
        self.assertEqual(len(self.calls), 1)

    def test_complete_native_evidence_reused_only_from_scoped_receipt(self):
        self.write()
        adapter = adapter_for("linkedin", browser=self.port)
        result = adapter.discover(self.target)
        self.assertTrue(result.complete)
        self.assertEqual(result.listings[0]["canonical_url"], self.detail_url)
        detail = adapter.detail(result.listings[0])
        self.assertTrue(detail["complete"])
        self.assertEqual(detail["text"], "Python and SQL. Full-time.")
        self.assertEqual(self.calls, [self.target["url"], self.detail_url])

    def test_receipt_wrong_or_unverified_scope_stays_partial(self):
        self.data["coverage"]["observed_scope"]["native_filters"] = {}
        self.write()
        result = self.port.discover("linkedin", self.target)
        self.assertFalse(result.complete)
        self.assertEqual(result.listings, [])
        self.assertEqual(result.pages, 0)
        self.assertEqual(result.reason, "mcp_job_content_unavailable")

    def test_lifecycle_and_destination_fail_closed_even_with_receipt(self):
        self.response["lifecycle_verified"] = False
        self.assertEqual(self.port.discover("linkedin", self.target).reason, "mcp_session_lifecycle_unverified")
        self.write()
        self.response["destination_verified"] = False
        result = self.port.discover("linkedin", self.target)
        self.assertFalse(result.complete)
        self.assertEqual(result.reason, "mcp_destination_unverified")

    def test_status_only_claimed_destination_does_not_replace_navigation(self):
        del self.response["destination_evidence"]
        self.assertEqual(self.port.discover("linkedin", self.target).reason, "mcp_destination_unverified")

    def test_changed_receipt_does_not_promote_detail(self):
        self.write()
        result = self.port.discover("linkedin", self.target)
        self.data["captured_at"] = (self.now - timedelta(hours=25)).isoformat()
        self.write()
        self.assertFalse(self.port.detail("linkedin", result.listings[0])["complete"])
        self.assertEqual(len(self.calls), 1)

    def test_unknown_provider_and_bad_url_never_observed(self):
        self.assertFalse(self.port.discover("unknown", self.target).complete)
        bad = {**self.target, "url": "https://example.invalid/jobs"}
        self.assertFalse(self.port.discover("linkedin", bad).complete)
        self.assertEqual(self.calls, [])

    def test_failed_transport_never_echoes_private_response(self):
        def failed(_url):
            raise RuntimeError("synthetic@example.invalid")
        port = LegacyAuthenticatedSearchPort(failed, receipts=self.receipts)
        self.write()
        result = port.discover("linkedin", self.target)
        self.assertFalse(result.complete)
        self.assertNotIn("synthetic", repr(result))


if __name__ == "__main__":
    unittest.main()
