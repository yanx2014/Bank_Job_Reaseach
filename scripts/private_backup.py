"""Portable encrypted snapshots of explicitly approved durable runtime files."""

from __future__ import annotations

import argparse
import base64
import getpass
import hashlib
import io
import json
import os
import re
import sqlite3
import zipfile
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

MAGIC = b"AIAPP-BACKUP-1\n"
DATABASE = "ats_automation.db"
SEARCH_DATABASE = "private/search/search.sqlite3"
PRIVATE_FILES = {
    "private/mailbox_sync.json",
    "private/cdpq_question_answers.json",
    "private/cdpq_resume_experience.json",
    "private/contacts_bancaires.csv",
    "private/search/tracked_companies.csv",
    "private/search/approved_job_boards.csv",
    "private/search/candidate_skills.md",
    "private/search/candidate_skills.json",
    "private/search/tracked_companies.approvals.json",
    "private/search/approved_job_boards.approvals.json",
    "private/search/browser_selectors.json",
    "private/search/analyst_data_authorization.json",
}
REPO = Path(__file__).resolve().parents[1]


def allowed(name: str) -> bool:
    """Allow only explicitly named durable records; never include temporary media."""
    path = PurePosixPath(name)
    if name != path.as_posix() or ".." in path.parts or "\\" in name or ":" in name:
        return False
    if name in {DATABASE, SEARCH_DATABASE} or name in PRIVATE_FILES:
        return True
    if len(path.parts) == 3 and path.parts[:2] == ("private", "capture_outbox"):
        return re.fullmatch(r"receipt-[A-Za-z0-9_-]+\.json", path.name) is not None
    if len(path.parts) == 4 and path.parts[:3] == ("private", "search", "source_receipts"):
        return re.fullmatch(r"[a-f0-9]{64}\.json", path.name) is not None
    if len(path.parts) == 5 and path.parts[:3] == ("private", "verification", "results"):
        return (re.fullmatch(r"[A-Za-z0-9_-]+", path.parts[3]) is not None and path.name == "test-output.txt")
    if len(path.parts) == 5 and path.parts[:3] == ("private", "search", "runs"):
        return (re.fullmatch(r"[A-Za-z0-9_-]+", path.parts[3]) is not None and
                path.name in {"trace.jsonl", "manifest.json", "report.md", "rule-proposals.json",
                              "eligible_offers.csv", "refused_offers.csv", "needs_review_offers.csv"})
    if len(path.parts) == 5 and path.parts[:2] == ("private", "plan_history"):
        return (re.fullmatch(r"\d{4}-\d{2}-\d{2}-[a-z0-9-]+", path.parts[2]) is not None and
                re.fullmatch(r"approved-r\d+-supporting", path.parts[3]) is not None and
                re.fullmatch(r"[A-Za-z0-9_-]+\.md", path.name) is not None)
    if len(path.parts) == 4 and path.parts[:2] == ("private", "plan_history"):
        identifier = path.parts[2]
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-[a-z0-9-]+", identifier):
            return False
        return (path.name in {f"PLAN_{identifier}.md", "repository-integration.md",
                              "approval.json", "artifacts.private.json", "acceptance.md",
                              "visual-evidence.json"} or
                re.fullmatch(r"(?:approved-r\d+\.md|visual-evidence-[A-Za-z0-9_-]+\.json)", path.name) is not None)
    return False


def validate_search_db(connection: sqlite3.Connection) -> int:
    """Check the search store's durable table contract as well as SQLite integrity."""
    if connection.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise ValueError("Search database integrity check failed")
    tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if not {"runs", "tasks", "offers", "aliases", "evaluations", "run_offers", "trace_events"} <= tables:
        raise ValueError("Unsupported search database schema")
    return 2 if {"run_leases", "run_offer_scopes"} <= tables else 1


