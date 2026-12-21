"""Noninteractive fixture workflow exercises discovery, store, hook and worker rotation."""
from __future__ import annotations

import asyncio
import json
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path
from types import SimpleNamespace

from ats_automation.search.engine import Engine
from ats_automation.search.checklist import qualify
from ats_automation.search.identity import normalize_url
from ats_automation.search.catalog import row, write_catalog, load_catalog, revision, select_companies

ROOT = Path(__file__).resolve().parents[1]
TODAY = date.today().isoformat()
TEXT = f"""Apply now. Published {TODAY}. Software Engineer, full-time. Example Inc, US HQ.
Legal employer Example Inc. New York, NY, United States. On-site in United States.
0 years minimum. Annual base salary USD 120000. Python and SQL. English.
Visa sponsorship available."""


def facts(**changes):
    record = dict(active=True, posting_date=TODAY, role_family="Software Engineer",
        contract_type="full_time", employer_headquarters_country="US",
        employer_global_employee_count=None, employer_employee_band="", legal_entity="Example Inc",
        city="New York", region="NY", market="US", work_arrangement="on_site", work_country="US",
        mandatory_experience_years=0, verified_relevant_experience_years=0,
        salary_disclosure="disclosed", salary_base_annual_max=120000, salary_currency="USD",
        salary_conversion_rate=None, salary_conversion_evidence=[], required_skills=["Python", "SQL"],
        language_requirements=[], indispensable_requirements=[], posting_language="en",
        sponsorship_available="available", fit=85,
        evidence={"active":"Apply now", "posting_date":TODAY, "role_family":"Software Engineer",
        "contract_type":"full-time", "employer_headquarters_country":"US HQ",
        "legal_entity":"Example Inc", "city":"New York", "market":"United States",
        "work_arrangement":"On-site", "work_country":"United States", "required_skills":"Python and SQL",
        "posting_language":"English", "mandatory_experience_years":"0 years minimum",
        "salary_base_annual_max":"Annual base salary USD 120000",
        "sponsorship_available":"Visa sponsorship available"})
    record.update(changes)
    return record


def listing(index=0):
    return {"source":"company_site", "source_job_id":str(index),
            "canonical_url":f"https://example.com/jobs/{index}",
            "title":"Software Engineer","company":"Example Inc","market":"US"}


class Adapter:
    def discover(self, target):
        return SimpleNamespace(listings=[listing(i) for i in range(12)] + [listing(0)],
                               complete=True, reason="fixture exhausted", pages=2)

    def detail(self, item):
        description = TEXT.replace("120000", "110000") if item["source_job_id"] == "1" else TEXT
        return {"url":item["canonical_url"], "complete":True, "text":description, "metadata":{}}


class Analyst:
    def analyze(self, item, snapshot, handoff):
        if item["source_job_id"] == "1":
            value = facts(salary_base_annual_max=110000)
            value["evidence"]["salary_base_annual_max"] = "Annual base salary USD 110000"
            return value
        if item["source_job_id"] == "2":
            value = facts()
            value.pop("posting_date")
            return value
        return facts()


