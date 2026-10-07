from __future__ import annotations

import csv
import json
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Iterable
from urllib.parse import urlsplit


CONFIG_PATH = Path("config/cdpq_pilot_orchestrator.json")
STATUS_REPORT_NAME = "phase5_cdpq_pilot_status.json"
MISSING_FIELDS_NAME = "phase5_cdpq_missing_profile_fields.csv"
PRIVATE_CATALOG_COLUMNS = {
    "normalized_question_key",
    "ats_domain",
    "secure_value_reference",
    "user_validated",
}
PRIVATE_MAPPING_COLUMNS = {"field_fingerprint", "answer_key"}
FORBIDDEN_METADATA_TERMS = {
    "password",
    "passwd",
    "secret",
    "token",
    "cookie",
    "session",
    "verification_code",
    "reset_link",
}


class PilotOrchestratorError(RuntimeError):
    pass


@dataclass(frozen=True)
class AnswerReference:
    answer_key: str
    ats_domain: str
    validated: bool
    has_secure_reference: bool


def _load_json(path: Path, category: str) -> dict[str, object]:
    if not path.is_file():
        raise PilotOrchestratorError(f"{category}_missing")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise PilotOrchestratorError(f"{category}_unreadable") from exc
    if not isinstance(payload, dict):
        raise PilotOrchestratorError(f"{category}_invalid")
    return payload


def _validate_config(config: dict[str, object]) -> None:
    pilot = config.get("pilot")
    reports = config.get("reports")
    rules = config.get("field_rules")
    if not isinstance(pilot, dict) or not isinstance(reports, dict):
        raise PilotOrchestratorError("orchestrator_config_invalid")
    if not isinstance(rules, list) or not rules:
        raise PilotOrchestratorError("field_rules_missing")
    if pilot.get("application_language") not in {"fr", "en"}:
        raise PilotOrchestratorError("application_language_invalid")
    expected_document = (
        "CV_Yann-Emmanuel_BROU.pdf"
        if pilot["application_language"] == "fr"
        else "Resume_Yann-Emmanuel_BROU.pdf"
    )
    if pilot.get("canonical_document_name") != expected_document:
        raise PilotOrchestratorError("canonical_document_language_mismatch")


def _validate_gate_report(
    payload: dict[str, object],
    *,
    exact_origin: str,
    requisition_id: str,
    required_stage: str | None = None,
) -> None:
    if (
        payload.get("status") != "PASS"
        or payload.get("exact_origin") != exact_origin
        or payload.get("job_requisition_id") != requisition_id
        or payload.get("application_submitted") is not False
    ):
        raise PilotOrchestratorError("gate_report_precondition_failed")
    if required_stage is not None and payload.get("workflow_stage") != required_stage:
        raise PilotOrchestratorError("gate_report_stage_changed")


def _validate_field_metadata(payload: dict[str, object]) -> list[dict[str, object]]:
    fields = payload.get("field_metadata")
    if payload.get("field_values_read") is not False or not isinstance(fields, list):
        raise PilotOrchestratorError("field_metadata_not_secret_free")
    safe_fields: list[dict[str, object]] = []
    fingerprints: set[str] = set()
    for raw in fields:
        if not isinstance(raw, dict):
            raise PilotOrchestratorError("field_metadata_invalid")
        allowed = {
            "field_index",
            "field_fingerprint",
            "label",
            "normalized_label",
            "input_type",
            "required",
            "autocomplete",
            "mapping_status",
            "answer_key",
        }
        if set(raw) - allowed:
            raise PilotOrchestratorError("field_metadata_contains_unexpected_keys")
        fingerprint = str(raw.get("field_fingerprint", ""))
        normalized_label = str(raw.get("normalized_label", "")).casefold()
        input_type = str(raw.get("input_type", "")).casefold()
        if not fingerprint or fingerprint in fingerprints:
            raise PilotOrchestratorError("field_fingerprint_invalid")
        if input_type == "password" or any(
            term in normalized_label for term in FORBIDDEN_METADATA_TERMS
        ):
            raise PilotOrchestratorError("secret_bearing_field_unexpected")
        fingerprints.add(fingerprint)
        safe_fields.append(raw)
    return safe_fields