def cipher(password: str, salt: bytes) -> Fernet:
    if not password:
        raise ValueError("A backup password is required")
    key = Scrypt(salt=salt, length=32, n=2**17, r=8, p=1).derive(password.encode())
    return Fernet(base64.urlsafe_b64encode(key))


def validate_db(connection: sqlite3.Connection) -> int:
    if connection.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise ValueError("Database integrity check failed")
    version = connection.execute("SELECT MAX(schema_version) FROM schema_metadata").fetchone()[0]
    if version != 4:
        raise ValueError("Unsupported database schema")
    return version


def snapshot_database(path: Path, validator=validate_db) -> tuple[bytes, int]:
    source = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    target = sqlite3.connect(":memory:")
    try:
        source.backup(target)
        version = validator(target)
        # A WAL source can retain WAL read/write header flags in the in-memory
        # snapshot, which has no WAL sidecar. SQLite backup has already copied all
        # committed pages; mark the serialized standalone file as rollback-journal.
        data = bytearray(target.serialize())
        if data[:16] != b"SQLite format 3\x00" or data[18:20] not in (b"\x01\x01", b"\x02\x02"):
            raise ValueError("Unexpected SQLite snapshot header")
        data[18:20] = b"\x01\x01"
        return bytes(data), version
    finally:
        source.close()
        target.close()


def quarantined_database(data: bytes, version: int) -> bytes:
    connection = sqlite3.connect(":memory:")
    try:
        connection.deserialize(data)
        if validate_db(connection) != version:
            raise ValueError("Database schema metadata mismatch")
        with connection:
            for table in ("approvals", "auth_action_approvals"):
                connection.execute(f"UPDATE {table} SET status='expired' WHERE status IN ('pending','approved')")
            connection.execute(
                "UPDATE campaign_authorizations SET status='revoked', revoked_at=? "
                "WHERE status IN ('pending','active')", (datetime.now(UTC).isoformat(),)
            )
        return connection.serialize()
    finally:
        connection.close()


def external_path(path: Path) -> Path:
    resolved = path.resolve()
    # Protect any checkout, including a sibling worktree.
    if resolved.is_relative_to(REPO) or any((parent / ".git").exists() for parent in resolved.parents):
        raise ValueError("Use a protected path outside the repository")
    return resolved


def backup(runtime: Path, output: Path, ref: str, password: str) -> dict:
    runtime = runtime.resolve()
    output = external_path(output)
    if output.is_relative_to(runtime) or output.exists():
        raise ValueError("Use a new backup outside the runtime directory")
    if not ref.strip():
        raise ValueError("A release tag or commit reference is required")
    db_path = runtime / DATABASE
    if not db_path.is_file() or db_path.resolve() != db_path:
        raise ValueError("The runtime database is missing or redirected")
    database, version = snapshot_database(db_path)
    files = {DATABASE: database}
    search_db = runtime / SEARCH_DATABASE
    search_version = None
    if search_db.exists():
        if not search_db.is_file() or search_db.resolve() != search_db:
            raise ValueError("Search database is redirected or invalid")
        files[SEARCH_DATABASE], search_version = snapshot_database(search_db, validate_search_db)
    candidates = [runtime / name for name in sorted(PRIVATE_FILES)]
    candidates.extend((runtime / "private/capture_outbox").glob("receipt-*.json"))
    candidates.extend((runtime / "private/search/runs").glob("*/*"))
    candidates.extend((runtime / "private/plan_history").glob("*/*"))
    candidates.extend((runtime / "private/plan_history").glob("*/approved-r*-supporting/*.md"))
    for path in candidates:
        if path.exists() and allowed(path.relative_to(runtime).as_posix()):
            if not path.is_file() or path.resolve() != path:
                raise ValueError("Private backup source is redirected or invalid")
            name = path.relative_to(runtime).as_posix()
            if allowed(name):
                files[name] = path.read_bytes()
    manifest = {
        "format": 1,
        "release": ref,
        "created_at": datetime.now(UTC).isoformat(),
        "schema_version": version,
        "search_schema_version": search_version,
        "files": {name: hashlib.sha256(data).hexdigest() for name, data in files.items()},
    }
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", json.dumps(manifest))
        for name, data in files.items():
            archive.writestr(name, data)
    salt = os.urandom(16)
    payload = MAGIC + salt + cipher(password, salt).encrypt(buffer.getvalue())
    # Exclusive creation prevents accidental replacement of existing backups.
    with output.open("xb") as stream:
        try:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            output.unlink(missing_ok=True)
            raise
    return {"release": ref, "schema_version": version, "file_count": len(files)}


