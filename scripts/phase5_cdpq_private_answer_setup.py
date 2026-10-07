from __future__ import annotations

import csv
import getpass
import hashlib
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Callable


APPROVAL_PHRASE = "APPROVE CDPQ PRIVATE ANSWER SETUP"
CONFIG_PATH = Path("config/cdpq_pilot_orchestrator.json")
MISSING_FIELDS_NAME = "phase5_cdpq_missing_profile_fields.csv"
KEYRING_SERVICE = "ats-automation-form-answer"
CATALOG_COLUMNS = [
    "schema_version",
    "answer_id",
    "normalized_question_key",
    "original_question_label",
    "ats_domain",
    "answer_type",
    "secure_value_reference",
    "source",
    "confidence",
    "user_validated",
    "first_seen_at",
    "last_used_at",
    "use_count",
    "profile_version",
]
MAPPING_COLUMNS = ["schema_version", "field_fingerprint", "answer_key"]
ANSWER_KEY_PATTERN = re.compile(r"^[a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+$")


class PrivateAnswerSetupError(RuntimeError):
    pass


def _load_json(path: Path) -> dict[str, object]:
    if not path.is_file():
        raise PrivateAnswerSetupError("orchestrator_config_missing")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise PrivateAnswerSetupError("orchestrator_config_unreadable") from exc
    if not isinstance(payload, dict):
        raise PrivateAnswerSetupError("orchestrator_config_invalid")
    return payload


def _read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    if not path.is_file():
        raise PrivateAnswerSetupError(f"{path.name}_missing")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise PrivateAnswerSetupError(f"{path.name}_schema_invalid")
        return list(reader.fieldnames), [dict(row) for row in reader]


def _read_existing(path: Path, expected_columns: list[str]) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    columns, rows = _read_csv(path)
    if not set(expected_columns).issubset(columns):
        raise PrivateAnswerSetupError(f"{path.name}_schema_invalid")
    return rows


