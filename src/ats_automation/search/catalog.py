"""Editable source catalogs; only explicitly approved entries are searched."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import tempfile
from pathlib import Path
from urllib.parse import urlsplit
from datetime import datetime, UTC
from .identity import normalize_url


LEGACY_FIELDS = ("id", "name", "url", "provider", "market", "priority", "approval",
          "enabled", "company", "tenant", "health", "checked_at", "notes")
AUTH_FIELDS = ("mcp_platform", "auth_mode", "search_scopes", "login_scopes",
               "sso_scopes", "auth_operations")
FIELDS = LEGACY_FIELDS + AUTH_FIELDS
LEDGER_REVISION = "__catalog_sha256__"
PROVIDERS = {"company_site", "linkedin", "indeed", "greenhouse", "lever", "ashby",
             "workday", "gmail_alerts", "successfactors", "smartrecruiters"}


# Source deferred from the current approved search plan.
DEFERRED_PROVIDERS = {"gmail_alerts"}

def unique_json_pairs(pairs):
    """Reject ambiguous JSON keys in approval ledgers."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate approval key")
        result[key] = value
    return result


def _parse_catalog(data: bytes, approved: dict, *, enforce_approval: bool) -> list[dict[str, str]]:
    """Parse a single CSV byte snapshot, preserving historical catalog identities."""
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
    columns = tuple(reader.fieldnames or ())
    if columns not in (LEGACY_FIELDS, FIELDS):
        raise ValueError("Invalid catalog columns")
    rows = list(reader)
    identifiers: set[str] = set()
    urls: set[str] = set()
    for row in rows:
        if None in row or any(value is None for value in row.values()):
            raise ValueError("Invalid catalog row")
        if (not row["id"] or row["id"] == LEDGER_REVISION
                or row["id"] in identifiers or not row["name"]):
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
        for field in AUTH_FIELDS:
            row.setdefault(field, "")
        entry = approved.get(row["id"], {})
        if enforce_approval and row["approval"] == "approved" and (
            not isinstance(entry, dict) or entry.get("identity") != identity(row)
        ):
            row.update(approval="pending", enabled="false")
    return rows


def _read_ledger(path: Path) -> bytes:
    ledger = path.with_suffix(".approvals.json")
    return ledger.read_bytes() if ledger.is_file() else b"{}"


def _ledger(data: bytes) -> dict:
    entries = json.loads(data, object_pairs_hook=unique_json_pairs)
    if not isinstance(entries, dict):
        raise ValueError("Invalid approval ledger")
    return entries


def load_catalog(path: Path, *, enforce_approval: bool = True) -> list[dict[str, str]]:
    """Load historical or extended CSV without changing its order or contents."""
    if not path.exists():
        return []
    return _parse_catalog(path.read_bytes(), _ledger(_read_ledger(path)),
                          enforce_approval=enforce_approval)


def authorization_snapshot(path: Path) -> tuple[list[dict[str, str]], str]:
    """Read a consistent policy/ledger pair without acquiring a writable lock.

    The writer publishes the bound ledger first, then the CSV. An interrupted or
    concurrent publish fails closed if the digest or repeated read disagrees.
    Filesystem policy must separately restrict who may approve and publish.
    """
    lock = path.with_suffix(path.suffix + ".lock")
    if lock.exists():
        raise ValueError("Catalog edit in progress")
    data = path.read_bytes()
    ledger_bytes = _read_ledger(path)
    approved = _ledger(ledger_bytes)
    if (approved.get(LEDGER_REVISION) != hashlib.sha256(data).hexdigest()
            or data != path.read_bytes() or ledger_bytes != _read_ledger(path)
            or lock.exists()):
        raise ValueError("Catalog authorization snapshot is inconsistent")
    rows = _parse_catalog(data, approved, enforce_approval=True)
    for row in rows:
        entry = approved.get(row["id"])
        row["_auth_approved"] = bool(isinstance(entry, dict)
                                     and entry.get("auth_identity") == auth_identity(row))
    revision_id = hashlib.sha256(data + b"\0" + ledger_bytes).hexdigest()
    return rows, revision_id


def revision(path: Path) -> str:
    """Return a content revision for optimistic catalog editing."""
    return hashlib.sha256(path.read_bytes() if path.exists() else b"").hexdigest()


def identity(row: dict[str, str]) -> str:
    """Bind the public source identity, compatible with historical approvals."""
    values = [row[key] for key in ("id", "name", "url", "provider", "company", "tenant", "market")]
    return hashlib.sha256(json.dumps(values).encode()).hexdigest()


def auth_identity(row: dict[str, str]) -> str:
    """Bind all authentication fields separately from existing public search approval."""
    values = [identity(row), row["approval"], row["enabled"]]
    values.extend(row.get(field, "") for field in AUTH_FIELDS)
    return hashlib.sha256(json.dumps(values).encode()).hexdigest()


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
    approval_tmp: Path | None = None
    try:
        if revision(path) != expected_revision:
            raise RuntimeError("Catalog was changed; reload before editing")
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                         dir=path.parent, delete=False) as handle:
            temporary = Path(handle.name)
            writer = csv.DictWriter(handle, FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        # Validate CSV structure before publication. Authentication scopes are
        # independently checked at operation admission.
        load_catalog(temporary, enforce_approval=False)
        approval_path = path.with_suffix(".approvals.json")
        approved = _ledger(_read_ledger(path))
        # Removed entries cannot silently recover their old approval when re-added.
        current_ids = {entry["id"] for entry in rows}
        approved = {key: value for key, value in approved.items() if key in current_ids}
        for entry in rows:
            if entry["id"] in approve_ids and entry["approval"] == "approved":
                approved[entry["id"]] = {"identity": identity(entry), "approved_at": datetime.now(UTC).isoformat()}
                if any(entry.get(field) for field in AUTH_FIELDS):
                    approved[entry["id"]]["auth_identity"] = auth_identity(entry)
            elif (entry["approval"] != "approved" or not isinstance(approved.get(entry["id"]), dict)
                  or approved[entry["id"]].get("identity") != identity(entry)):
                approved.pop(entry["id"], None)
            elif approved[entry["id"]].get("auth_identity") != auth_identity(entry):
                approved[entry["id"]].pop("auth_identity", None)
        approved[LEDGER_REVISION] = hashlib.sha256(temporary.read_bytes()).hexdigest()
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
            approval_tmp = Path(handle.name)
            json.dump(approved, handle, indent=2)
        os.replace(approval_tmp, approval_path)
        os.replace(temporary, path)
    finally:
        if temporary and temporary.exists():
            temporary.unlink()
        if approval_tmp and approval_tmp.exists():
            approval_tmp.unlink()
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