def restore(source: Path, destination: Path, password: str) -> dict:
    destination = external_path(destination)
    if destination.exists():
        raise ValueError("Restore requires a new isolated destination")
    payload = source.read_bytes()
    if not payload.startswith(MAGIC):
        raise ValueError("Invalid backup format")
    start = len(MAGIC)
    try:
        decrypted = cipher(password, payload[start:start + 16]).decrypt(payload[start + 16:])
    except InvalidToken as exc:
        raise ValueError("Backup authentication failed") from exc
    with zipfile.ZipFile(io.BytesIO(decrypted)) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        hashes = manifest["files"]
        names = archive.namelist()
        if (
            manifest["format"] != 1
            or DATABASE not in hashes
            or len(names) != len(set(names))
            or set(names) != {"manifest.json", *hashes}
            or not all(allowed(name) for name in hashes)
        ):
            raise ValueError("Unexpected backup contents")
        files = {name: archive.read(name) for name in hashes}
        if any(hashlib.sha256(data).hexdigest() != hashes[name] for name, data in files.items()):
            raise ValueError("Backup integrity check failed")
    files[DATABASE] = quarantined_database(files[DATABASE], manifest["schema_version"])
    if SEARCH_DATABASE in files:
        with closing(sqlite3.connect(":memory:")) as connection:
            connection.deserialize(files[SEARCH_DATABASE])
            if validate_search_db(connection) != manifest.get("search_schema_version"):
                raise ValueError("Search database schema metadata mismatch")
            if manifest.get("search_schema_version") == 2:
                with connection:
                    connection.execute("DELETE FROM run_leases")
                files[SEARCH_DATABASE] = connection.serialize()
            connection.close()
    destination.mkdir()
    # Never create a runtime directory in the expected production layout.
    quarantine = destination / "quarantine"
    quarantine.mkdir()
    (destination / "RECOVERY_REQUIRED.json").write_text(
        json.dumps({"release": manifest["release"], "schema_version": manifest["schema_version"],
                    "status": "RECONCILIATION_REQUIRED"}, indent=2), encoding="utf-8"
    )
    for name, data in files.items():
        path = quarantine / name
        if not path.resolve().is_relative_to(quarantine.resolve()):
            raise ValueError("Restore path escapes quarantine")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)
    return {"release": manifest["release"], "schema_version": manifest["schema_version"],
            "file_count": len(files), "status": "RECONCILIATION_REQUIRED"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("backup")
    create.add_argument("--runtime", required=True, type=Path)
    create.add_argument("--output", required=True, type=Path)
    create.add_argument("--ref", required=True)
    recover = commands.add_parser("restore")
    recover.add_argument("--input", required=True, type=Path)
    recover.add_argument("--destination", required=True, type=Path)
    args = parser.parse_args()
    password = getpass.getpass("Backup password: ")
    try:
        if args.command == "backup":
            if password != getpass.getpass("Confirm backup password: "):
                raise ValueError("Passwords do not match")
            print(json.dumps(backup(args.runtime, args.output, args.ref, password)))
        else:
            print(json.dumps(restore(args.input, args.destination, password)))
    except (OSError, ValueError, sqlite3.Error, zipfile.BadZipFile, KeyError) as exc:
        parser.exit(1, f"Backup operation failed ({type(exc).__name__}). Check the protected inputs.\n")


if __name__ == "__main__":
    main()
