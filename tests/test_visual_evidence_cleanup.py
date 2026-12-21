"""Retention boundary, interrupted capture and malicious path regression tests."""
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ats_automation.search.visual_evidence import EvidenceRun, atomic_json
from scripts.cleanup_visual_evidence import cleanup


class VisualCleanupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.now = datetime(2026, 12, 21, tzinfo=timezone.utc)
        self.run = EvidenceRun(self.root, "run-one", "plan-one", "test-ref")

    def media(self, name, created):
        path = self.run.directory / "screenshots" / f"{name}.png"
        path.write_bytes(b"fixture")
        self.run.register(path, "Fixture", name, "PASS", created_at=created)
        return path

    def test_exact_boundary_and_mixed_gallery(self):
        old = self.media("old", self.now - timedelta(hours=24))
        young = self.media("young", self.now - timedelta(hours=24, seconds=-1))
        unregistered = old.with_name("unregistered.png")
        unregistered.write_bytes(b"keep")
        index = self.run.finalize()
        self.assertEqual(cleanup(self.root, now=self.now)["expired"], 1)
        self.assertFalse(old.exists())
        self.assertTrue(young.exists())
        self.assertTrue(unregistered.exists())
        self.assertIn("Capture unavailable: expired", index.read_text(encoding="utf-8"))
        self.assertEqual(cleanup(self.root, now=self.now)["expired"], 0)
        self.assertEqual(cleanup(self.root, now=self.now + timedelta(seconds=1))["expired"], 1)
        self.assertFalse(index.exists())
        self.assertTrue(self.run.manifest.exists())
        self.assertTrue(unregistered.exists())

    def test_active_recording_is_preserved(self):
        path = self.media("active", self.now - timedelta(days=2))
        self.assertEqual(cleanup(self.root, now=self.now)["expired"], 0)
        self.assertTrue(path.exists())

    def test_malformed_path_and_changed_media(self):
        media = self.media("malformed", self.now - timedelta(days=2))
        self.run.finalize()
        payload = json.loads(self.run.manifest.read_text(encoding="utf-8"))
        payload["captures"][0]["path"] = "../outside.png"
        atomic_json(self.run.manifest, payload)
        self.assertTrue(cleanup(self.root, now=self.now)["issues"])
        self.assertTrue(media.exists())
        payload["captures"][0]["path"] = "run-one/screenshots/malformed.png"
        atomic_json(self.run.manifest, payload)
        media.write_bytes(b"changed")
        self.assertTrue(cleanup(self.root, now=self.now)["issues"])
        self.assertTrue(media.exists())

    def test_already_missing_reconciles(self):
        media = self.media("missing", self.now - timedelta(days=2))
        self.run.finalize()
        media.unlink()
        self.assertEqual(cleanup(self.root, now=self.now)["expired"], 1)
        payload = json.loads(self.run.manifest.read_text(encoding="utf-8"))
        self.assertEqual(payload["captures"][0]["deletion_reason"], "already_missing")
