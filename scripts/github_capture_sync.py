#!/usr/bin/env python3
"""Fail-closed GitHub synchronization for post-application CSV capture."""

from __future__ import annotations

import json
import re
import os
import subprocess
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path


class GitHubSyncError(RuntimeError):
    """Raised when an automatic capture sync cannot be proven safe and complete."""


@dataclass(frozen=True)
class GitHubCaptureSynchronizer:
    root: Path
    remote: str
    branch: str
    expected_remote_url: str
    commit_message_prefix: str
    allowed_paths: frozenset[str]

    @classmethod
    def from_contract(cls, root: Path) -> "GitHubCaptureSynchronizer":
        root = root.resolve()
        payload = json.loads(
            (root / "config/post_application_capture_contract.json").read_text(
                encoding="utf-8"
            )
        )
        config = payload.get("github_sync", {})
        if config.get("enabled") is not True:
            raise GitHubSyncError("github_sync_disabled")
        required = {
            "remote",
            "branch",
            "expected_remote_url",
            "commit_message_prefix",
            "allowed_paths",
        }
        if not required.issubset(config):
            raise GitHubSyncError("github_sync_configuration_incomplete")
        allowed = frozenset(cls._normalize_path(value) for value in config["allowed_paths"])
        if not allowed:
            raise GitHubSyncError("github_sync_allowlist_empty")
        branch = str(config["branch"])
        if branch == "current":
            result = subprocess.run(["git", "branch", "--show-current"], cwd=root,
                                    capture_output=True, text=True, check=True, env=dict(os.environ))
            branch = result.stdout.strip()
            if not branch:
                raise GitHubSyncError("github_sync_detached_head")
        return cls(
            root=root,
            remote=str(config["remote"]),
            branch=branch,
            expected_remote_url=str(config["expected_remote_url"]),
            commit_message_prefix=str(config["commit_message_prefix"]),
            allowed_paths=allowed,
        )

    @staticmethod
    def _normalize_path(value: object) -> str:
        path = str(value).replace("\\", "/").strip()
        if (not path or path.startswith("/") or ".." in Path(path).parts
                or re.match(r"^[A-Za-z]:", path)):
            raise GitHubSyncError("github_sync_path_outside_repository")
        return path

    def _run(self, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
        result = subprocess.run(
            ["git", *args],
            cwd=self.root,
            env=dict(os.environ),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if check and result.returncode != 0:
            raise GitHubSyncError("github_sync_git_command_failed")
        return result

    def _output(self, *args: str) -> str:
        return self._run(*args).stdout.strip()

    def _changed_paths(self) -> set[str]:
        paths: set[str] = set()
        for arguments in (
            ("diff", "--name-only"),
            ("diff", "--cached", "--name-only"),
            ("ls-files", "--others", "--exclude-standard"),
        ):
            for value in self._output(*arguments).splitlines():
                if value.strip():
                    paths.add(self._normalize_path(value))
        return paths

    def _is_ancestor(self, ancestor: str, descendant: str) -> bool:
        result = self._run("merge-base", "--is-ancestor", ancestor, descendant, check=False)
        if result.returncode not in (0, 1):
            raise GitHubSyncError("github_sync_history_check_failed")
        return result.returncode == 0

    def _fetch(self) -> None:
        self._run("fetch", "--no-tags", self.remote, self.branch)

    @contextmanager
    def isolated_checkout(self):
        """Capture from committed sources without touching unrelated local edits."""
        if self._output("remote", "get-url", self.remote) != self.expected_remote_url:
            raise GitHubSyncError("github_sync_remote_mismatch")
        with tempfile.TemporaryDirectory(prefix="application-capture-") as directory:
            checkout = Path(directory) / "repo"
            self._run("clone", "--quiet", "--no-hardlinks", "--branch", self.branch,
                      str(self.root), str(checkout))
            isolated = GitHubCaptureSynchronizer(
                checkout, self.remote, self.branch, self.expected_remote_url,
                self.commit_message_prefix, self.allowed_paths,
            )
            isolated._run("remote", "set-url", self.remote, self.expected_remote_url)
            for key in ("user.name", "user.email"):
                value = self._output("config", key)
                if not value:
                    raise GitHubSyncError("github_sync_author_unconfigured")
                isolated._run("config", key, value)
            yield checkout
        # Refresh the caller only when no user edit would be touched.
        if not self._changed_paths():
            self._fetch()
            remote_ref = f"{self.remote}/{self.branch}"
            if self._is_ancestor(self._output("rev-parse", "HEAD"), remote_ref):
                self._run("merge", "--ff-only", remote_ref)

    def _push_and_verify(self) -> str:
        self._run("push", self.remote, f"HEAD:{self.branch}")
        self._fetch()
        head = self._output("rev-parse", "HEAD")
        remote_head = self._output("rev-parse", f"{self.remote}/{self.branch}")
        if head != remote_head:
            raise GitHubSyncError("github_sync_remote_verification_failed")
        return head

    def _recover_pending_automatic_commits(self, remote_ref: str) -> None:
        subjects = self._output("log", "--format=%s", f"{remote_ref}..HEAD").splitlines()
        if not subjects or any(
            not subject.startswith(self.commit_message_prefix) for subject in subjects
        ):
            raise GitHubSyncError("github_sync_unreviewed_local_commits")
        changed = {
            self._normalize_path(path)
            for path in self._output("diff", "--name-only", f"{remote_ref}..HEAD").splitlines()
            if path.strip()
        }
        if not changed or not changed.issubset(self.allowed_paths):
            raise GitHubSyncError("github_sync_pending_commit_outside_allowlist")
        self._push_and_verify()

    def preflight(self) -> None:
        if self._output("rev-parse", "--is-inside-work-tree") != "true":
            raise GitHubSyncError("github_sync_not_a_repository")
        if self._output("branch", "--show-current") != self.branch:
            raise GitHubSyncError("github_sync_wrong_branch")
        if self._output("remote", "get-url", self.remote) != self.expected_remote_url:
            raise GitHubSyncError("github_sync_remote_mismatch")
        if self._changed_paths():
            raise GitHubSyncError("github_sync_worktree_not_clean")

        self._fetch()
        remote_ref = f"{self.remote}/{self.branch}"
        head = self._output("rev-parse", "HEAD")
        remote_head = self._output("rev-parse", remote_ref)
        if head == remote_head:
            return
        if self._is_ancestor(head, remote_head):
            self._run("merge", "--ff-only", remote_ref)
            return
        if self._is_ancestor(remote_head, head):
            self._recover_pending_automatic_commits(remote_ref)
            return
        raise GitHubSyncError("github_sync_history_diverged")

    def commit_and_push(self, paths: list[str], *, application_id: str) -> dict[str, str]:
        requested = {self._normalize_path(path) for path in paths}
        if not requested or not requested.issubset(self.allowed_paths):
            raise GitHubSyncError("github_sync_requested_path_outside_allowlist")
        changed = self._changed_paths()
        if not changed.issubset(requested):
            raise GitHubSyncError("github_sync_unexpected_worktree_change")

        if changed:
            self._run("add", "--", *sorted(requested))
        staged = {
            self._normalize_path(path)
            for path in self._output("diff", "--cached", "--name-only").splitlines()
            if path.strip()
        }
        if not staged.issubset(requested):
            raise GitHubSyncError("github_sync_unexpected_staged_change")
        if staged:
            safe_application_id = "".join(
                character
                for character in application_id
                if character.isascii() and (character.isalnum() or character in "-_")
            )
            if not safe_application_id:
                raise GitHubSyncError("github_sync_invalid_application_id")
            self._run(
                "commit",
                "-m",
                f"{self.commit_message_prefix} {safe_application_id}",
            )
            commit_sha = self._push_and_verify()
        else:
            self._fetch()
            commit_sha = self._output("rev-parse", "HEAD")
            if commit_sha != self._output("rev-parse", f"{self.remote}/{self.branch}"):
                raise GitHubSyncError("github_sync_remote_verification_failed")

        return {
            "github_sync_status": "complete",
            "github_commit_sha": commit_sha,
            "github_branch": self.branch,
        }
