from datetime import date
from pathlib import Path
import unittest

from ats_automation.search.prefilter import prefilter, load_rules

ROOT = Path(__file__).resolve().parents[1]
TODAY = date(2026, 12, 21)
ASHBY_ID = "7e4c3f81-9471-415a-9a05-9b97b0a65d5d"
ASHBY_URL = "https://jobs.ashbyhq.com/thread-ai/" + ASHBY_ID
GH_URL = "https://job-boards.greenhouse.io/anthropic/jobs/4981828008"


class PublicationAgeTests(unittest.TestCase):
    def evaluate(self, source, metadata, *, complete=True, url=None, tenant=None, identifier=None):
        if source == "greenhouse":
            url, tenant, identifier = url or GH_URL, tenant or "anthropic", identifier or "4981828008"
        elif source == "ashby":
            url, tenant, identifier = url or ASHBY_URL, tenant or "thread-ai", identifier or ASHBY_ID
        else:
            url = url or "https://jobs.lever.co/other/123"
        listing = {"source": source, "provider_tenant": tenant, "source_job_id": identifier,
                   "canonical_url": url, "market": "US"}
        snapshot = {"text": "Job details", "complete": complete, "metadata": metadata, "url": url}
        return prefilter(listing, snapshot, load_rules(ROOT / "config/search_elimination_rules.json"), today=TODAY)

    def test_exact_age_and_source_metadata(self):
        for source, field in (("ashby", "publishedAt"), ("greenhouse", "first_published")):
            with self.subTest(source=source):
                result = self.evaluate(source, {field: "2026-11-20T12:00:00.123-04:00"})
                self.assertEqual(result["rule"], "publication_age")
                self.assertEqual(result["source_evidence"]["facts"]["publication_field"], field)
                self.assertEqual(result["source_evidence"]["facts"]["age"], 31)
                self.assertIsNone(self.evaluate(source, {field: "2026-11-21T12:00:00Z"}))
                self.assertIsNone(self.evaluate(source, {field: "2026-12-22T12:00:00Z"}))

    def test_invalid_ambiguous_and_contradictory_dates_fall_through(self):
        source = "greenhouse"
        for metadata in ({"first_published": "2026-11-20T99:99:99Z"},
                         {"first_published": "2026-11-20T12:00:00"},
                         {"first_published": "2026-11-31"},
                         {"first_published": "2026-11-20T23:59:00-05:00"},
                         {"first_published": "2026-11-20", "publication_date": "2026-12-20"},
                         {"first_published": "2026-11-20", "datePosted": "2026-12-20"},
                         {"first_published": "2026-11-20", "publication_date": "unknown"}):
            with self.subTest(metadata=metadata):
                self.assertIsNone(self.evaluate(source, metadata))
        self.assertIsNotNone(self.evaluate(source, {"first_published": "2026-11-20", "publication_date": "2026-11-20"}))

    def test_created_and_updated_are_never_publication(self):
        stale = "2025-01-01"
        self.assertIsNone(self.evaluate("lever", {"createdAt": 1641000000000, "updatedAt": stale}))
        self.assertIsNone(self.evaluate("lever", {"first_published": stale, "publishedAt": stale}))
        self.assertIsNone(self.evaluate("greenhouse", {"updated_at": stale, "publishedAt": stale}))
        self.assertIsNone(self.evaluate("ashby", {"updatedAt": stale, "first_published": stale}))
        self.assertIsNotNone(self.evaluate("greenhouse", {"first_published": stale, "updated_at": "2026-12-20"}))
        self.assertIsNotNone(self.evaluate("lever", {"publication_date": stale}))

    def test_exact_provider_identity_and_snapshot_completeness(self):
        stale = {"publishedAt": "2025-01-01"}
        self.assertIsNone(self.evaluate("ashby", stale, complete=False))
        self.assertIsNone(self.evaluate("ashby", stale, tenant="other"))
        self.assertIsNone(self.evaluate("ashby", stale, identifier="other"))
        self.assertIsNone(self.evaluate("ashby", stale, url=ASHBY_URL.replace("jobs.ashbyhq.com", "other.test")))
        self.assertIsNone(self.evaluate("greenhouse", {"first_published": "2025-01-01"}, identifier="111"))


if __name__ == "__main__":
    unittest.main()
