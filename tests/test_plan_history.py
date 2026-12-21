"""Approval revision, Git traceability and private artifact isolation checks."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts import plan_history


class PlanHistoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        subprocess.check_call(["git", "init", "-q", str(self.repo)], env=dict(os.environ))
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "user.name", "Fixture")
        (self.repo / "sample.txt").write_text("before", encoding="utf-8")
        self.git("add", "sample.txt")
        self.git("commit", "-qm", "base")
        self.baseline = self.git("rev-parse", "HEAD")
        self.plan_id = "2026-12-20-fixture-plan-123"
        self.plan = plan_history.plan_path(self.repo, self.plan_id)
        self.plan.mkdir(parents=True)
        self.draft = self.plan / f"PLAN_{self.plan_id}.md"
        self.draft.write_text("fixture private plan", encoding="utf-8")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args],
                                       encoding="utf-8", env=dict(os.environ)).strip()

    def test_explicit_freeze_and_revision(self):
        with self.assertRaises(ValueError):
            plan_history.capture(self.repo, self.plan_id, title="Fixture",
                                 approval="", baseline=self.baseline)
        result = plan_history.capture(self.repo, self.plan_id, title="Fixture",
                                      approval="Approved fixture", baseline=self.baseline)
        self.assertEqual(result, plan_history.capture(
            self.repo, self.plan_id, title="Fixture", approval="Approved fixture",
            baseline=self.baseline))
        self.draft.write_text("amended", encoding="utf-8")
        with self.assertRaises(ValueError):
            plan_history.capture(self.repo, self.plan_id, title="Fixture",
                                 approval="Approved fixture", baseline=self.baseline)
        self.assertEqual(len(plan_history.capture(
            self.repo, self.plan_id, title="Fixture", approval="Approved amendment",
            baseline=self.baseline, revision=2)["revisions"]), 2)

    def test_manifest_rename_and_private_isolation(self):
        plan_history.capture(self.repo, self.plan_id, title="Fixture",
                             approval="Approved fixture", baseline=self.baseline)
        self.git("mv", "sample.txt", "renamed.txt")
        self.git("commit", "-qm", "rename")
        ref = self.git("rev-parse", "HEAD")
        evidence = self.plan / "qa.md"
        evidence.write_text("Private result", encoding="utf-8")
        result = plan_history.complete(
            self.repo, self.plan_id, ref=ref, state="PARTIAL", acceptance=evidence,
            extra=[{"path": "runtime/private/fixture-personal-secret.json",
                    "type": "runtime", "operation": "created"}])
        self.assertTrue(any(x.get("operation") == "renamed" for x in result["artifacts"]))
        self.assertNotIn("fixture-personal-secret", str(result))
        self.assertEqual(plan_history.list_plans(self.repo, "Fixture")[0]["status"], "PARTIAL")
