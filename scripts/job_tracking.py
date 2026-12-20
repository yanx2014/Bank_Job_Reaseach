#!/usr/bin/env python3
"""Validate and query the normalized, secret-free job-tracking CSVs."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


REPO_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = REPO_ROOT / "config" / "job_tracking_contract.json"
LEGACY_REGISTRY_PATH = REPO_ROOT / "data" / "job_application_registry.csv"
SCHEMA_VERSION = "1.0.0"
TRACKING_QUERY_PREFIXES = ("utm_",)
TRACKING_QUERY_NAMES = {"source", "src", "trk", "trackingid", "ref", "refid"}
MARKET_PRIORITIES = {
    "United States": 1,
    "France": 2,
    "United Kingdom": 3,
    "New York": 1,
    "London": 2,
    "Switzerland": 3,
    "Ile-de-France": 4,
}


class TrackingError(ValueError):
    """Raised when a tracking contract or record is invalid."""


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", ascii_value).strip("-")


def canonicalize_url(value: str) -> str:
    split = urlsplit(value.strip())
    if split.scheme.lower() != "https" or not split.netloc:
        raise TrackingError("canonical job URLs must use an absolute HTTPS origin")
    query = []
    for key, item in parse_qsl(split.query, keep_blank_values=True):
        lowered = key.lower()
        if lowered.startswith(TRACKING_QUERY_PREFIXES) or lowered in TRACKING_QUERY_NAMES:
            continue
        query.append((key, item))
    path = re.sub(r"/{2,}", "/", split.path or "/")
    if path != "/":
        path = path.rstrip("/")
    return urlunsplit(("https", split.netloc.lower(), path, urlencode(sorted(query)), ""))


def identity_token(
    *,
    identity_basis: str,
    source_platform: str,
    source_job_id: str = "",
    ats_requisition_id: str = "",
    canonical_job_url: str = "",
    company_domain: str = "",
    legal_entity: str = "",
    job_title: str = "",
    location_country: str = "",
    location_city: str = "",
) -> str:
    if identity_basis == "source_job_id":
        if not source_platform or not source_job_id:
            raise TrackingError("source_platform and source_job_id are required")
        return f"source:{slugify(source_platform)}:{source_job_id.strip()}"
    if identity_basis == "ats_requisition_id":
        if not ats_requisition_id or not canonical_job_url:
            raise TrackingError("ats_requisition_id and canonical_job_url are required")
        origin = urlsplit(canonicalize_url(canonical_job_url))
        return f"ats:{origin.netloc}:{ats_requisition_id.strip()}"
    if identity_basis == "canonical_url":
        if not canonical_job_url:
            raise TrackingError("canonical_job_url is required")
        return f"url:{canonicalize_url(canonical_job_url)}"
    if identity_basis == "content_fingerprint":
        company = slugify(company_domain) or slugify(legal_entity)
        parts = [company, slugify(job_title), slugify(location_country), slugify(location_city)]
        if any(not value for value in parts[:3]):
            raise TrackingError(
                "company_domain or legal_entity, job_title and location_country are required"
            )
        return "fingerprint:" + "|".join(parts)
    raise TrackingError(f"unsupported identity_basis={identity_basis!r}")


def make_dedup_key(**kwargs: str) -> str:
    return hashlib.sha256(identity_token(**kwargs).encode("utf-8")).hexdigest()


def load_contract(path: Path = CONTRACT_PATH) -> dict[str, object]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("schema_version") != SCHEMA_VERSION:
        raise TrackingError("unsupported tracking contract version")
    return payload


def load_csv(path: Path, headers: list[str]) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != headers:
            raise TrackingError(f"{path}: CSV header does not match the contract")
        return [{key: (value or "").strip() for key, value in row.items()} for row in reader]


def parse_bool(value: str, *, context: str) -> bool:
    if value not in {"true", "false"}:
        raise TrackingError(f"{context}: expected true or false, got {value!r}")
    return value == "true"


def parse_nonnegative_integer(value: str, *, context: str, allow_empty: bool = True) -> int | None:
    if not value and allow_empty:
        return None
    try:
        result = int(value)
    except ValueError as exc:
        raise TrackingError(f"{context}: expected an integer") from exc
    if result < 0:
        raise TrackingError(f"{context}: expected a non-negative integer")
    return result


def validate_datetime(value: str, *, context: str) -> None:
    if not value:
        return
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise TrackingError(f"{context}: expected an ISO-8601 date or date-time") from exc


def validate_sha256(value: str, *, context: str) -> None:
    if value and not re.fullmatch(r"[0-9a-f]{64}", value):
        raise TrackingError(f"{context}: expected a lowercase SHA-256 digest")


def validate_json_cell(value: str, *, context: str) -> None:
    if not value:
        return
    try:
        json.loads(value)
    except json.JSONDecodeError as exc:
        raise TrackingError(f"{context}: expected valid JSON") from exc


def scan_for_secrets(
    table_name: str,
    row_number: int,
    row: dict[str, str],
    patterns: list[re.Pattern[str]],
) -> None:
    for field, value in row.items():
        for pattern in patterns:
            if value and pattern.search(value):
                raise TrackingError(
                    f"{table_name} row {row_number} field {field}: secret-like value rejected"
                )


def validate_generic_table(
    table_name: str,
    spec: dict[str, object],
    rows: list[dict[str, str]],
    patterns: list[re.Pattern[str]],
) -> None:
    required = list(spec.get("required_nonempty", []))
    enums = dict(spec.get("enums", {}))
    booleans = list(spec.get("booleans", []))
    integer_fields = list(spec.get("nonnegative_integers", []))
    for row_number, row in enumerate(rows, start=2):
        if row.get("schema_version") != SCHEMA_VERSION:
            raise TrackingError(f"{table_name} row {row_number}: invalid schema_version")
        for field in required:
            if not row.get(field, ""):
                raise TrackingError(f"{table_name} row {row_number}: {field} must not be empty")
        for field, allowed in enums.items():
            value = row.get(field, "")
            if value and value not in allowed:
                raise TrackingError(
                    f"{table_name} row {row_number}: invalid {field}={value!r}"
                )
        for field in booleans:
            parse_bool(row.get(field, ""), context=f"{table_name} row {row_number} {field}")
        for field in integer_fields:
            parse_nonnegative_integer(
                row.get(field, ""), context=f"{table_name} row {row_number} {field}"
            )
        for field, value in row.items():
            if field.endswith("_at") or field.endswith("_date"):
                validate_datetime(value, context=f"{table_name} row {row_number} {field}")
            if field in {"sha256", "dedup_key", "offer_content_hash", "submission_reference_hash"}:
                validate_sha256(value, context=f"{table_name} row {row_number} {field}")
            if field.endswith("_json"):
                validate_json_cell(value, context=f"{table_name} row {row_number} {field}")
        scan_for_secrets(table_name, row_number, row, patterns)


def assert_unique(table_name: str, spec: dict[str, object], rows: list[dict[str, str]]) -> None:
    for field in spec.get("unique", []):
        values = [row[field] for row in rows if row[field]]
        duplicate_values = sorted({value for value in values if values.count(value) > 1})
        if duplicate_values:
            raise TrackingError(f"{table_name}: duplicate {field} values: {duplicate_values}")


def validate_job_offers(rows: list[dict[str, str]]) -> None:
    for row_number, row in enumerate(rows, start=2):
        canonical = canonicalize_url(row["canonical_job_url"])
        if canonical != row["canonical_job_url"]:
            raise TrackingError(
                f"job_offers row {row_number}: canonical_job_url still contains tracking data"
            )
        expected = make_dedup_key(
            identity_basis=row["identity_basis"],
            source_platform=row["source_platform"],
            source_job_id=row["source_job_id"],
            ats_requisition_id=row["ats_requisition_id"],
            canonical_job_url=row["canonical_job_url"],
            company_domain=row["company_domain"],
            legal_entity=row["legal_entity"],
            job_title=row["job_title"],
            location_country=row["location_country"],
            location_city=row["location_city"],
        )
        if row["dedup_key"] != expected:
            raise TrackingError(f"job_offers row {row_number}: dedup_key mismatch")
        salary_disclosed = parse_bool(
            row["salary_disclosed"], context=f"job_offers row {row_number} salary_disclosed"
        )
        if salary_disclosed and not any((row["salary_min"], row["salary_max"], row["salary_raw"])):
            raise TrackingError(
                f"job_offers row {row_number}: disclosed salary requires an amount or salary_raw"
            )


def validate_evaluations(rows: list[dict[str, str]]) -> None:
    for row_number, row in enumerate(rows, start=2):
        if row["linkedin_fit_level"] == "low" and row["decision"] != "skip":
            raise TrackingError(f"offer_evaluations row {row_number}: low fit must be skipped")
        if row["decision"] == "skip" and not row["rejection_reason_code"]:
            raise TrackingError(
                f"offer_evaluations row {row_number}: skipped decision requires a reason code"
            )
        if row.get("policy_version") in {"10", "v10", "11", "v11", "12", "v12"} and row["decision"] == "apply" and row["company_size_gate"] != "pass":
            raise TrackingError(f"offer_evaluations row {row_number}: current policy requires confirmed company-size gate")
        if row.get("policy_version") in {"11", "v11", "12", "v12"} and row["decision"] == "apply" and row["experience_gate"] != "pass":
            raise TrackingError(f"offer_evaluations row {row_number}: current policy requires confirmed experience gate")
        if row["company_size_gate"] == "fail" and row["decision"] != "skip":
            raise TrackingError(
                f"offer_evaluations row {row_number}: failed company-size gate must be skipped"
            )


def validate_applications(rows: list[dict[str, str]]) -> None:
    for row_number, row in enumerate(rows, start=2):
        is_applied = parse_bool(
            row["is_applied"], context=f"applications row {row_number} is_applied"
        )
        retry_allowed = parse_bool(
            row["retry_allowed"], context=f"applications row {row_number} retry_allowed"
        )
        confirmed = row["submission_confirmation_status"] == "confirmed"
        submitted = row["application_status"] == "SUBMITTED"
        if is_applied != (confirmed and submitted and bool(row["submitted_at"])):
            raise TrackingError(
                f"applications row {row_number}: is_applied requires a confirmed submission"
            )
        if row["application_status"] == "SUBMISSION_UNKNOWN":
            if retry_allowed or row["submission_confirmation_status"] != "unknown":
                raise TrackingError(
                    f"applications row {row_number}: ambiguous submission must fail closed"
                )
        capture_complete = row.get("post_application_capture_status") in {"complete", "local_pending_sync"}
        if is_applied and (
            not capture_complete
            or not row.get("post_application_capture_at")
            or not row.get("post_application_capture_version")
        ):
            raise TrackingError(
                f"applications row {row_number}: confirmed submission requires complete post-application capture"
            )
        if row["blocker_type"] in {"captcha", "mfa", "ambiguous_state"} and retry_allowed:
            raise TrackingError(
                f"applications row {row_number}: blocking challenge cannot allow blind retry"
            )


def validate_search_runs(rows: list[dict[str, str]]) -> None:
    for row_number, row in enumerate(rows, start=2):
        expected = MARKET_PRIORITIES[row["target_market"]]
        actual = parse_nonnegative_integer(
            row["market_priority"],
            context=f"search_runs row {row_number} market_priority",
            allow_empty=False,
        )
        if actual != expected:
            raise TrackingError(
                f"search_runs row {row_number}: {row['target_market']} must have priority {expected}"
            )
        boundary = parse_bool(
            row["boundary_detected"], context=f"search_runs row {row_number} boundary_detected"
        )
        if row["run_status"] == "boundary_reached" and not boundary:
            raise TrackingError(
                f"search_runs row {row_number}: boundary_reached requires boundary_detected=true"
            )


def validate_recruiter_actions(
    rows: list[dict[str, str]], applications: dict[str, dict[str, str]]
) -> None:
    for row_number, row in enumerate(rows, start=2):
        if row["action_status"] != "sent":
            continue
        application = applications.get(row["application_id"])
        if not application or application["is_applied"] != "true":
            raise TrackingError(
                f"recruiter_actions row {row_number}: invitation requires confirmed application"
            )
        if not row["sent_at"]:
            raise TrackingError(f"recruiter_actions row {row_number}: sent action needs sent_at")


def validate_foreign_keys(
    contract: dict[str, object], tables: dict[str, list[dict[str, str]]]
) -> None:
    specs = contract["files"]
    for table_name, spec in specs.items():
        for field, target in spec.get("foreign_keys", {}).items():
            target_table, target_field = target.split(".", maxsplit=1)
            allowed = {row[target_field] for row in tables[target_table]}
            for row_number, row in enumerate(tables[table_name], start=2):
                value = row[field]
                if value and value not in allowed:
                    raise TrackingError(
                        f"{table_name} row {row_number}: unknown {field}={value!r}"
                    )


def validate_all(root: Path = REPO_ROOT) -> dict[str, int]:
    contract = load_contract(root / "config" / "job_tracking_contract.json")
    patterns = [re.compile(value) for value in contract["security"]["forbidden_value_patterns"]]
    forbidden_fragments = contract["security"]["forbidden_column_fragments"]
    tables: dict[str, list[dict[str, str]]] = {}
    for table_name, spec in contract["files"].items():
        headers = spec["headers"]
        for header in headers:
            if any(fragment in header.lower() for fragment in forbidden_fragments):
                raise TrackingError(f"{table_name}: forbidden secret-bearing column {header!r}")
        path = root / spec["path"]
        rows = load_csv(path, headers)
        validate_generic_table(table_name, spec, rows, patterns)
        assert_unique(table_name, spec, rows)
        tables[table_name] = rows
    validate_foreign_keys(contract, tables)
    validate_job_offers(tables["job_offers"])
    validate_evaluations(tables["offer_evaluations"])
    validate_applications(tables["applications"])
    validate_search_runs(tables["search_runs"])
    applications = {row["application_id"]: row for row in tables["applications"]}
    validate_recruiter_actions(tables.get("recruiter_actions", []), applications)
    return {name: len(rows) for name, rows in tables.items()}


def legacy_match(
    *, source_platform: str, source_job_id: str, company_name: str, job_title: str,
    location_country: str, root: Path = REPO_ROOT,
) -> tuple[str, str] | None:
    path = root / "data" / "job_application_registry.csv"
    if not path.exists():
        return None
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            same_source_id = (
                bool(source_job_id)
                and row.get("source_job_id", "") == source_job_id
                and slugify(row.get("source", "")) == slugify(source_platform)
            )
            same_fingerprint = (
                not source_job_id
                and slugify(row.get("company", "")) == slugify(company_name)
                and slugify(row.get("title", "")) == slugify(job_title)
                and slugify(row.get("country", "")) == slugify(location_country)
            )
            if same_source_id or same_fingerprint:
                verdict = (
                    "BLOCK_ALREADY_SUBMITTED"
                    if row.get("application_status") == "submitted"
                    else "MATCH_LEGACY"
                )
                return verdict, row.get("canonical_key", "")
    return None


def command_validate(_: argparse.Namespace) -> int:
    counts = validate_all()
    rendered = ", ".join(f"{name}={count}" for name, count in sorted(counts.items()))
    print(f"VALID job tracking contract 1.0.0 | {rendered}")
    return 0


def command_check(args: argparse.Namespace) -> int:
    basis = args.identity_basis
    key = make_dedup_key(
        identity_basis=basis,
        source_platform=args.source_platform,
        source_job_id=args.source_job_id or "",
        ats_requisition_id=args.ats_requisition_id or "",
        canonical_job_url=args.canonical_job_url or "",
        company_domain=args.company_domain or "",
        legal_entity=args.legal_entity or "",
        job_title=args.job_title or "",
        location_country=args.location_country or "",
        location_city=args.location_city or "",
    )
    contract = load_contract()
    spec = contract["files"]["job_offers"]
    offers = load_csv(REPO_ROOT / spec["path"], spec["headers"])
    offer = next((row for row in offers if row["dedup_key"] == key), None)
    if offer:
        applications_spec = contract["files"]["applications"]
        applications = load_csv(
            REPO_ROOT / applications_spec["path"], applications_spec["headers"]
        )
        application = next(
            (row for row in applications if row["offer_id"] == offer["offer_id"]), None
        )
        verdict = (
            "BLOCK_ALREADY_SUBMITTED"
            if application and application["is_applied"] == "true"
            else "MATCH_EXISTING"
        )
        print(f"{verdict} dedup_key={key} offer_id={offer['offer_id']}")
        return 10
    legacy = legacy_match(
        source_platform=args.source_platform,
        source_job_id=args.source_job_id or "",
        company_name=args.company_name or "",
        job_title=args.job_title or "",
        location_country=args.location_country or "",
    )
    if legacy:
        verdict, canonical_key = legacy
        print(f"{verdict} legacy_key={canonical_key}")
        return 10
    print(f"NEW dedup_key={key}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("validate", help="validate all tracking CSVs").set_defaults(
        func=command_validate
    )
    check = subparsers.add_parser("check", help="check one offer before analysis")
    check.add_argument(
        "--identity-basis",
        required=True,
        choices=("source_job_id", "ats_requisition_id", "canonical_url", "content_fingerprint"),
    )
    check.add_argument("--source-platform", required=True)
    check.add_argument("--source-job-id")
    check.add_argument("--ats-requisition-id")
    check.add_argument("--canonical-job-url")
    check.add_argument("--company-domain")
    check.add_argument("--company-name")
    check.add_argument("--legal-entity")
    check.add_argument("--job-title")
    check.add_argument("--location-country")
    check.add_argument("--location-city")
    check.set_defaults(func=command_check)
    return parser


def main() -> int:
    try:
        args = build_parser().parse_args()
        return args.func(args)
    except (OSError, json.JSONDecodeError, TrackingError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
