#!/usr/bin/env python3
"""Maintain and query the job-offer registry without external dependencies."""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import tempfile
import unicodedata
from datetime import datetime, timezone
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = REPO_ROOT / "data" / "job_application_registry.csv"
JSON_PATH = REPO_ROOT / "data" / "job_application_registry.json"
SCHEMA_VERSION = "2.0.0"

FIELDS = [
    "record_id", "canonical_key", "source", "source_job_id", "source_url",
    "company", "title", "country", "offer_language", "first_seen_date",
    "last_reviewed_at_utc", "screening_status", "application_status",
    "decision_reason", "internship_flag", "skill_match_count", "matched_skills",
    "required_experience", "experience_gate", "mandatory_languages", "language_gate",
    "work_authorization", "sponsorship_required", "ats_platform",
    "external_application_url", "cv_used", "submitted_at_utc",
    "confirmation_evidence", "notes",
]
LEGACY_FIELDS = FIELDS.copy()
EXTENSIONS = {
    "analysis_status": "imported", "decision_reason_code": "",
    "criteria_version": "legacy", "native_match": "unknown",
    "company_size_range": "", "company_size_evidence_url": "",
    "employer_entity_key": "", "duplicate_of_key": "",
    "location": "", "contract_type": "", "easy_apply": "unknown",
    "last_seen_at_utc": "", "submitted_at_raw": "", "batch_id": "",
    "search_page": "", "search_position": "", "job_content_hash": "",
    "next_action": "", "verification_source": "", "reanalysis_reason": "",
    "application_method": "unknown", "application_site": "",
    "application_email": "", "application_url": "", "submitted_timezone": "",
}
FIELDS += list(EXTENSIONS)

ENUMS = {
    "analysis_status": {"observed", "imported", "completed", "needs_review"},
    "native_match": {"low", "medium", "high", "unknown"},
    "easy_apply": {"yes", "no", "unknown"},
    "application_method": {"linkedin_easy_apply", "external_ats", "company_site", "email", "unknown"},
    "screening_status": {"eligible", "ineligible", "blocked", "out_of_scope"},
    "application_status": {
        "not_started", "form_in_progress", "awaiting_approval", "submitted",
        "blocked", "skipped", "out_of_scope",
    },
    "experience_gate": {"passed", "failed", "not_assessed"},
    "language_gate": {"passed", "failed", "not_assessed"},
    "work_authorization": {"authorized", "not_authorized", "unknown"},
    "sponsorship_required": {"yes", "no", "unknown"},
}


class RegistryError(ValueError):
    pass


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", ascii_value).strip("-")


def canonical_key(source: str, source_job_id: str, company: str, title: str, country: str) -> str:
    if source_job_id.strip():
        return f"{slugify(source)}:{source_job_id.strip()}"
    components = [slugify(company), slugify(title), slugify(country)]
    if any(not component for component in components):
        raise RegistryError("company, title and country are required when source_job_id is empty")
    return "fingerprint:" + "|".join(components)


def parse_bool(value: object) -> bool:
    if isinstance(value, bool):
        return value
    lowered = str(value).strip().lower()
    if lowered not in {"true", "false"}:
        raise RegistryError(f"invalid boolean value: {value!r}")
    return lowered == "true"


def normalize_record(raw: dict[str, object]) -> dict[str, object]:
    raw = {**EXTENSIONS, **raw}
    unknown = set(raw) - set(FIELDS)
    missing = set(FIELDS) - set(raw)
    if unknown or missing:
        raise RegistryError(f"field mismatch; missing={sorted(missing)}, unknown={sorted(unknown)}")

    record: dict[str, object] = {
        field: str(raw[field] if raw[field] is not None else "").strip()
        for field in FIELDS
    }
    record["internship_flag"] = parse_bool(raw["internship_flag"])
    try:
        record["skill_match_count"] = int(str(raw["skill_match_count"]).strip())
    except ValueError as exc:
        raise RegistryError("skill_match_count must be an integer") from exc
    if record["skill_match_count"] < 0:
        raise RegistryError("skill_match_count must be non-negative")

    for required in ("record_id", "canonical_key", "source", "company", "title", "country"):
        if not record[required]:
            raise RegistryError(f"{required} must not be empty")
    expected_key = canonical_key(
        str(record["source"]), str(record["source_job_id"]), str(record["company"]),
        str(record["title"]), str(record["country"]),
    )
    if record["canonical_key"] != expected_key:
        raise RegistryError(
            f"canonical_key mismatch for {record['record_id']}: "
            f"expected {expected_key!r}, got {record['canonical_key']!r}"
        )
    for field, allowed in ENUMS.items():
        if record[field] not in allowed:
            raise RegistryError(f"invalid {field}={record[field]!r}; expected one of {sorted(allowed)}")
    if record["duplicate_of_key"] == record["canonical_key"]:
        raise RegistryError("an offer cannot be a duplicate of itself")
    if record["application_status"] == "submitted" and not (
        record["submitted_at_utc"] or
        (record["submitted_at_raw"] and record["confirmation_evidence"])
    ):
        raise RegistryError("submitted record needs an exact timestamp or raw tracker date with evidence")
    return record


def load_csv() -> list[dict[str, object]]:
    with CSV_PATH.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames not in (FIELDS, LEGACY_FIELDS):
            raise RegistryError("CSV header does not match the registry schema")
        return [normalize_record(dict(row)) for row in reader]


