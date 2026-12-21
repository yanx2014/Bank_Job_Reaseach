from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.github_capture_sync import GitHubCaptureSynchronizer, GitHubSyncError


class GitHubCaptureSynchronizerTests(unittest.TestCase):
    def test_paths_cannot_escape_repository(self):
        for path in ("data/../../private.csv", "C:/private.csv", "/private.csv", "../private.csv"):
            with self.assertRaises(GitHubSyncError):
                GitHubCaptureSynchronizer._normalize_path(path)

    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        base = Path(self.directory.name)
        self.remote = base / "remote.git"
        self.root = base / "work"
        self._git(base, "init", "--bare", str(self.remote))
        self.root.mkdir()
        self._git(self.root, "init", "-b", "main")
        self._git(self.root, "config", "user.name", "Capture Test")
        self._git(self.root, "config", "user.email", "capture@example.invalid")
        self._git(self.root, "remote", "add", "origin", str(self.remote))
        (self.root / "config").mkdir()
        (self.root / "data/job_tracking").mkdir(parents=True)
        (self.root / "data/job_tracking/applications.csv").write_text(
            "application_id,status\n", encoding="utf-8"
        )
        self._write_contract()
        self._git(self.root, "add", ".")
        self._git(self.root, "commit", "-m", "initial")
        self._git(self.root, "push", "-u", "origin", "main")

    def tearDown(self) -> None:
        self.directory.cleanup()

    @staticmethod
    def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *args], cwd=root, check=True, capture_output=True, text=True, env=dict(os.environ)
        )

    def _write_contract(self) -> None:
        payload = {
            "github_sync": {
                "enabled": True,
                "remote": "origin",
                "branch": "main",
                "expected_remote_url": str(self.remote),
                "commit_message_prefix": "chore(tracking): capture",
                "allowed_paths": ["data/job_tracking/applications.csv"],
            }
        }
        (self.root / "config/post_application_capture_contract.json").write_text(
            json.dumps(payload), encoding="utf-8"
        )

    def test_allowed_capture_is_committed_pushed_and_verified(self) -> None:
        synchronizer = GitHubCaptureSynchronizer.from_contract(self.root)
        synchronizer.preflight()
        path = self.root / "data/job_tracking/applications.csv"
        path.write_text("application_id,status\napplication-1,SUBMITTED\n", encoding="utf-8")

        result = synchronizer.commit_and_push(
            ["data/job_tracking/applications.csv"], application_id="application-1"
        )

        local_sha = self._git(self.root, "rev-parse", "HEAD").stdout.strip()
        remote_sha = self._git(
            self.root, "rev-parse", "origin/main"
        ).stdout.strip()
        self.assertEqual(result["github_sync_status"], "complete")
        self.assertEqual(result["github_commit_sha"], local_sha)
        self.assertEqual(local_sha, remote_sha)

    def test_unrelated_change_is_rejected_without_commit(self) -> None:
        synchronizer = GitHubCaptureSynchronizer.from_contract(self.root)
        synchronizer.preflight()
        before = self._git(self.root, "rev-parse", "HEAD").stdout.strip()
        (self.root / "unexpected.txt").write_text("do not commit", encoding="utf-8")

        with self.assertRaisesRegex(GitHubSyncError, "unexpected_worktree_change"):
            synchronizer.commit_and_push(
                ["data/job_tracking/applications.csv"], application_id="application-1"
            )

        self.assertEqual(before, self._git(self.root, "rev-parse", "HEAD").stdout.strip())

    def test_preflight_recovers_a_pending_automatic_commit(self) -> None:
        path = self.root / "data/job_tracking/applications.csv"
        path.write_text("application_id,status\napplication-1,SUBMITTED\n", encoding="utf-8")
        self._git(self.root, "add", "--", "data/job_tracking/applications.csv")
        self._git(
            self.root,
            "commit",
            "-m",
            "chore(tracking): capture application-1",
        )
        pending_sha = self._git(self.root, "rev-parse", "HEAD").stdout.strip()

        GitHubCaptureSynchronizer.from_contract(self.root).preflight()

        self.assertEqual(
            pending_sha,
            self._git(self.root, "rev-parse", "origin/main").stdout.strip(),
        )

    def test_second_sync_without_changes_is_idempotent(self) -> None:
        synchronizer = GitHubCaptureSynchronizer.from_contract(self.root)
        synchronizer.preflight()
        before = self._git(self.root, "rev-parse", "HEAD").stdout.strip()

        result = synchronizer.commit_and_push(
            ["data/job_tracking/applications.csv"], application_id="application-1"
        )

        self.assertEqual(before, result["github_commit_sha"])
        self.assertEqual(before, self._git(self.root, "rev-parse", "HEAD").stdout.strip())


if __name__ == "__main__":
    unittest.main()
