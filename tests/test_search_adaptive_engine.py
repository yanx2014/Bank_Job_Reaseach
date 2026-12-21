from __future__ import annotations

import asyncio
import json
import shutil
import tempfile
import threading
import time
import unittest
from pathlib import Path
from types import SimpleNamespace

from ats_automation.search.engine import Engine
from test_search_e2e import ROOT, TEXT, facts, listing


class AdaptiveEngineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in ("config/eligibility_policy.json", "config/search_elimination_rules.json",
                     "recherche_emploi/config/job_search_keywords.json"):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, path)
        for name in ("data/job_tracking/job_offers.csv", "data/job_tracking/applications.csv",
                     "data/job_application_registry.csv"):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text((ROOT / name).read_text(encoding="utf-8-sig").splitlines()[0] + "\n",
                            encoding="utf-8")

    def test_adaptive_workers_recover_and_preserve_scope_order(self):
        lock = threading.Lock()
        stats = {"active": 0, "peak": 0, "markets": []}
        sessions = []
        def work():
            with lock:
                stats["active"] += 1
                stats["peak"] = max(stats["peak"], stats["active"])
            time.sleep(0.005)
            with lock:
                stats["active"] -= 1
        class Adapter:
            def discover(self, target):
                work()
                with lock:
                    stats["markets"].append(target["market"])
                if target["id"] == "0":
                    return SimpleNamespace(listings=[], complete=False, reason="HTTP 429", pages=0)
                offset = 100 * int(target["id"])
                return SimpleNamespace(listings=[listing(offset + i) for i in range(12)],
                                       complete=True, reason="exhausted", pages=2)
            def detail(self, item):
                work()
                return {"complete":True, "url":item["canonical_url"], "text":TEXT, "metadata":{}}
        class Analyst:
            def __init__(self):
                self.lock = threading.Lock()
                sessions.append(self)
            def analyze(self, item, snapshot, handoff):
                self.assert_isolated()
                try:
                    work()
                    return facts()
                finally:
                    self.lock.release()
            def assert_isolated(self):
                if not self.lock.acquire(blocking=False):
                    raise AssertionError("Analyst session used concurrently")
        engine = Engine(self.root, lambda _: Adapter(), Analyst, workers=3, max_workers=5)
        targets = [{"id":str(i),"provider":"company_site","market":"US" if i < 5 else "GB"}
                   for i in range(6)]
        async def run():
            return await asyncio.wait_for(engine.execute(targets), timeout=30)
        run_id = asyncio.run(run())
        events = [json.loads(e["detail"]) for e in engine.store.events(run_id)
                  if e["event"] == "concurrency_adjustment"]
        self.assertTrue(any(event["reason"] == "transient_failure" and event["limit"] == 1 for event in events))
        self.assertTrue(any(event["reason"] == "sustained_success" and event["limit"] >= 2 for event in events))
        self.assertLessEqual(stats["peak"], 5)
        self.assertEqual(stats["markets"][-1], "GB")
        self.assertEqual(len(engine.store.results(run_id)), 60)
        self.assertEqual(engine.store.tasks(run_id)[0]["state"], "partial")
        self.assertTrue(all(task["state"] == "complete" for task in engine.store.tasks(run_id)[1:]))
        self.assertGreaterEqual(len(sessions), 5)

    def test_default_and_explicit_limits(self):
        self.assertEqual(Engine(self.root, None, None).max_workers, 6)
        self.assertEqual(Engine(self.root, None, None, workers=1).max_workers, 1)
        with self.assertRaises(ValueError):
            Engine(self.root, None, None, workers=3, max_workers=2)


if __name__ == "__main__":
    unittest.main()
