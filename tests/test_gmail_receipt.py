"""Fixture tests for the URL-only Gmail alert bridge."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest

from ats_automation.search.adapters.gmail_alerts import GmailReceiptConnector
from ats_automation.search.discovery import adapter_for
from ats_automation.search.health import Response


NOW = datetime(2026, 12, 21, 12, tzinfo=timezone.utc)
URL = "https://job-boards.greenhouse.io/example/jobs/42"
ROW = {"canonical_url": URL, "source_job_id": "42", "title": "Engineer", "company": "Example",
       "alert_reference": "a" * 64, "market": "US"}


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "gmail_alert_receipt.json"

    def tearDown(self):
        self.temp.cleanup()

    def receipt(self, **updates):
        value = {"version": 1, "captured_at": NOW.isoformat(), "window_days": 30,
                 "pages": 2, "complete": True, "unresolved_count": 0, "listings": [ROW]}
        value.update(updates)
        self.path.write_text(json.dumps(value), encoding="utf-8")
        return GmailReceiptConnector(self.path, now=lambda: NOW)

    def test_receipt_routes_greenhouse_direct_detail(self):
        class Transport:
            def get(self, url, *, allowed_hosts):
                if url != "https://boards-api.greenhouse.io/v1/boards/example/jobs/42?pay_transparency=true":
                    raise AssertionError("Unexpected request")
                data = {"id": 42, "absolute_url": URL, "content": "<p>Python and SQL</p>"}
                return Response(200, url, json.dumps(data), {})
        adapter = adapter_for("gmail_alerts", connector=self.receipt(), transport=Transport())
        result = adapter.discover({"market": "US"})
        self.assertTrue(result.complete)
        self.assertEqual(len(result.listings), 1)
        self.assertEqual(result.listings[0]["provider_tenant"], "example")
        self.assertEqual(result.listings[0]["source"], "gmail_alerts")
        self.assertTrue(adapter.detail(result.listings[0])["complete"])
        self.assertEqual(adapter.detail(result.listings[0])["text"], "Python and SQL")

    def test_canonical_tracking_and_private_fields_rejected(self):
        bad = [
            dict(ROW, canonical_url="https://click.example.com/jobs/42"),
            dict(ROW, canonical_url=URL + "?person=private"),
            dict(ROW, source_job_id="99"),
            dict(ROW, mail_body="private message"),
            dict(ROW, alert_reference="email@example.com"),
            dict(ROW, canonical_url="https://127.0.0.1/jobs/42"),
        ]
        connector = self.receipt(listings=[ROW, *bad])
        result = connector.discover_alerts({"market": "US"})
        self.assertFalse(result.complete)
        self.assertEqual(result.reason, "gmail_receipt_partial:6_unresolved")
        self.assertEqual(len(result.listings), 1)

    def test_stale_future_wrong_window_and_partial_coverage(self):
        for captured in (NOW - timedelta(hours=24), NOW + timedelta(seconds=1)):
            connector = self.receipt(captured_at=captured.isoformat())
            self.assertFalse(connector.discover_alerts({}).complete)
        self.assertFalse(self.receipt(window_days=14).discover_alerts({}).complete)
        result = self.receipt(unresolved_count=1).discover_alerts({})
        self.assertFalse(result.complete)
        self.assertEqual(len(result.listings), 1)

    def test_market_filter_and_duplicate_identity(self):
        connector = self.receipt(listings=[ROW, ROW])
        self.assertEqual(len(connector.discover_alerts({"market": "US"}).listings), 1)
        self.assertEqual(len(connector.discover_alerts({"market": "FR"}).listings), 0)

    def test_missing_receipt(self):
        self.assertFalse(GmailReceiptConnector(self.path).discover_alerts({}).complete)
