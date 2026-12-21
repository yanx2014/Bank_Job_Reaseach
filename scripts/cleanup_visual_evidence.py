"""Expire finalized project-local visual evidence on the next project run."""

from __future__ import annotations

import argparse
import json
import sys
import uuid
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from ats_automation.search.visual_evidence import (  # noqa: E402
    MEDIA, TTL, UTC, atomic_json, atomic_text, file_lock, gallery, history_root,
    safe_path, sha256, timestamp, utc, valid_id, visual_root,
)


def validate(payload: dict[str, Any], manifest: Path) -> None:
    """Validate a finalized manifest in full before deleting any of its media."""
    if payload["schema_version"] != 1 or payload["finalized"] is not True:
        raise ValueError("Manifest is not finalized")
    run_id = valid_id(payload["run_id"])
    plan_id = valid_id(payload["plan_id"])
    if manifest.name != f"visual-evidence-{run_id}.json" or manifest.parent.name != plan_id:
        raise ValueError("Manifest owner mismatch")
    if not isinstance(payload["captures"], list) or not payload["captures"]:
        raise ValueError("Invalid captures")
    seen = set()
    for entry in payload["captures"]:
        path = PurePosixPath(entry["path"])
        kind = MEDIA.get(path.suffix.lower())
        if (kind != entry["kind"] or kind not in ("video", "screenshot")
                or len(path.parts) != 3 or path.parts[0] != run_id
                or path.parts[1] != ("videos" if kind == "video" else "screenshots")
                or ".." in path.parts or "\\" in entry["path"] or ":" in entry["path"]
                or entry["path"] in seen or entry["status"] not in
                {"available", "expired"} or len(entry["sha256"]) != 64
                or any(c not in "0123456789abcdef" for c in entry["sha256"])):
            raise ValueError("Invalid capture metadata")
        seen.add(entry["path"])
        if utc(entry["expires_at"]) != utc(entry["created_at"]) + TTL:
            raise ValueError("Invalid expiration")
        for key in ("capture_id", "scenario", "test_id", "outcome", "coverage"):
            if not isinstance(entry[key], str):
                raise ValueError("Invalid capture metadata")
    if not isinstance(payload["audit"], list):
        raise ValueError("Invalid audit")
    if not isinstance(payload["presentation"], dict):
        raise ValueError("Invalid presentation")


def cleanup(repo: Path, *, now: datetime | None = None,
            run_id: str | None = None) -> dict[str, Any]:
    """Expire only unchanged, finalized registered files at/after their UTC threshold."""
    root = visual_root(repo)
    history = history_root(repo)
    current = now or datetime.now(UTC)
    stamp = timestamp(current)
    current = utc(stamp)
    audit_run = valid_id(run_id or uuid.uuid4().hex)
    report: dict[str, Any] = {"run_id": audit_run, "expired": 0, "issues": []}
    if not history.is_dir() or not root.is_dir():
        return report
    with file_lock(safe_path(root, ".cleanup.lock")):
        for manifest in sorted(history.glob("*/visual-evidence-*.json")):
            try:
                safe_path(history, manifest.relative_to(history).as_posix())
                payload = json.loads(manifest.read_text(encoding="utf-8"))
                if payload.get("finalized") is False:
                    continue
                validate(payload, manifest)
                # Preflight all paths before any action, including unexpired paths.
                for capture in payload["captures"]:
                    safe_path(root, capture["path"])
                changed = False
                for item in payload["captures"]:
                    if item["status"] != "available" or current < utc(item["expires_at"]):
                        continue
                    try:
                        path = safe_path(root, item["path"])
                        reason = "already_missing"
                        if path.exists():
                            if not path.is_file() or sha256(path) != item["sha256"]:
                                raise ValueError("Registered file changed")
                            path.unlink()
                            reason = "retention_expired"
                        item.update(status="expired", deleted_at=stamp, deletion_reason=reason,
                                    deletion_run_id=audit_run)
                        payload["audit"].append({"capture_id": item["capture_id"],
                                                 "action": reason, "at": stamp,
                                                 "run_id": audit_run})
                        atomic_json(manifest, payload)
                        report["expired"] += 1
                        changed = True
                    except (OSError, ValueError) as error:
                        report["issues"].append({"manifest": manifest.name,
                                                 "capture_id": item["capture_id"],
                                                 "error_type": type(error).__name__})
                # Rewrite mixed-age indexes with visible expiry state. A finalized
                # all-expired run's temporary presentation is removed, never history.
                directory = safe_path(root, payload["run_id"])
                if changed or any(x["status"] == "expired" for x in payload["captures"]):
                    for name in ("index.html", "presentation.json"):
                        target = safe_path(directory, name)
                        expected = payload["presentation"].get(name)
                        if not target.is_file() or expected != sha256(target):
                            continue
                        if all(x["status"] == "expired" for x in payload["captures"]):
                            target.unlink()
                            payload["presentation"].pop(name, None)
                        else:
                            if name == "index.html":
                                atomic_text(target, gallery(payload))
                            else:
                                atomic_json(target, {"run_id": payload["run_id"],
                                                     "captures": payload["captures"]})
                            payload["presentation"][name] = sha256(target)
                    atomic_json(manifest, payload)
            except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
                report["issues"].append({"manifest": manifest.name,
                                         "error_type": type(error).__name__})
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=REPO)
    parser.add_argument("--run-id")
    args = parser.parse_args()
    result = cleanup(args.repo, run_id=args.run_id)
    print(json.dumps(result, indent=2))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