def _write_csv(path: Path, columns: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def _configured_answer_keys(config: dict[str, object]) -> list[str]:
    rules = config.get("field_rules")
    if not isinstance(rules, list):
        raise PrivateAnswerSetupError("field_rules_missing")
    keys = sorted(
        {
            str(rule.get("answer_key", "")).strip()
            for rule in rules
            if isinstance(rule, dict)
        }
    )
    keys = [key for key in keys if ANSWER_KEY_PATTERN.fullmatch(key)]
    if not keys:
        raise PrivateAnswerSetupError("answer_keys_missing")
    return keys


def _choose_answer_key(
    field: dict[str, str],
    *,
    allowed_keys: list[str],
    choose_fn: Callable[[str], str],
) -> str:
    existing = field.get("answer_key", "").strip()
    if existing:
        if not ANSWER_KEY_PATTERN.fullmatch(existing):
            raise PrivateAnswerSetupError("answer_key_invalid")
        return existing
    print("Choose the meaning of this field:")
    for index, answer_key in enumerate(allowed_keys, start=1):
        print(f"  {index}. {answer_key}")
    print("  C. Create a private custom key for this exact field")
    choice = choose_fn("Selection: ").strip()
    if choice.casefold() == "c":
        fingerprint = field.get("field_fingerprint", "").strip()
        if not fingerprint:
            raise PrivateAnswerSetupError("field_fingerprint_missing")
        return f"custom.{fingerprint.casefold()}"
    try:
        selected = allowed_keys[int(choice) - 1]
    except (ValueError, IndexError) as exc:
        raise PrivateAnswerSetupError("answer_key_selection_invalid") from exc
    return selected


def _normalize_value(raw: str, answer_type: str) -> str:
    if answer_type.casefold() == "checkbox":
        normalized = raw.strip().casefold()
        if normalized in {"yes", "y", "true", "1", "oui", "o"}:
            return "true"
        if normalized in {"no", "n", "false", "0", "non"}:
            return "false"
        raise PrivateAnswerSetupError("checkbox_answer_invalid")
    return raw.strip()


def _store_in_keyring(reference_id: str, value: str) -> None:
    try:
        import keyring

        keyring.set_password(KEYRING_SERVICE, reference_id, value)
        if keyring.get_password(KEYRING_SERVICE, reference_id) is None:
            raise PrivateAnswerSetupError("keyring_write_not_confirmed")
    except PrivateAnswerSetupError:
        raise
    except Exception as exc:
        raise PrivateAnswerSetupError("keyring_write_failed") from exc


def configure_private_answers(
    repo_root: Path,
    *,
    secret_input_fn: Callable[[str], str] = getpass.getpass,
    choose_fn: Callable[[str], str] = input,
    store_fn: Callable[[str, str], None] = _store_in_keyring,
) -> dict[str, int]:
    config = _load_json(repo_root / CONFIG_PATH)
    pilot = config.get("pilot")
    if not isinstance(pilot, dict):
        raise PrivateAnswerSetupError("pilot_config_invalid")
    exact_origin = str(pilot.get("exact_origin", "")).strip().casefold()
    if not exact_origin.startswith("https://"):
        raise PrivateAnswerSetupError("pilot_origin_invalid")

    runtime = repo_root / "runtime"
    columns, missing = _read_csv(runtime / MISSING_FIELDS_NAME)
    required_columns = {
        "field_fingerprint",
        "label",
        "input_type",
        "required",
        "answer_key",
        "reason",
    }
    if not required_columns.issubset(columns):
        raise PrivateAnswerSetupError("missing_fields_schema_invalid")
    allowed_keys = _configured_answer_keys(config)
    private_catalog = runtime / str(config["private_answer_catalog"])
    private_mappings = runtime / str(config["private_field_mappings"])
    catalog_rows = _read_existing(private_catalog, CATALOG_COLUMNS)
    mapping_rows = _read_existing(private_mappings, MAPPING_COLUMNS)
    configured = 0
    skipped_optional = 0

    for field in missing:
        label = " ".join(field.get("label", "").split())[:240]
        fingerprint = field.get("field_fingerprint", "").strip()
        required = field.get("required", "").strip().casefold() == "true"
        answer_type = field.get("input_type", "").strip().casefold() or "text"
        if not label or not fingerprint:
            raise PrivateAnswerSetupError("field_metadata_invalid")
        print()
        print(f"Field: {label}")
        print(f"Type: {answer_type} | Required: {str(required).lower()}")
        answer_key = _choose_answer_key(
            field, allowed_keys=allowed_keys, choose_fn=choose_fn
        )
        prompt = "Enter the answer (hidden; leave empty to skip an optional field): "
        value = _normalize_value(secret_input_fn(prompt), answer_type)
        if not value:
            if required:
                raise PrivateAnswerSetupError("required_answer_missing")
            skipped_optional += 1
            continue

        reference_id = hashlib.sha256(
            f"{exact_origin}\n{answer_key}".encode("utf-8")
        ).hexdigest()[:24]
        store_fn(reference_id, value)
        secure_reference = f"keyring://{KEYRING_SERVICE}/{reference_id}"
        now = datetime.now(UTC).isoformat()
        existing = next(
            (
                row
                for row in catalog_rows
                if row.get("normalized_question_key") == answer_key
                and row.get("ats_domain", "").casefold() == exact_origin
            ),
            None,
        )
        new_row = {
            "schema_version": "1.0.0",
            "answer_id": reference_id,
            "normalized_question_key": answer_key,
            "original_question_label": label,
            "ats_domain": exact_origin,
            "answer_type": answer_type,
            "secure_value_reference": secure_reference,
            "source": "user_terminal",
            "confidence": "1.0",
            "user_validated": "true",
            "first_seen_at": existing.get("first_seen_at", now) if existing else now,
            "last_used_at": existing.get("last_used_at", "") if existing else "",
            "use_count": existing.get("use_count", "0") if existing else "0",
            "profile_version": "1",
        }
        if existing is None:
            catalog_rows.append(new_row)
        else:
            existing.update(new_row)

        mapping = next(
            (
                row
                for row in mapping_rows
                if row.get("field_fingerprint") == fingerprint
            ),
            None,
        )
        mapping_row = {
            "schema_version": "1.0.0",
            "field_fingerprint": fingerprint,
            "answer_key": answer_key,
        }
        if mapping is None:
            mapping_rows.append(mapping_row)
        else:
            mapping.update(mapping_row)
        configured += 1

    _write_csv(private_catalog, CATALOG_COLUMNS, catalog_rows)
    _write_csv(private_mappings, MAPPING_COLUMNS, mapping_rows)
    return {"configured": configured, "skipped_optional": skipped_optional}


def main() -> int:
    print("=" * 60)
    print("Phase 5 CDPQ private answer setup")
    print("=" * 60)
    print("Answers are hidden and stored in Windows Credential Manager.")
    print("Private CSV files contain references only and remain outside Git.")
    print("No browser or ATS website is accessed.")
    print()
    approval = input(f"Type {APPROVAL_PHRASE} to continue: ").strip()
    if approval != APPROVAL_PHRASE:
        print("CANCELLED: The exact setup approval was not provided.")
        return 2
    try:
        result = configure_private_answers(Path(__file__).resolve().parents[1])
    except PrivateAnswerSetupError as exc:
        print(f"FAILED: {exc}")
        print("No answer value was printed or written to Git.")
        return 1
    print()
    print("SUCCESS: Private application answers were configured securely.")
    print(f"Fields configured: {result['configured']}")
    print(f"Optional fields skipped: {result['skipped_optional']}")
    print("Answer values returned: no")
    print("ATS website accessed: no")
    print("Application submitted: no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
