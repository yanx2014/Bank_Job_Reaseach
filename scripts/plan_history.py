"""Record explicitly approved project plans and retrieve reviewed implementation history."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from ats_automation.search.visual_evidence import (  # noqa: E402
    UTC, atomic_json, atomic_text, file_lock, history_root, safe_path, sha256,
    timestamp, valid_id,
)

PLAN_ID = re.compile(r"\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)+\Z")


def plan_path(repo: Path, plan_id: str) -> Path:
    """Resolve plan storage beneath the private project root."""
    valid_id(plan_id)
    if not PLAN_ID.fullmatch(plan_id):
        raise ValueError("Invalid project plan ID")
    return safe_path(history_root(repo), plan_id)


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], encoding="utf-8", env=dict(os.environ)).strip()


def capture(repo: Path, plan_id: str, *, title: str, approval: str,
            baseline: str, revision: int = 1) -> dict[str, Any]:
    """Freeze a specific draft revision only when explicit approval is supplied."""
    if not approval.strip() or not title.strip() or revision < 1:
        raise ValueError("Explicit approval, title and revision required")
    root = plan_path(repo, plan_id)
    source = safe_path(root, f"PLAN_{plan_id}.md")
    resolved = git(repo, "rev-parse", "--verify", f"{baseline}^{{commit}}")
    with file_lock(safe_path(root, ".plan.lock")):
        records = safe_path(root, "approval.json")
        payload = (json.loads(records.read_text(encoding="utf-8")) if records.exists()
                   else {"schema_version": 1, "plan_id": plan_id, "title": title,
                         "revisions": [], "status": "APPROVED"})
        if payload["title"] != title:
            raise ValueError("Plan title mismatch")
        if payload["revisions"] and payload["baseline"] != resolved:
            raise ValueError("Baseline cannot be changed")
        digest = sha256(source)
        snapshot = safe_path(root, f"approved-r{revision}.md")
        for record in payload["revisions"]:
            if record["revision"] == revision:
                if (record["sha256"] != digest or record["approval"] != approval
                        or not snapshot.is_file() or sha256(snapshot) != digest):
                    raise ValueError("Approval revision differs from frozen snapshot")
                return payload
        if revision != len(payload["revisions"]) + 1:
            raise ValueError("Approval revisions must be sequential")
        # A previous interrupted write may have frozen the same text without metadata.
        if snapshot.exists() and sha256(snapshot) != digest:
            raise ValueError("Refusing to overwrite an approved revision")
        if not snapshot.exists():
            temporary = snapshot.with_suffix(".tmp")
            temporary.write_bytes(source.read_bytes())
            temporary.replace(snapshot)
        payload["baseline"] = resolved
        payload["status"] = "APPROVED"
        supporting = {}
        for file in sorted(root.glob("*.md")):
            if file.name == source.name or file.name.startswith("approved-") or file.name == "acceptance.md":
                continue
            safe_path(root, file.name)
            supporting[file.name] = sha256(file)
            frozen = safe_path(root, f"approved-r{revision}-supporting/{file.name}")
            if frozen.exists() and sha256(frozen) != supporting[file.name]:
                raise ValueError("Refusing to overwrite an approved supporting document")
            if not frozen.exists():
                frozen.parent.mkdir(parents=True, exist_ok=True)
                temporary = frozen.with_suffix(".tmp")
                temporary.write_bytes(file.read_bytes())
                temporary.replace(frozen)
        payload["revisions"].append({"revision": revision, "approval": approval,
                                     "approved_at": timestamp(datetime.now(UTC)),
                                     "sha256": digest, "snapshot": snapshot.name,
                                     "supporting_sha256": supporting})
        atomic_json(records, payload)
        return payload


def changes(repo: Path, baseline: str, ref: str) -> list[dict[str, Any]]:
    """Read Git's NUL-delimited rename-aware diff and emit exact tracked paths."""
    raw = subprocess.check_output(
        ["git", "-C", str(repo), "diff", "--name-status", "-z", "-M", baseline, ref],
        encoding="utf-8", env=dict(os.environ))
    fields = iter(raw.rstrip("\0").split("\0")) if raw else iter(())
    result = []
    for status in fields:
        path = next(fields)
        record = {"operation": {"A": "created", "M": "modified", "D": "deleted",
                                "R": "renamed", "C": "created"}.get(status[0], "modified"),
                  "type": "repository_file", "path": path, "change_ref": ref,
                  "reason": "Approved implementation diff", "review_relevance": True,
                  "evidence": "Git name-status diff"}
        if status[0] in "RC":
            record["previous_path"] = path
            record["path"] = next(fields)
        result.append(record)
    return result


def public_record(record: dict[str, Any]) -> dict[str, Any]:
    """Expose repository paths only; all runtime/external paths are opaque."""
    if record.get("type") == "repository_file":
        return record
    path = str(record["path"])
    return {"operation": record["operation"], "type": "private_or_external",
            "reference": hashlib.sha256(path.encode()).hexdigest()[:16],
            "reason": "Implementation evidence retained privately",
            "review_relevance": True, "change_ref": record.get("change_ref", ""),
            "evidence": "Private acceptance manifest"}