def _read_private_catalog(path: Path) -> list[AnswerReference]:
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or not PRIVATE_CATALOG_COLUMNS.issubset(
            set(reader.fieldnames)
        ):
            raise PilotOrchestratorError("private_answer_catalog_schema_invalid")
        references: list[AnswerReference] = []
        for row in reader:
            references.append(
                AnswerReference(
                    answer_key=(row.get("normalized_question_key") or "").strip(),
                    ats_domain=(row.get("ats_domain") or "").strip().casefold(),
                    validated=(row.get("user_validated") or "").strip().casefold()
                    in {"true", "1", "yes"},
                    has_secure_reference=bool(
                        (row.get("secure_value_reference") or "").strip()
                    ),
                )
            )
    return references


def _read_private_mappings(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or not PRIVATE_MAPPING_COLUMNS.issubset(
            set(reader.fieldnames)
        ):
            raise PilotOrchestratorError("private_field_mapping_schema_invalid")
        mappings: dict[str, str] = {}
        for row in reader:
            fingerprint = (row.get("field_fingerprint") or "").strip()
            answer_key = (row.get("answer_key") or "").strip()
            if not fingerprint or not answer_key:
                raise PilotOrchestratorError("private_field_mapping_invalid")
            if fingerprint in mappings and mappings[fingerprint] != answer_key:
                raise PilotOrchestratorError("private_field_mapping_ambiguous")
            mappings[fingerprint] = answer_key
    return mappings


def _mapping_for_field(
    field: dict[str, object], rules: Iterable[dict[str, object]]
) -> str:
    normalized_label = str(field.get("normalized_label", "")).casefold()
    autocomplete = str(field.get("autocomplete", "")).casefold()
    matches: set[str] = set()
    for rule in rules:
        aliases = {str(item).casefold() for item in rule.get("aliases", [])}
        autocomplete_values = {
            str(item).casefold() for item in rule.get("autocomplete", [])
        }
        if normalized_label in aliases or (
            autocomplete and autocomplete in autocomplete_values
        ):
            matches.add(str(rule.get("answer_key", "")))
    matches.discard("")
    if len(matches) > 1:
        raise PilotOrchestratorError("field_rule_ambiguous")
    return next(iter(matches), "")


def _reference_status(
    references: list[AnswerReference], *, answer_key: str, exact_domain: str
) -> str:
    normalized_origin = exact_domain.casefold().rstrip("/")
    hostname = (urlsplit(normalized_origin).hostname or "").casefold()
    exact_scopes = {normalized_origin, hostname}
    exact_scopes.discard("")
    matches = [
        reference
        for reference in references
        if reference.answer_key == answer_key
        and reference.ats_domain in {"", "*", *exact_scopes}
    ]
    exact = [reference for reference in matches if reference.ats_domain in exact_scopes]
    selected = exact or [reference for reference in matches if reference.ats_domain in {"", "*"}]
    if len(selected) > 1:
        return "ambiguous_private_answer"
    if not selected:
        return "missing_private_answer"
    reference = selected[0]
    if not reference.validated:
        return "answer_not_user_validated"
    if not reference.has_secure_reference:
        return "secure_reference_missing"
    return "ready"


def _load_candidate_answers(path: Path) -> dict[str, object]:
    profile = _load_json(path, "candidate_profile")
    answers = profile.get("answers")
    if not isinstance(answers, dict):
        raise PilotOrchestratorError("candidate_profile_schema_invalid")
    return answers


def _profile_status(answers: dict[str, object], answer_key: str) -> str:
    answer = answers.get(answer_key)
    if answer is None:
        return "missing_profile_answer"
    if not isinstance(answer, dict):
        raise PilotOrchestratorError("candidate_answer_schema_invalid")
    if answer.get("status") == "missing" or answer.get("value") is None:
        return "missing_profile_answer"
    if answer.get("status") != "verified" or not isinstance(
        answer.get("scope"), str
    ):
        return "unverified_profile_answer"
    if answer_key == "contact.location" and answer["scope"] != "general_location_field_only":
        return "profile_scope_mismatch"
    if answer_key == "contact.address_line_1" and answer["scope"] != "street_field_only":
        return "profile_scope_mismatch"
    return "ready_profile"


def classify_fields(
    fields: list[dict[str, object]],
    *,
    rules: list[dict[str, object]],
    references: list[AnswerReference],
    exact_domain: str,
    private_mappings: dict[str, str] | None = None,
    candidate_answers: dict[str, object] | None = None,
) -> list[dict[str, object]]:
    private_mappings = private_mappings or {}
    candidate_answers = candidate_answers or {}
    decisions: list[dict[str, object]] = []
    for field in fields:
        answer_key = private_mappings.get(
            str(field["field_fingerprint"]), _mapping_for_field(field, rules)
        )
        required = bool(field.get("required", False))
        if answer_key:
            profile_status = _profile_status(candidate_answers, answer_key)
            private_status = _reference_status(
                references, answer_key=answer_key, exact_domain=exact_domain
            )
            if profile_status == "ready_profile" and private_status != "missing_private_answer":
                status = "candidate_source_conflict_review"
            elif profile_status == "ready_profile":
                status = profile_status
            elif private_status == "ready":
                status = "ready_private"
            elif profile_status in {"unverified_profile_answer", "profile_scope_mismatch"}:
                status = profile_status
            else:
                status = private_status
        else:
            status = "decision_required"
        if not required and status in {"decision_required", "missing_private_answer"}:
            status = "omit_optional"
        decisions.append(
            {
                "field_fingerprint": field["field_fingerprint"],
                "label": field["label"],
                "input_type": field["input_type"],
                "required": required,
                "answer_key": answer_key,
                "status": status,
            }
        )
    return decisions


def _write_missing_fields(path: Path, decisions: list[dict[str, object]]) -> None:
    settled = {"ready_profile", "ready_private", "omit_optional"}
    missing = [item for item in decisions if item["status"] not in settled]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "field_fingerprint",
                "label",
                "input_type",
                "required",
                "answer_key",
                "reason",
            ],
        )
        writer.writeheader()
        for item in missing:
            writer.writerow(
                {
                    "field_fingerprint": item["field_fingerprint"],
                    "label": item["label"],
                    "input_type": item["input_type"],
                    "required": str(item["required"]).lower(),
                    "answer_key": item["answer_key"],
                    "reason": item["status"],
                }
            )


