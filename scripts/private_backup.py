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
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

MAGIC = b"AIAPP-BACKUP-1\n"
DATABASE = "ats_automation.db"
PRIVATE_FILES = {
    "private/mailbox_sync.json",
    "private/cdpq_question_answers.json",
    "private/cdpq_resume_experience.json",
    "private/contacts_bancaires.csv",
}
REPO = Path(__file__).resolve().parents[1]


def allowed(name: str) -> bool:
    path = PurePosixPath(name)
    return name == DATABASE or name in PRIVATE_FILES or (
        len(path.parts) == 3
        and path.parts[:2] == ("private", "capture_outbox")
        and re.fullmatch(r"receipt-[A-Za-z0-9_-]+\.json", path.name) is not None
        and name == path.as_posix()
    )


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


def snapshot_database(path: Path) -> tuple[bytes, int]:
    source = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    target = sqlite3.connect(":memory:")
    try:
        source.backup(target)
        version = validate_db(target)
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
    candidates = [runtime / name for name in sorted(PRIVATE_FILES)]
    candidates.extend((runtime / "private/capture_outbox").glob("receipt-*.json"))
    for path in candidates:
        if path.exists():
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
