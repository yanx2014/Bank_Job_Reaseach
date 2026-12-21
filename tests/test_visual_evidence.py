"""Integration checks for actual fixture screenshot and video registration."""
import json
import tempfile
import unittest
from pathlib import Path

from ats_automation.search.visual_evidence import EvidenceRun


class VisualEvidenceTests(unittest.TestCase):
    def test_gallery_and_registration(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = EvidenceRun(Path(tmp), "run-one", "plan-one", "fixture-commit")
            path = run.directory / "screenshots" / "test.png"
            path.write_bytes(b"fixture")
            run.register(path, "Catalog <fixture>", "T1", "PASS")
            video = run.video_path()
            video.write_bytes(b"video-fixture")
            run.register_video(video, "Workflow", "T2", "PASS")
            gallery = run.finalize()
            self.assertIn("&lt;fixture&gt;", gallery.read_text(encoding="utf-8"))
            self.assertIn('<video controls', gallery.read_text(encoding="utf-8"))
            manifest = json.loads(run.manifest.read_text(encoding="utf-8"))
            self.assertTrue(manifest["finalized"])
            self.assertEqual(len(manifest["captures"]), 2)
            with self.assertRaises(ValueError):
                run.register(path, "Duplicate", "T1", "PASS")

    def test_capture_path_is_scoped(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = EvidenceRun(Path(tmp), "run-one", "plan-one", "fixture-commit")
            with self.assertRaises(ValueError):
                run.video_path("../escape")