def complete(repo: Path, plan_id: str, *, ref: str, state: str,
             acceptance: Path, extra: list[dict[str, Any]] | None = None,
             issue: str = "", pr: str = "") -> dict[str, Any]:
    """Persist actual artifacts and verification; never infer completion from checks."""
    if state not in {"PARTIAL", "FAILED", "IMPLEMENTED", "ACCEPTED"}:
        raise ValueError("Invalid completion state")
    root = plan_path(repo, plan_id)
    history = history_root(repo)
    docs = safe_path(repo.absolute(), f"docs/plans/{plan_id}")
    with file_lock(safe_path(history, ".history.lock")), file_lock(safe_path(root, ".plan.lock")):
        record = json.loads(safe_path(root, "approval.json").read_text(encoding="utf-8"))
        resolved = git(repo, "rev-parse", "--verify", f"{ref}^{{commit}}")
        artifacts = changes(repo, record["baseline"], resolved)
        # Worktree changes are real but must not be attributed to the tested commit.
        if git(repo, "rev-parse", "HEAD") == resolved:
            raw = subprocess.check_output(["git", "-C", str(repo), "diff",
                                           "--name-status", "-z", "--no-renames", "HEAD"], encoding="utf-8", env=dict(os.environ))
            parts = iter(raw.rstrip("\0").split("\0")) if raw else iter(())
            for status in parts:
                artifacts.append({"operation": "deleted" if status.startswith("D") else "modified",
                                  "type": "working_tree_file", "path": next(parts),
                                  "change_ref": "uncommitted", "reason": "Uncommitted change",
                                  "review_relevance": True, "evidence": "Git worktree diff"})
            raw = subprocess.check_output(["git", "-C", str(repo), "ls-files",
                                           "--others", "--exclude-standard", "-z"], encoding="utf-8", env=dict(os.environ))
            artifacts.extend({"operation": "created", "type": "working_tree_file",
                              "path": path, "change_ref": "uncommitted",
                              "reason": "Untracked generated or source artifact",
                              "review_relevance": True, "evidence": "Git untracked files"}
                             for path in raw.rstrip("\0").split("\0") if path)
        for item in extra or []:
            if (item.get("type") == "repository_file" or not isinstance(item.get("path"), str)
                    or item.get("operation") not in {"created", "modified", "deleted", "renamed"}):
                raise ValueError("Invalid extra artifact record")
            artifacts.append(item)
        report = acceptance.read_text(encoding="utf-8")
        if not report.strip():
            raise ValueError("Acceptance evidence is empty")
        # Stable identities prevent duplicate manifest rows after retries.
        artifacts = list({(item["type"], item["path"], item["operation"],
                           item.get("change_ref", "")): item for item in artifacts}.values())
        record.update(status=state, tested_ref=resolved, issue=issue, pr=pr)
        payload = {"schema_version": 1, "plan_id": plan_id, "state": state,
                   "baseline": record["baseline"], "tested_ref": resolved,
                   "artifacts": artifacts, "acceptance_sha256": sha256(acceptance)}
        atomic_text(safe_path(root, "acceptance.md"), report)
        atomic_json(safe_path(root, "artifacts.private.json"), payload)
        atomic_json(safe_path(root, "approval.json"), record)
        public = {**payload, "artifacts": [public_record(item) for item in artifacts]}
        atomic_json(safe_path(docs, "artifacts.json"), public)
        # Keep personal plan details and private report contents out of public docs.
        atomic_text(safe_path(docs, "summary.md"),
                    f"# Approved project plan {plan_id}\n\nState: {state}\n\n"
                    f"Baseline: {record['baseline']}\n\nTested source revision: {resolved}\n\n"
                    "See [artifact manifest](artifacts.json) for changed files. "
                    "Full approval and acceptance evidence is retained in project-private storage.\n")
        index = docs.parent / "README.md"
        entries = sorted(path.parent.name for path in docs.parent.glob("*/summary.md"))
        atomic_text(index, "# Approved plan history\n\n" + "".join(
            f"- [{item}]({item}/summary.md)\n" for item in entries))
        return public


def list_plans(repo: Path, query: str = "") -> list[dict[str, Any]]:
    """Retrieve private approval records by stable ID, title or keyword."""
    root = history_root(repo)
    results = []
    for path in sorted(root.glob("*/approval.json")):
        safe_path(root, path.relative_to(root).as_posix())
        record = json.loads(path.read_text(encoding="utf-8"))
        if query.casefold() in (record["plan_id"] + " " + record["title"]).casefold():
            results.append(record)
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=REPO)
    sub = parser.add_subparsers(dest="command", required=True)
    approve = sub.add_parser("capture")
    approve.add_argument("plan_id")
    approve.add_argument("--title", required=True)
    approve.add_argument("--approval", required=True)
    approve.add_argument("--baseline", required=True)
    approve.add_argument("--revision", type=int, default=1)
    finish = sub.add_parser("complete")
    finish.add_argument("plan_id")
    finish.add_argument("--ref", required=True)
    finish.add_argument("--state", required=True)
    finish.add_argument("--acceptance", type=Path, required=True)
    finish.add_argument("--extra", type=Path)
    finish.add_argument("--issue", default="")
    finish.add_argument("--pr", default="")
    show = sub.add_parser("show")
    show.add_argument("plan_id")
    listing = sub.add_parser("list")
    listing.add_argument("--query", default="")
    args = parser.parse_args()
    if args.command == "capture":
        result = capture(args.repo, args.plan_id, title=args.title, approval=args.approval,
                         baseline=args.baseline, revision=args.revision)
    elif args.command == "complete":
        result = complete(args.repo, args.plan_id, ref=args.ref, state=args.state,
                          acceptance=args.acceptance,
                          extra=json.loads(args.extra.read_text(encoding="utf-8")) if args.extra else None,
                          issue=args.issue, pr=args.pr)
    elif args.command == "show":
        result = json.loads(safe_path(plan_path(args.repo, args.plan_id),
                                     "approval.json").read_text(encoding="utf-8"))
    else:
        result = list_plans(args.repo, args.query)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
