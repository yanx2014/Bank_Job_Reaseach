"""Editable source catalogs; only explicitly approved entries are searched."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import tempfile
from pathlib import Path
from urllib.parse import urlsplit
from datetime import datetime, UTC
from .identity import normalize_url


FIELDS = ("id", "name", "url", "provider", "market", "priority", "approval",
          "enabled", "company", "tenant", "health", "checked_at", "notes")
PROVIDERS = {"company_site", "linkedin", "indeed", "greenhouse", "lever", "ashby",
             "workday", "gmail_alerts", "successfactors", "smartrecruiters"}


# Source deferred from the current approved search plan.
DEFERRED_PROVIDERS = {"gmail_alerts"}

def load_catalog(path: Path, *, enforce_approval: bool = True) -> list[dict[str, str]]:
    """Load and validate a catalog without changing its order or contents."""
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError(f"Invalid columns in {path.name}")
        rows = list(reader)
    identifiers: set[str] = set()
    urls: set[str] = set()
    manifest_path = path.with_suffix(".approvals.json")
    approved = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    for row in rows:
        if None in row or any(value is None for value in row.values()):
            raise ValueError("Invalid catalog row")
        if not row["id"] or row["id"] in identifiers or not row["name"]:
            raise ValueError("Catalog IDs must be unique and nonempty")
        identifiers.add(row["id"])
        if row["provider"] not in PROVIDERS:
            raise ValueError("Unsupported source provider")
        if row["approval"] not in {"pending", "approved", "disabled"}:
            raise ValueError("Invalid approval state")
        if row["enabled"] not in {"true", "false"} or int(row["priority"]) < 0:
            raise ValueError("Invalid enabled flag or priority")
        if row["url"] and (urlsplit(row["url"]).scheme != "https"
                           or not urlsplit(row["url"]).hostname):
            raise ValueError("Source URL must be HTTPS")
        if row["url"]:
            canonical = normalize_url(row["url"])
            if canonical in urls:
                raise ValueError("Duplicate catalog URL")
            urls.add(canonical)
        if row["approval"] != "approved" and row["enabled"] == "true":
            raise ValueError("Pending sources cannot be activated")
        if enforce_approval and row["approval"] == "approved" and approved.get(row["id"], {}).get("identity") != identity(row):
            row.update(approval="pending", enabled="false")
    return rows


def revision(path: Path) -> str:
    """Return a content revision for optimistic catalog editing."""
    return hashlib.sha256(path.read_bytes() if path.exists() else b"").hexdigest()


def identity(row: dict[str, str]) -> str:
    """The approval binds source identity; metadata and health may be refreshed."""
    return hashlib.sha256(json.dumps([row[key] for key in ("id", "name", "url", "provider", "company", "tenant", "market")]).encode()).hexdigest()


def write_catalog(path: Path, rows: list[dict[str, str]], expected_revision: str,
                  *, approve_ids: tuple[str, ...] = ()) -> None:
    """Validate all rows and atomically replace a catalog if its revision matches."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.with_suffix(path.suffix + ".lock")
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError as exc:
        raise RuntimeError("Catalog edit in progress") from exc
    os.close(fd)
    temporary: Path | None = None
    try:
        if revision(path) != expected_revision:
            raise RuntimeError("Catalog was changed; reload before editing")
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                         dir=path.parent, delete=False) as handle:
            temporary = Path(handle.name)
            writer = csv.DictWriter(handle, FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        load_catalog(temporary, enforce_approval=False)
        approval_path = path.with_suffix(".approvals.json")
        approved = json.loads(approval_path.read_text(encoding="utf-8")) if approval_path.exists() else {}
        for entry in rows:
            if entry["id"] in approve_ids and entry["approval"] == "approved":
                approved[entry["id"]] = {"identity": identity(entry), "approved_at": datetime.now(UTC).isoformat()}
            elif entry["approval"] != "approved" or approved.get(entry["id"], {}).get("identity") != identity(entry):
                approved.pop(entry["id"], None)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
            approval_tmp = Path(handle.name)
            json.dump(approved, handle, indent=2)
        os.replace(approval_tmp, approval_path)
        os.replace(temporary, path)
    finally:
        if temporary and temporary.exists():
            temporary.unlink()
        lock.unlink(missing_ok=True)


def select_companies(rows: list[dict[str, str]], *, count: int | None = 100,
                     names: tuple[str, ...] = ()) -> list[dict[str, str]]:
    """Select approved targets by explicit names or priority, preserving stable ties."""
    eligible = [row for row in rows if row["approval"] == "approved"
                and row["enabled"] == "true" and row["health"] != "unusable"
                and row["provider"] not in DEFERRED_PROVIDERS]
    if names:
        wanted = {name.casefold() for name in names}
        selected = [row for row in eligible if row["name"].casefold() in wanted
                    or row["id"].casefold() in wanted]
        matched = {value.casefold() for row in selected for value in (row["name"], row["id"])}
        if not wanted <= matched:
            raise ValueError("Unknown, disabled or unusable requested company")
        return selected
    if count is not None and count < 0:
        raise ValueError("Company count cannot be negative")
    ordered = sorted(eligible, key=lambda row: int(row["priority"]))
    return ordered if count is None else ordered[:count]


def row(identifier: str, name: str, url: str, provider: str, **values: str) -> dict[str, str]:
    """Build a pending catalog entry; activation requires explicit approval."""
    result = dict.fromkeys(FIELDS, "")
    result.update(id=identifier, name=name, url=url, provider=provider,
                  market="all", priority="100", approval="pending",
                  enabled="false", health="unknown")
    result.update(values)
    return result