def load_json() -> dict[str, object]:
    with JSON_PATH.open(encoding="utf-8") as handle:
        payload = json.load(handle)
    if set(payload) != {"schema_version", "updated_at_utc", "primary_key", "records"}:
        raise RegistryError("JSON top-level keys do not match the registry schema")
    if payload["schema_version"] != SCHEMA_VERSION or payload["primary_key"] != "canonical_key":
        raise RegistryError("unsupported JSON registry metadata")
    payload["records"] = [normalize_record(record) for record in payload["records"]]
    return payload


def assert_unique(records: list[dict[str, object]]) -> None:
    for field in ("record_id", "canonical_key"):
        values = [str(record[field]) for record in records]
        duplicates = sorted({value for value in values if values.count(value) > 1})
        if duplicates:
            raise RegistryError(f"duplicate {field} values: {duplicates}")


def json_ready(record: dict[str, object]) -> dict[str, object]:
    return {field: record[field] for field in FIELDS}


def atomic_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def write_csv(records: list[dict[str, object]]) -> None:
    import io
    with io.StringIO(newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        for record in records:
            row = dict(record)
            row["internship_flag"] = str(record["internship_flag"]).lower()
            writer.writerow(row)
        atomic_text(CSV_PATH, handle.getvalue())


def write_json(records: list[dict[str, object]]) -> None:
    payload = {
        "schema_version": SCHEMA_VERSION,
        "updated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "primary_key": "canonical_key",
        "records": [json_ready(record) for record in records],
    }
    atomic_text(JSON_PATH, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def command_sync(_: argparse.Namespace) -> int:
    records = load_csv()
    assert_unique(records)
    write_csv(records)
    write_json(records)
    print(f"Synchronized {len(records)} records to {JSON_PATH.relative_to(REPO_ROOT)}")
    return 0


def command_validate(_: argparse.Namespace) -> int:
    csv_records = load_csv()
    json_payload = load_json()
    json_records = json_payload["records"]
    assert_unique(csv_records)
    assert_unique(json_records)
    if csv_records != json_records:
        raise RegistryError("CSV and JSON records differ; run the sync command")
    submitted = sum(record["application_status"] == "submitted" for record in csv_records)
    print(f"VALID: {len(csv_records)} records, {submitted} submitted, no duplicate keys")
    return 0


def resume_action(record: dict[str, object]) -> str:
    if record["application_status"] == "submitted":
        return "BLOCK_ALREADY_SUBMITTED"
    if record["duplicate_of_key"]:
        return "SKIP_DUPLICATE"
    if record["application_status"] in {"form_in_progress", "awaiting_approval"}:
        return "RESUME_APPLICATION_NO_REANALYSIS"
    if record["analysis_status"] == "needs_review":
        return "RESOLVE_MISSING_EVIDENCE"
    if record["analysis_status"] in {"completed", "imported"}:
        return "SKIP_ALREADY_ANALYSED"
    return "ANALYSE_OBSERVED"


def command_check(args: argparse.Namespace) -> int:
    key = canonical_key(args.source, args.source_job_id or "", args.company or "", args.title or "", args.country or "")
    for record in load_csv():
        if record["canonical_key"] == key:
            verdict = resume_action(record)
            print(
                f"{verdict} {key} | screening={record['screening_status']} | "
                f"application={record['application_status']} | {record['company']} | {record['title']}"
            )
            return 10
    print(f"NEW {key}")
    return 0


def command_upsert(args: argparse.Namespace) -> int:
    raw = json.loads(Path(args.record_json).read_text(encoding="utf-8"))
    record = normalize_record(raw)
    records = load_csv()
    existing_index = next(
        (index for index, item in enumerate(records) if item["canonical_key"] == record["canonical_key"]),
        None,
    )
    if existing_index is None:
        records.append(record)
        action = "Inserted"
    else:
        old = records[existing_index]
        record = normalize_record({**old, **raw})
        if old["application_status"] == "submitted" and record["application_status"] != "submitted":
            raise RegistryError("refusing to downgrade a submitted application")
        if old["analysis_status"] in {"completed", "imported"} and (
            old["screening_status"] != record["screening_status"] or
            old["decision_reason"] != record["decision_reason"] or
            old["last_reviewed_at_utc"] != record["last_reviewed_at_utc"]
        ) and not record["reanalysis_reason"] and record["application_status"] != "submitted":
            raise RegistryError("changing an existing analysis requires reanalysis_reason")
        record["record_id"] = old["record_id"]
        record["first_seen_date"] = old["first_seen_date"]
        records[existing_index] = record
        action = "Updated"
    assert_unique(records)
    write_csv(records)
    write_json(records)
    print(f"{action} {record['canonical_key']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("sync", help="rebuild JSON from the canonical CSV").set_defaults(func=command_sync)
    subparsers.add_parser("validate", help="validate schemas, parity and uniqueness").set_defaults(func=command_validate)

    check = subparsers.add_parser("check", help="check whether an offer already exists")
    check.add_argument("--source", default="LinkedIn")
    check.add_argument("--source-job-id")
    check.add_argument("--company")
    check.add_argument("--title")
    check.add_argument("--country")
    check.set_defaults(func=command_check)

    upsert = subparsers.add_parser("upsert", help="insert or update one record from a JSON object")
    upsert.add_argument("--record-json", required=True)
    upsert.set_defaults(func=command_upsert)
    return parser


def main() -> int:
    try:
        args = build_parser().parse_args()
        return args.func(args)
    except (OSError, json.JSONDecodeError, RegistryError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