class SearchE2E(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for name in ("config/eligibility_policy.json", "config/search_elimination_rules.json",
                     "recherche_emploi/config/job_search_keywords.json"):
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)
        for name in ("data/job_tracking/job_offers.csv", "data/job_tracking/applications.csv",
                     "data/job_application_registry.csv"):
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text((ROOT / name).read_text(encoding="utf-8-sig").splitlines()[0] + "\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_pipeline_rotation_and_cache(self):
        engine = Engine(self.root, lambda _: Adapter(), Analyst, workers=1)
        run = asyncio.run(engine.execute([{"provider":"company_site"}]))
        results = engine.store.results(run)
        self.assertEqual(len(results), 12)
        outcomes = [item["outcome"] for item in results]
        self.assertEqual(outcomes.count("ELIGIBLE_QUEUED"), 10)
        self.assertIn("REFUSED", outcomes)
        self.assertIn("NEEDS_REVIEW", outcomes)
        completed_events = [json.loads(e["detail"]) for e in engine.store.events(run) if e["event"] == "offer_completed"]
        self.assertTrue(any(event["analyst_used"] is False for event in completed_events))
        self.assertTrue(all(event["analyst_session"] is None for event in completed_events if not event["analyst_used"]))
        rotations = [event for event in engine.store.events(run) if event["event"] == "session_rotation"]
        self.assertEqual(len(rotations), 1)
        self.assertEqual(json.loads(rotations[0]["detail"])["count"], 10)
        run_two = asyncio.run(engine.execute([{"provider":"company_site"}]))
        self.assertEqual(len(engine.store.results(run_two)), 12)
        self.assertEqual(sum(event["event"] == "cached" for event in engine.store.events(run_two)), 11)

    def test_hook_missing_evidence_and_quota(self):
        snapshot = Adapter().detail(listing())
        for field in ("city", "salary_disclosure", "sponsorship_available"):
            f = facts()
            del f[field]
            self.assertEqual(qualify(self.root, listing(), snapshot, f)["outcome"], "NEEDS_REVIEW")
        self.assertEqual(qualify(self.root, listing(), snapshot, facts(),
            history=lambda *_: (2, False, False))["outcome"], "REFUSED")
        self.assertEqual(qualify(self.root, listing(), snapshot, facts(),
            history=lambda *_: (0, False, False))["outcome"], "ELIGIBLE_QUEUED")

    def test_catalog_pending_and_priority(self):
        path = self.root / "catalog.csv"
        entries = [row("a","A","https://example.com/a","company_site",
                       approval="approved",enabled="true",priority="2"),
                   row("b","B","https://example.com/b","company_site",
                       approval="approved",enabled="true",priority="1"),
                   row("c","C","https://example.com/c","company_site",priority="0")]
        write_catalog(path, entries, revision(path), approve_ids=("a", "b"))
        self.assertEqual([x["id"] for x in select_companies(load_catalog(path), count=1)], ["b"])
        self.assertEqual(len(select_companies(load_catalog(path), count=None)), 2)
        self.assertEqual(normalize_url("https://example.com/job?id=1&utm_source=x"),"https://example.com/job?id=1")
        path.write_text(path.read_text().replace("https://example.com/a", "https://example.com/changed"))
        self.assertEqual([x["id"] for x in select_companies(load_catalog(path), count=None)], ["b"])

    def test_run_lease_and_invalid_resume(self):
        engine = Engine(self.root, lambda _: Adapter(), Analyst, workers=1)
        run = engine.store.create_run({}, [{"provider": "company_site"}])
        engine.store.claim(run, "first")
        with self.assertRaises(RuntimeError):
            engine.store.claim(run, "second")
        engine.store.release(run, "first")
        engine.store.claim(run, "second")
        engine.store.release(run, "second")
        with self.assertRaises(ValueError):
            asyncio.run(engine.execute([], run_id="../escape"))



    def test_expired_runner_cannot_mutate(self):
        from ats_automation.search.store import SearchStore
        engine = Engine(self.root, lambda _: Adapter(), Analyst, workers=1)
        run = engine.store.create_run({}, [{"provider": "company_site"}])
        engine.store.claim(run, "first")
        engine.store.runner_id = (run, "first")
        takeover = SearchStore(engine.store.path)
        with takeover.transaction() as connection:
            connection.execute("UPDATE run_leases SET expires_at='2000-01-01T00:00:00+00:00' WHERE run_id=?", (run,))
        takeover.claim(run, "second")
        with self.assertRaises(RuntimeError):
            engine.store.finish(run, "complete")
        takeover.release(run, "second")

    def test_failed_analyst_attempt_is_visible_without_counting_rotation(self):
        class OneOffer(Adapter):
            def discover(self, target):
                return SimpleNamespace(listings=[listing()], complete=True, reason="fixture", pages=1)
        class FailingAnalyst:
            def analyze(self, *args):
                raise TimeoutError("simulated timeout")
        engine = Engine(self.root, lambda _: OneOffer(), FailingAnalyst, workers=1)
        run = asyncio.run(engine.execute([{"provider": "company_site"}]))
        event = next(json.loads(e["detail"]) for e in engine.store.events(run) if e["event"] == "offer_completed")
        self.assertTrue(event["analyst_used"])
        self.assertFalse(event["analyst_completed"])
        self.assertIsNone(event["analyst_session"])
        self.assertEqual(event["outcome"], "NEEDS_REVIEW")

    def test_partial_source_is_resumable(self):
        class Incomplete(Adapter):
            def detail(self, item):
                return {"complete": False, "text": "", "metadata": {}}
        engine = Engine(self.root, lambda _: Incomplete(), Analyst, workers=1)
        run = asyncio.run(engine.execute([{"provider": "company_site"}]))
        self.assertEqual(engine.store.tasks(run)[0]["state"], "partial")
        engine.adapter_factory = lambda _: Adapter()
        asyncio.run(engine.execute([], run_id=run))
        self.assertEqual(engine.store.tasks(run)[0]["state"], "complete")
        self.assertIn("ELIGIBLE_QUEUED", [row["outcome"] for row in engine.store.results(run)])

    def test_deferred_gmail_is_excluded_and_historical_resume_does_not_read(self):
        from ats_automation.search.cli import bootstrap, main
        directory = bootstrap(self.root)
        path = directory / "approved_job_boards.csv"
        rows = load_catalog(path)
        gmail = next(row for row in rows if row["provider"] == "gmail_alerts")
        self.assertEqual(gmail["enabled"], "false")
        # Even old approved/enabled catalogs cannot reactivate current deferred providers.
        gmail.update(approval="approved", enabled="true")
        self.assertNotIn("gmail_alerts", [row["provider"] for row in select_companies(rows, count=None)])
        with self.assertRaises(ValueError):
            main(["--root", str(self.root), "approve", "boards", gmail["id"]])
        called = []
        def factory(target):
            called.append(target["provider"])
            return Adapter()
        engine = Engine(self.root, factory, Analyst, workers=1)
        run = engine.store.create_run({}, [{"provider": "gmail_alerts", "market": "US"}])
        asyncio.run(engine.execute([], run_id=run))
        asyncio.run(engine.execute([], run_id=run))
        self.assertEqual(engine.store.tasks(run)[0]["state"], "deferred")
        self.assertEqual(called, [])

    def test_cli_approval_roundtrip(self):
        from ats_automation.search.cli import main
        main(["--root",str(self.root),"propose","companies","example","Example","https://example.com/careers"])
        path = self.root / "runtime/private/search/tracked_companies.csv"
        self.assertFalse(select_companies(load_catalog(path), count=None))
        main(["--root",str(self.root),"approve","companies","example"])
        self.assertEqual(len(select_companies(load_catalog(path), count=None)), 1)

if __name__ == "__main__":
    unittest.main()
