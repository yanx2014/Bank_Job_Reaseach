"""Capture actual browser verification media and retain auditable expiry metadata."""

from __future__ import annotations

import hashlib
import html
import json
import os
import re
import stat
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path, PurePosixPath
from typing import Any, Iterator

UTC = timezone.utc
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}\Z")
MEDIA = {".png": "screenshot", ".jpg": "screenshot", ".jpeg": "screenshot",
         ".webm": "video", ".mp4": "video"}
TTL = timedelta(hours=24)


def valid_id(value: str) -> str:
    """Validate path components used as identifiers."""
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError("Invalid artifact identifier")
    return value


def utc(value: str) -> datetime:
    """Parse timezone-aware capture timestamps; naive timestamps are invalid."""
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        raise ValueError("Timestamp must be timezone aware")
    return stamp.astimezone(UTC)


def timestamp(value: datetime) -> str:
    if value.tzinfo is None:
        raise ValueError("Timestamp must be timezone aware")
    return value.astimezone(UTC).isoformat()


def sha256(path: Path) -> str:
    """Hash a file without loading whole videos into memory."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def safe_path(root: Path, relative: str) -> Path:
    """Reject absolute, traversal, symlink, junction and reparse-point paths."""
    if "\\" in relative or ":" in relative:
        raise ValueError("Invalid relative path")
    path = PurePosixPath(relative)
    if path.is_absolute() or not path.parts or ".." in path.parts:
        raise ValueError("Invalid relative path")
    candidate = root
    # Inspect the root and every ancestor rather than trusting resolve() alone.
    for part in (root, *root.parents):
        if part.exists() and _is_link(part):
            raise ValueError("Reparse point in root")
    for item in path.parts:
        candidate = candidate / item
        if _is_link(candidate):
            raise ValueError("Reparse point in artifact path")
    if not candidate.resolve().is_relative_to(root.resolve()):
        raise ValueError("Path outside authorized root")
    return candidate


def _is_link(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 0x400)


@contextmanager
def file_lock(path: Path) -> Iterator[None]:
    """Cross-process advisory lock, automatically released after process exit."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as stream:
        if os.name == "nt":
            import msvcrt

            stream.seek(0, os.SEEK_END)
            if stream.tell() == 0:
                stream.write(b"\0")
                stream.flush()
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(stream, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(stream, fcntl.LOCK_UN)


def atomic_json(path: Path, payload: dict[str, Any]) -> None:
    atomic_text(path, json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def atomic_text(path: Path, content: str) -> None:
    """Publish a complete file atomically within the same filesystem."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        with temporary.open("x", encoding="utf-8") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def visual_root(repo: Path) -> Path:
    return safe_path(repo.absolute(), "runtime/private/verification/visual")


def history_root(repo: Path) -> Path:
    return safe_path(repo.absolute(), "runtime/private/plan_history")


def gallery(payload: dict[str, Any]) -> str:
    """Render a self-contained, offline index without exposing private report text."""
    escape = html.escape
    rows = []
    for item in sorted(payload["captures"], key=lambda x: (x["scenario"], x["created_at"])):
        label = " | ".join(escape(str(item[key])) for key in
                           ("scenario", "test_id", "outcome", "created_at"))
        if item["status"] != "available":
            media = f"<p>Capture unavailable: {escape(item['status'])}</p>"
        else:
            relative = PurePosixPath(item["path"])
            path = escape("/".join(relative.parts[1:]), quote=True)
            media = (f'<video controls preload="metadata" src="{path}"></video>'
                     if item["kind"] == "video"
                     else f'<a href="{path}"><img loading="lazy" src="{path}" alt="{label}"></a>')
        rows.append(f"<article><h2>{label}</h2><p>{escape(item['coverage'])}</p>{media}</article>")
    heading = escape(payload["run_id"])
    commit = escape(payload["commit"])
    plan = escape(payload["plan_id"], quote=True)
    return (
        "<!doctype html><html lang='en'><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>Verification {heading}</title><style>"
        "body{font:16px system-ui;margin:2rem;color:#17233b;background:#f7f8fb}"
        "article{background:white;border:1px solid #dfe4ea;border-radius:8px;padding:1rem;margin:1rem 0}"
        "img,video{max-width:100%;max-height:720px}h2{font-size:1rem}"
        "</style>"
        f"<h1>Verification run {heading}</h1><p>Tested revision: {commit}</p>"
        f'<p><a href="../../../plan_history/{plan}/acceptance.md">Permanent acceptance report</a></p>'
        + "".join(rows) + "</html>"
    )


class EvidenceRun:
    """Register screenshots and closed recordings for a unique verification run.

    Use a sanitized fixture/browser context. The caller owns test assertions and
    secret-free capture content; this class does not infer a test outcome.
    An unfinalized run is excluded from automatic cleanup.
    """

    def __init__(self, repo: Path, run_id: str, plan_id: str, commit: str,
                 *, coverage: str = "fixture"):
        self.repo = repo.absolute()
        self.run_id = valid_id(run_id)
        self.plan_id = valid_id(plan_id)
        if coverage not in {"fixture", "live", "mock"}:
            raise ValueError("Invalid coverage classification")
        self.coverage = coverage
        self.root = visual_root(repo)
        self.directory = safe_path(self.root, self.run_id)
        self.manifest = safe_path(history_root(repo),
                                  f"{self.plan_id}/visual-evidence-{self.run_id}.json")
        self.lock = safe_path(self.root, ".cleanup.lock")
        with file_lock(self.lock):
            if self.manifest.exists():
                raise FileExistsError("Evidence run already exists")
            self.directory.mkdir(parents=True, exist_ok=False)
            (self.directory / "screenshots").mkdir()
            (self.directory / "videos").mkdir()
            self.payload: dict[str, Any] = {
                "schema_version": 1, "plan_id": self.plan_id, "run_id": self.run_id,
                "commit": commit, "finalized": False, "captures": [], "audit": [],
            }
            atomic_json(self.manifest, self.payload)

    def capture_screenshot(self, page: Any, scenario: str, test_id: str,
                           outcome: str, name: str) -> Path:
        """Capture a real Playwright page; only successful captures are registered."""
        path = self.directory / "screenshots" / f"{valid_id(name)}.png"
        started = datetime.now(UTC)
        page.screenshot(path=str(path), full_page=True)
        return self.register(path, scenario, test_id, outcome, created_at=started)

    def video_path(self, name: str = "recording") -> Path:
        """Return a destination under videos for Playwright video.save_as()."""
        return self.directory / "videos" / f"{valid_id(name)}.webm"

    def register_video(self, path: Path, scenario: str, test_id: str,
                       outcome: str, *, created_at: datetime | None = None) -> Path:
        """Register a finalized browser recording saved under the run's videos directory."""
        if path.suffix.lower() not in {".webm", ".mp4"}:
            raise ValueError("Not a supported video")
        return self.register(path, scenario, test_id, outcome, created_at=created_at)

    def register(self, path: Path, scenario: str, test_id: str, outcome: str,
                 *, created_at: datetime | None = None) -> Path:
        """Register an existing actual media file and persist its content hash."""
        relative = path.absolute().relative_to(self.root.absolute()).as_posix()
        candidate = safe_path(self.root, relative)
        kind = MEDIA.get(candidate.suffix.lower())
        expected = "screenshots" if kind == "screenshot" else "videos"
        parts = PurePosixPath(relative).parts
        if (kind is None or len(parts) != 3 or parts[:2] != (self.run_id, expected)
                or not candidate.is_file() or candidate.stat().st_size == 0):
            raise ValueError("Invalid evidence media")
        created = created_at or datetime.now(UTC)
        with file_lock(self.lock):
            if self.payload["finalized"]:
                raise ValueError("Evidence run finalized")
            if any(item["path"] == relative for item in self.payload["captures"]):
                raise ValueError("Evidence path already registered")
            self.payload["captures"].append({
                "capture_id": uuid.uuid4().hex, "path": relative, "kind": kind,
                "scenario": scenario, "test_id": test_id, "outcome": outcome,
                "coverage": self.coverage, "created_at": timestamp(created),
                "expires_at": timestamp(created + TTL), "sha256": sha256(candidate),
                "status": "available",
            })
            atomic_json(self.manifest, self.payload)
        return candidate

    def finalize(self) -> Path:
        """Finalize the immutable capture set and generate the view."""
        with file_lock(self.lock):
            if self.payload["finalized"]:
                return self.directory / "index.html"
            if not self.payload["captures"]:
                raise ValueError("Cannot finalize an empty evidence run")
            index = self.directory / "index.html"
            presentation = self.directory / "presentation.json"
            atomic_text(index, gallery(self.payload))
            atomic_json(presentation, {"run_id": self.run_id, "captures": self.payload["captures"]})
            self.payload["presentation"] = {
                "index.html": sha256(index), "presentation.json": sha256(presentation)}
            self.payload["finalized"] = True
            atomic_json(self.manifest, self.payload)
            return index