def run_orchestrator(repo_root: Path) -> dict[str, object]:
    config = _load_json(repo_root / CONFIG_PATH, "orchestrator_config")
    _validate_config(config)
    pilot = config["pilot"]
    reports = config["reports"]
    exact_origin = str(pilot["exact_origin"])
    requisition_id = str(pilot["job_requisition_id"])
    runtime = repo_root / "runtime"
    runtime.mkdir(parents=True, exist_ok=True)

    account_report = _load_json(
        runtime / str(reports["account_verification"]), "account_verification_report"
    )
    if (
        account_report.get("status") != "PASS"
        or account_report.get("application_submitted") is not False
        or account_report.get("resolution") != "already_verified"
    ):
        raise PilotOrchestratorError("account_not_verified")

    inventory_report = _load_json(
        runtime / str(reports["authenticated_inventory"]),
        "authenticated_inventory_report",
    )
    _validate_gate_report(
        inventory_report,
        exact_origin=exact_origin,
        requisition_id=requisition_id,
        required_stage="my_information",
    )

    metadata_report = _load_json(
        runtime / str(reports["field_metadata"]), "field_metadata_report"
    )
    _validate_gate_report(
        metadata_report,
        exact_origin=exact_origin,
        requisition_id=requisition_id,
        required_stage="my_information",
    )
    fields = _validate_field_metadata(metadata_report)
    references = _read_private_catalog(
        runtime / str(config["private_answer_catalog"])
    )
    private_mappings = _read_private_mappings(
        runtime / str(config["private_field_mappings"])
    )
    candidate_answers = _load_candidate_answers(
        repo_root / str(config["candidate_profile"])
    )
    decisions = classify_fields(
        fields,
        rules=config["field_rules"],
        references=references,
        exact_domain=exact_origin.casefold(),
        private_mappings=private_mappings,
        candidate_answers=candidate_answers,
    )

    ready_count = sum(
        item["status"] in {"ready_profile", "ready_private"} for item in decisions
    )
    omitted_count = sum(item["status"] == "omit_optional" for item in decisions)
    settled = {"ready_profile", "ready_private", "omit_optional"}
    unresolved = [item for item in decisions if item["status"] not in settled]
    missing_required = [item for item in unresolved if item["required"]]
    checkpoint = "ready_for_controlled_fill" if not unresolved else "profile_input_required"
    status = {
        "schema_version": "1.0.0",
        "checked_at_utc": datetime.now(UTC).isoformat(),
        "status": "PASS",
        "checkpoint": checkpoint,
        "exact_origin": exact_origin,
        "job_requisition_id": requisition_id,
        "application_language": pilot["application_language"],
        "canonical_document_name": pilot["canonical_document_name"],
        "field_count": len(decisions),
        "ready_field_count": ready_count,
        "omitted_optional_count": omitted_count,
        "unresolved_field_count": len(unresolved),
        "missing_required_count": len(missing_required),
        "field_decisions": decisions,
        "field_values_read": False,
        "personal_data_entered": False,
        "resume_uploaded": False,
        "application_submitted": False,
        "next_action": (
            "run_controlled_fill_gate"
            if checkpoint == "ready_for_controlled_fill"
            else "complete_private_answer_catalog_and_field_mapping"
        ),
    }
    (runtime / STATUS_REPORT_NAME).write_text(
        json.dumps(status, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    _write_missing_fields(runtime / MISSING_FIELDS_NAME, decisions)
    return status


def main() -> int:
    print("=" * 60)
    print("Phase 5 CDPQ resumable pilot orchestrator")
    print("=" * 60)
    print("This runner reuses successful local Gate reports and classifies fields.")
    print("It does not read field values, fill the form, upload a CV, or submit.")
    try:
        status = run_orchestrator(Path(__file__).resolve().parents[1])
    except PilotOrchestratorError as exc:
        print(f"BLOCKED: {exc}")
        print("No personal data was entered and no application was submitted.")
        return 1

    print()
    print("SUCCESS: Existing Phase 5 checkpoints were consolidated.")
    print(f"Checkpoint: {status['checkpoint']}")
    print(f"Fields ready: {status['ready_field_count']}/{status['field_count']}")
    print(f"Optional fields omitted: {status['omitted_optional_count']}")
    print(f"Unresolved fields: {status['unresolved_field_count']}")
    print(f"Missing required fields: {status['missing_required_count']}")
    unresolved = [
        item for item in status["field_decisions"]
        if item["status"] not in {"ready_profile", "ready_private", "omit_optional"}
    ]
    for item in unresolved:
        print(
            "  - "
            f"{item['label']} | required={str(item['required']).lower()} | "
            f"reason={item['status']}"
        )
    print(f"Document selected by offer language: {status['canonical_document_name']}")
    print(f"Next action: {status['next_action']}")
    print("No field value was read and no application was submitted.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
