#!/usr/bin/env python3
"""Idempotently project a confirmed application into every required public CSV."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

try:
    from scripts import job_tracking
    from scripts.github_capture_sync import GitHubCaptureSynchronizer, GitHubSyncError
    from scripts.phase5_workday_cdpq_acceptance import load_pilot
except ImportError:  # pragma: no cover - direct script execution fallback
    import job_tracking  # type: ignore
    from github_capture_sync import GitHubCaptureSynchronizer, GitHubSyncError  # type: ignore
    from phase5_workday_cdpq_acceptance import load_pilot  # type: ignore


REPO_ROOT = Path(__file__).resolve().parents[1]
CAPTURE_CONTRACT = Path("config/post_application_capture_contract.json")
CAPTURE_VERSION = "1.0.0"
TRACKING_TABLES = (
    "job_offers",
    "applications",
    "application_events",
    "application_documents",
)


class PostApplicationCaptureError(ValueError):
    """Raised when a receipt is unsafe, incomplete, or internally inconsistent."""


def utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def stable_id(prefix: str, material: str, length: int = 24) -> str:
    return f"{prefix}-{hashlib.sha256(material.encode('utf-8')).hexdigest()[:length]}"


def empty_row(headers: list[str]) -> dict[str, str]:
    return {header: "" for header in headers}


def upsert(rows: list[dict[str, str]], key: str, row: dict[str, str]) -> None:
    matches = [index for index, item in enumerate(rows) if item.get(key) == row[key]]
    if len(matches) > 1:
        raise PostApplicationCaptureError(f"duplicate {key} prevents post-application capture")
    if matches:
        rows[matches[0]] = row
    else:
        rows.append(row)


def serialize_csv(headers: list[str], rows: list[dict[str, str]]) -> str:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=headers, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def _scan_receipt_for_secrets(receipt: dict[str, object], root: Path) -> None:
    contract = job_tracking.load_contract(root / "config/job_tracking_contract.json")
    patterns = [re.compile(value) for value in contract["security"]["forbidden_value_patterns"]]

    def visit(value: object, path: str) -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                lowered = str(key).casefold()
                if any(fragment in lowered for fragment in contract["security"]["forbidden_column_fragments"]):
                    raise PostApplicationCaptureError(f"receipt contains forbidden field at {path}.{key}")
                visit(item, f"{path}.{key}")
        elif isinstance(value, list):
            for index, item in enumerate(value):
                visit(item, f"{path}[{index}]")
        elif isinstance(value, str):
            for pattern in patterns:
                if pattern.search(value):
                    raise PostApplicationCaptureError(f"receipt contains secret-like material at {path}")

    visit(receipt, "receipt")


def validate_receipt(receipt: dict[str, object], root: Path) -> None:
    required = {
        "schema_version",
        "identity_basis",
        "source_platform",
        "canonical_job_url",
        "application_url",
        "company_name",
        "job_title",
        "location_country",
        "posting_language",
        "application_method",
        "ats_origin",
        "submitted_at",
        "submission_confirmation_status",
        "submission_reference_hash",
        "documents",
    }
    missing = sorted(key for key in required if key not in receipt)
    if missing:
        raise PostApplicationCaptureError(f"receipt fields missing: {missing}")
    if receipt["schema_version"] != CAPTURE_VERSION:
        raise PostApplicationCaptureError("unsupported post-application receipt version")
    if receipt["submission_confirmation_status"] != "confirmed":
        raise PostApplicationCaptureError("only a confirmed submission can be captured")
    job_tracking.validate_datetime(str(receipt["submitted_at"]), context="receipt submitted_at")
    job_tracking.validate_sha256(
        str(receipt["submission_reference_hash"]), context="receipt submission_reference_hash"
    )
    canonical = job_tracking.canonicalize_url(str(receipt["canonical_job_url"]))
    if canonical != receipt["canonical_job_url"]:
        raise PostApplicationCaptureError("canonical_job_url contains tracking data")
    application = urlsplit(str(receipt["application_url"]))
    origin = f"{application.scheme}://{application.netloc}"
    if origin != receipt["ats_origin"] or application.scheme != "https":
        raise PostApplicationCaptureError("application URL and ATS origin do not match")
    if receipt["identity_basis"] == "ats_requisition_id" and not receipt.get("ats_requisition_id"):
        raise PostApplicationCaptureError("ATS requisition identity requires ats_requisition_id")
    if not isinstance(receipt["documents"], list):
        raise PostApplicationCaptureError("documents must be a list")
    for index, document in enumerate(receipt["documents"]):
        if not isinstance(document, dict):
            raise PostApplicationCaptureError(f"document {index} must be an object")
        job_tracking.validate_sha256(
            str(document.get("sha256", "")), context=f"document {index} sha256"
        )
        if not document.get("sha256") or not document.get("filename"):
            raise PostApplicationCaptureError(f"document {index} is incomplete")
    _scan_receipt_for_secrets(receipt, root)


def _load_tracking(root: Path) -> tuple[dict[str, object], dict[str, list[dict[str, str]]]]:
    contract = job_tracking.load_contract(root / "config/job_tracking_contract.json")
    tables: dict[str, list[dict[str, str]]] = {}
    for name, spec in contract["files"].items():
        tables[name] = job_tracking.load_csv(root / spec["path"], spec["headers"])
    return contract, tables


def _offer_row(
    receipt: dict[str, object], headers: list[str], existing: dict[str, str] | None,
    *, offer_id: str, dedup_key: str, captured_at: str,
) -> dict[str, str]:
    row = empty_row(headers)
    if existing:
        row.update(existing)
    row.update({
        "schema_version": job_tracking.SCHEMA_VERSION,
        "offer_id": offer_id,
        "dedup_key": dedup_key,
        "identity_basis": str(receipt["identity_basis"]),
        "source_platform": str(receipt["source_platform"]),
        "source_job_id": str(receipt.get("source_job_id", "")),
        "ats_requisition_id": str(receipt.get("ats_requisition_id", "")),
        "canonical_job_url": str(receipt["canonical_job_url"]),
        "application_url": str(receipt["application_url"]),
        "job_title": str(receipt["job_title"]),
        "company_name": str(receipt["company_name"]),
        "company_domain": str(receipt.get("company_domain", "")),
        "legal_entity": str(receipt.get("legal_entity", "")),
        "parent_group": str(receipt.get("parent_group", "")),
        "employee_band": str(receipt.get("employee_band", "unknown")),
        "industry": str(receipt.get("industry", "")),
        "location_city": str(receipt.get("location_city", "")),
        "location_region": str(receipt.get("location_region", "")),
        "location_country": str(receipt["location_country"]),
        "workplace_type": str(receipt.get("workplace_type", "unknown")),
        "employment_type": str(receipt.get("employment_type", "unknown")),
        "experience_level": str(receipt.get("experience_level", "unknown")),
        "publication_date": str(receipt.get("publication_date", "")),
        "posting_language": str(receipt["posting_language"]),
        "salary_disclosed": str(bool(receipt.get("salary_disclosed", False))).lower(),
        "salary_min": str(receipt.get("salary_min", "")),
        "salary_max": str(receipt.get("salary_max", "")),
        "salary_currency": str(receipt.get("salary_currency", "")),
        "salary_period": str(receipt.get("salary_period", "unknown")),
        "salary_raw": str(receipt.get("salary_raw", "")),
        "listing_status": str(receipt.get("listing_status", "unknown")),
        "first_seen_at": (existing or {}).get("first_seen_at", str(receipt.get("first_seen_at", receipt["submitted_at"]))),
        "last_seen_at": str(receipt.get("last_seen_at", receipt["submitted_at"])),
        "created_at": (existing or {}).get("created_at", captured_at),
        "updated_at": captured_at,
    })
    return row


def _application_row(
    receipt: dict[str, object], headers: list[str], existing: dict[str, str] | None,
    *, application_id: str, offer_id: str, captured_at: str,
) -> dict[str, str]:
    row = empty_row(headers)
    if existing:
        row.update(existing)
    site = urlsplit(str(receipt["application_url"])).netloc.casefold()
    row.update({
        "schema_version": job_tracking.SCHEMA_VERSION,
        "application_id": application_id,
        "offer_id": offer_id,
        "is_applied": "true",
        "application_status": "SUBMITTED",
        "pipeline_stage": "APPLIED",
        "application_method": str(receipt["application_method"]),
        "application_site": site,
        "ats_origin": str(receipt["ats_origin"]),
        "ats_account_key": str(receipt.get("ats_account_key", "")),
        "email_account_key": str(receipt.get("email_account_key", "")),
        "account_state": str(receipt.get("account_state", "unknown")),
        "verification_status": str(receipt.get("verification_status", "not_required")),
        "form_profile_version": str(receipt.get("form_profile_version", "")),
        "form_status": "completed",
        "human_input_required": "false",
        "blocker_type": "none",
        "retry_allowed": "false",
        "checkpoint_stage": "submitted",
        "application_started_at": (existing or {}).get("application_started_at", str(receipt.get("application_started_at", ""))),
        "ready_to_submit_at": (existing or {}).get("ready_to_submit_at", str(receipt.get("ready_to_submit_at", receipt["submitted_at"]))),
        "submitted_at": str(receipt["submitted_at"]),
        "submission_confirmation_status": "confirmed",
        "submission_reference_hash": str(receipt["submission_reference_hash"]),
        "last_action_at": str(receipt["submitted_at"]),
        "next_action": str(receipt.get("next_action", "await_employer_response")),
        "next_action_due_at": str(receipt.get("next_action_due_at", "")),
        "outcome_status": str(receipt.get("outcome_status", "awaiting_response")),
        "response_received_at": str(receipt.get("response_received_at", "")),
        "interview_count": str(receipt.get("interview_count", 0)),
        "last_error_category": "",
        "safe_notes": str(receipt.get("safe_notes", "Captured automatically after confirmed submission.")),
        "updated_at": captured_at,
        "post_application_capture_status": "complete",
        "post_application_capture_at": captured_at,
        "post_application_capture_version": CAPTURE_VERSION,
    })
    return row


def _event_row(
    receipt: dict[str, object], headers: list[str], *, event_id: str,
    application_id: str, offer_id: str, correlation_id: str,
) -> dict[str, str]:
    row = empty_row(headers)
    row.update({
        "schema_version": job_tracking.SCHEMA_VERSION,
        "event_id": event_id,
        "application_id": application_id,
        "offer_id": offer_id,
        "event_type": "submission_confirmed_and_captured",
        "event_at": str(receipt["submitted_at"]),
        "actor_type": "system",
        "from_status": "READY_TO_SUBMIT",
        "to_status": "SUBMITTED",
        "result": "success",
        "safe_error_category": "",
        "metadata_json": json.dumps({
            "application_method": receipt["application_method"],
            "capture_version": CAPTURE_VERSION,
        }, ensure_ascii=False, sort_keys=True, separators=(",", ":")),
        "correlation_id": correlation_id,
    })
    return row


def _document_row(
    document: dict[str, object], headers: list[str], *, document_id: str,
    application_id: str, offer_id: str,
) -> dict[str, str]:
    row = empty_row(headers)
    row.update({
        "schema_version": job_tracking.SCHEMA_VERSION,
        "document_id": document_id,
        "application_id": application_id,
        "offer_id": offer_id,
        "document_type": str(document["document_type"]),
        "language": str(document["language"]),
        "filename": str(document["filename"]),
        "sha256": str(document["sha256"]),
        "source_version": str(document.get("source_version", "")),
        "linkedin_match_status": str(document.get("linkedin_match_status", "unverified")),
        "verified_at": str(document.get("verified_at", "")),
        "storage_reference": str(document.get("storage_reference", "")),
        "document_status": str(document.get("document_status", "uploaded")),
    })
    return row


def _validate_and_commit(
    root: Path,
    contract: dict[str, object],
    tables: dict[str, list[dict[str, str]]],
    additional_outputs: dict[Path, str] | None = None,
) -> None:
    rendered = {
        name: serialize_csv(contract["files"][name]["headers"], tables[name])
        for name in TRACKING_TABLES
    }
    with tempfile.TemporaryDirectory(prefix="post-application-capture-") as directory:
        staging = Path(directory)
        (staging / "config").mkdir(parents=True)
        (staging / "data/job_tracking").mkdir(parents=True)
        (staging / "config/job_tracking_contract.json").write_text(
            (root / "config/job_tracking_contract.json").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        for name, spec in contract["files"].items():
            text = rendered.get(name)
            if text is None:
                text = serialize_csv(spec["headers"], tables[name])
            (staging / spec["path"]).write_text(text, encoding="utf-8", newline="")
        job_tracking.validate_all(staging)

    final_outputs = {
        root / contract["files"][name]["path"]: text for name, text in rendered.items()
    }
    final_outputs.update(additional_outputs or {})
    staged_paths: list[tuple[Path, Path]] = []
    try:
        for target, text in final_outputs.items():
            temporary = target.with_name(f".{target.name}.post-application.tmp")
            temporary.write_text(text, encoding="utf-8", newline="")
            staged_paths.append((temporary, target))
        for temporary, target in staged_paths:
            os.replace(temporary, target)
    finally:
        for temporary, _ in staged_paths:
            temporary.unlink(missing_ok=True)


def _conditional_outputs(receipt: dict[str, object], root: Path) -> dict[Path, str]:
    outputs: dict[Path, str] = {}
    reusable = receipt.get("reusable_answers", [])
    if reusable:
        if not isinstance(reusable, list):
            raise PostApplicationCaptureError("reusable_answers must be a list")
        path = root / "profile/job_application/reusable_form_answers.csv"
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            headers = list(reader.fieldnames or [])
            rows = list(reader)
        expected = [
            "schema_version", "normalized_question_key", "original_question_label",
            "answer_type", "answer", "scope", "source", "user_validated", "verified_at",
        ]
        if headers != expected:
            raise PostApplicationCaptureError("reusable answer CSV header changed")
        for answer in reusable:
            if not isinstance(answer, dict):
                raise PostApplicationCaptureError("reusable answer must be an object")
            row = empty_row(headers)
            row.update({key: str(value) for key, value in answer.items() if key in row})
            row["schema_version"] = row["schema_version"] or job_tracking.SCHEMA_VERSION
            if row["schema_version"] != job_tracking.SCHEMA_VERSION:
                raise PostApplicationCaptureError("reusable answer schema version changed")
            row["verified_at"] = row["verified_at"] or str(receipt["submitted_at"])[:10]
            if (
                not row["normalized_question_key"]
                or not row["answer_type"]
                or not row["scope"]
                or not row["source"]
                or row["user_validated"].casefold() != "true"
            ):
                raise PostApplicationCaptureError("reusable answer is not fully validated")
            matches = [
                index for index, item in enumerate(rows)
                if (item["normalized_question_key"], item["scope"])
                == (row["normalized_question_key"], row["scope"])
            ]
            if len(matches) > 1:
                raise PostApplicationCaptureError("duplicate reusable answer key")
            if matches:
                rows[matches[0]] = row
            else:
                rows.append(row)
        outputs[path] = serialize_csv(headers, rows)

    queue_reference = str(receipt.get("queue_reference", "")).strip()
    if queue_reference:
        path = root / "recherche_emploi/offres/offres_a_postuler.csv"
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            headers = list(reader.fieldnames or [])
            rows = list(reader)
        matches = [row for row in rows if row.get("reference", "").strip() == queue_reference]
        if len(matches) != 1:
            raise PostApplicationCaptureError("queue reference must match exactly one offer")
        matches[0]["queue_status"] = "SOUMISE"
        matches[0]["next_action"] = "Attendre la réponse de l'employeur et enregistrer tout changement de statut."
        outputs[path] = serialize_csv(headers, rows)
    return outputs


def capture_receipt(
    receipt: dict[str, object], root: Path = REPO_ROOT, *, sync_github: bool = True,
    _isolated: bool = False,
) -> dict[str, str]:
    root = root.resolve()
    validate_receipt(receipt, root)
    synchronizer = GitHubCaptureSynchronizer.from_contract(root) if sync_github else None
    if synchronizer is not None and not _isolated:
        config = json.loads((root / CAPTURE_CONTRACT).read_text(encoding="utf-8"))
        if config["github_sync"].get("isolate_capture") is True:
            pending = root / "runtime/private/capture_outbox"
            pending.mkdir(parents=True, exist_ok=True)
            receipt_key = f"{receipt['ats_origin']}|{receipt['canonical_job_url']}|{receipt['submission_reference_hash']}"
            receipt_path = pending / (stable_id("receipt", receipt_key) + ".json")
            receipt_path.write_text(json.dumps(receipt, ensure_ascii=False), encoding="utf-8")
            with synchronizer.isolated_checkout() as checkout:
                result = capture_receipt(receipt, checkout, sync_github=True, _isolated=True)
            receipt_path.unlink()
            return result
    if synchronizer is not None:
        synchronizer.preflight()
    contract, tables = _load_tracking(root)
    identity = {
        "identity_basis": str(receipt["identity_basis"]),
        "source_platform": str(receipt["source_platform"]),
        "source_job_id": str(receipt.get("source_job_id", "")),
        "ats_requisition_id": str(receipt.get("ats_requisition_id", "")),
        "canonical_job_url": str(receipt["canonical_job_url"]),
        "company_domain": str(receipt.get("company_domain", "")),
        "legal_entity": str(receipt.get("legal_entity", "")),
        "job_title": str(receipt["job_title"]),
        "location_country": str(receipt["location_country"]),
        "location_city": str(receipt.get("location_city", "")),
    }
    dedup_key = job_tracking.make_dedup_key(**identity)
    existing_offer = next(
        (row for row in tables["job_offers"] if row["dedup_key"] == dedup_key), None
    )
    offer_id = existing_offer["offer_id"] if existing_offer else stable_id("offer", dedup_key)
    existing_application = next(
        (row for row in tables["applications"] if row["offer_id"] == offer_id), None
    )
    captured_at = utc_now()
    if (
        existing_application
        and existing_application.get("submission_reference_hash")
        == str(receipt["submission_reference_hash"])
        and existing_application.get("post_application_capture_status") in ("complete", "local_pending_sync")
        and existing_application.get("post_application_capture_at")
    ):
        captured_at = existing_application["post_application_capture_at"]
    offer = _offer_row(
        receipt, contract["files"]["job_offers"]["headers"], existing_offer,
        offer_id=offer_id, dedup_key=dedup_key, captured_at=captured_at,
    )
    upsert(tables["job_offers"], "offer_id", offer)

    application_id = (
        existing_application["application_id"]
        if existing_application
        else stable_id("application", offer_id)
    )
    application = _application_row(
        receipt, contract["files"]["applications"]["headers"], existing_application,
        application_id=application_id, offer_id=offer_id, captured_at=captured_at,
    )
    upsert(tables["applications"], "application_id", application)

    correlation_id = stable_id(
        "capture", f"{application_id}|{receipt['submitted_at']}|{CAPTURE_VERSION}"
    )
    event_id = stable_id("event", correlation_id)
    event = _event_row(
        receipt, contract["files"]["application_events"]["headers"],
        event_id=event_id, application_id=application_id, offer_id=offer_id,
        correlation_id=correlation_id,
    )
    upsert(tables["application_events"], "event_id", event)

    for document in receipt["documents"]:
        document_id = stable_id(
            "document",
            f"{application_id}|{document['document_type']}|{document['sha256']}",
        )
        row = _document_row(
            document,
            contract["files"]["application_documents"]["headers"],
            document_id=document_id,
            application_id=application_id,
            offer_id=offer_id,
        )
        upsert(tables["application_documents"], "document_id", row)

    for action in receipt.get("recruiter_actions", []):
        if (not isinstance(action, dict) or set(action) - {"action_id", "action_type", "status", "at"}
                or action.get("action_type") not in {"invitation", "message", "follow_up"}
                or action.get("status") not in {"planned", "sent", "failed", "blocked", "accepted", "replied", "declined"}):
            raise PostApplicationCaptureError("public recruiter action contains unapproved data")
        action_at = str(action.get("at") or receipt["submitted_at"])
        job_tracking.validate_datetime(action_at, context="recruiter action timestamp")
        event = _event_row(receipt, contract["files"]["application_events"]["headers"],
            event_id=stable_id("event", f"{application_id}|{action.get('action_id', '')}|{action_at}|{action['status']}"),
            application_id=application_id, offer_id=offer_id, correlation_id=correlation_id)
        event.update(event_type="recruiter_action_status", event_at=action_at,
                     metadata_json=json.dumps({"action_type": action["action_type"], "status": action["status"]}))
        upsert(tables["application_events"], "event_id", event)

    additional_outputs = _conditional_outputs(receipt, root)
    changed_paths = [contract["files"][name]["path"] for name in TRACKING_TABLES]
    changed_paths.extend(str(path.relative_to(root)).replace("\\", "/") for path in additional_outputs)
    if synchronizer is not None:
        proposed = {root / contract["files"][name]["path"]:
                    serialize_csv(contract["files"][name]["headers"], tables[name])
                    for name in TRACKING_TABLES}
        proposed.update(additional_outputs)
        if all(path.is_file() and path.read_text(encoding="utf-8") == text
               for path, text in proposed.items()):
            result = synchronizer.commit_and_push(sorted(set(changed_paths)), application_id=application_id)
            result.update(offer_id=offer_id, application_id=application_id, event_id=event_id, capture_status="complete")
            return result
        application["post_application_capture_status"] = "local_pending_sync"
    _validate_and_commit(root, contract, tables, additional_outputs)
    result = {
        "offer_id": offer_id,
        "application_id": application_id,
        "event_id": event_id,
        "capture_status": "local_pending_sync" if synchronizer is not None else "complete",
    }
    if synchronizer is not None:
        sync_result = synchronizer.commit_and_push(
            sorted(set(changed_paths)), application_id=application_id
        )
        # Completion is published only after the captured payload was verified remotely.
        application["post_application_capture_status"] = "complete"
        _validate_and_commit(root, contract, tables, additional_outputs)
        sync_result = synchronizer.commit_and_push(sorted(set(changed_paths)), application_id=application_id)
        result["capture_status"] = "complete"
        result.update(sync_result)
    return result


def build_cdpq_receipt(root: Path, report: dict[str, object]) -> dict[str, object]:
    pilot = load_pilot(root / "config/workday_pilots.json")
    if (
        report.get("exact_origin") != pilot.exact_origin
        or report.get("job_requisition_id") != pilot.job_requisition_id
        or report.get("application_submitted") is not True
        or report.get("submission_confirmation_observed") is not True
        or report.get("workflow_stage") != "submitted"
    ):
        raise PostApplicationCaptureError("CDPQ report is not a confirmed matching submission")
    submitted_at = str(report.get("submitted_at_utc") or report.get("checked_at_utc") or "")
    job_tracking.validate_datetime(submitted_at, context="CDPQ report submission time")
    resume = Path("recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf")
    # A replacement canonical PDF is not evidence of what was previously sent.
    # Prefer the upload-time checkpoint, or the immutable confirmed tracking row.
    _, tables = _load_tracking(root)
    offer_ids = {row["offer_id"] for row in tables["job_offers"]
                 if row["ats_requisition_id"] == pilot.job_requisition_id
                 and urlsplit(row["canonical_job_url"]).netloc == urlsplit(pilot.exact_origin).netloc}
    application_ids = {row["application_id"] for row in tables["applications"]
                       if row["offer_id"] in offer_ids and row["submitted_at"] == submitted_at
                       and row["submission_confirmation_status"] == "confirmed"}
    historical_hashes = {row["sha256"] for row in tables["application_documents"]
                         if row["application_id"] in application_ids
                         and row["document_type"] == "resume" and row["language"] == "en"
                         and row["document_status"] == "uploaded"}
    reported_hash = str(report.get("resume_sha256", ""))
    if len(historical_hashes) > 1 or (reported_hash and historical_hashes
                                    and historical_hashes != {reported_hash}):
        raise PostApplicationCaptureError("CDPQ submitted document evidence conflicts")
    resume_hash = reported_hash or next(iter(historical_hashes), "")
    if not re.fullmatch(r"[a-f0-9]{64}", resume_hash):
        raise PostApplicationCaptureError("CDPQ submitted document fingerprint is unavailable")
    canonical_url = job_tracking.canonicalize_url(f"{pilot.exact_origin}{pilot.job_path}")
    confirmation_hash = hashlib.sha256(
        f"{pilot.exact_origin}|{pilot.job_requisition_id}|{submitted_at}|confirmed".encode("utf-8")
    ).hexdigest()
    return {
        "schema_version": CAPTURE_VERSION,
        "identity_basis": "ats_requisition_id",
        "source_platform": "company_site",
        "source_job_id": "",
        "ats_requisition_id": pilot.job_requisition_id,
        "canonical_job_url": canonical_url,
        "application_url": canonical_url,
        "company_name": pilot.employer,
        "legal_entity": pilot.employer,
        "job_title": pilot.job_title,
        "location_city": "Paris",
        "location_region": "Île-de-France",
        "location_country": "France",
        "posting_language": "en",
        "employee_band": "unknown",
        "workplace_type": "unknown",
        "employment_type": "unknown",
        "experience_level": "unknown",
        "salary_disclosed": False,
        "salary_period": "unknown",
        "listing_status": "unknown",
        "application_method": "company_ats",
        "ats_origin": pilot.exact_origin,
        "ats_account_key": "workday:cdpq",
        "email_account_key": "outlook:candidate",
        "account_state": "authenticated",
        "verification_status": "completed",
        "form_profile_version": "2026-10-08",
        "first_seen_at": "2026-10-07",
        "submitted_at": submitted_at,
        "submission_confirmation_status": "confirmed",
        "submission_reference_hash": confirmation_hash,
        "next_action": "await_employer_response",
        "outcome_status": "awaiting_response",
        "safe_notes": "Captured automatically from the secret-free CDPQ confirmation report.",
        "documents": [{
            "document_type": "resume",
            "language": "en",
            "filename": resume.name,
            "sha256": resume_hash,
            "source_version": "canonical_resume_pdf",
            "linkedin_match_status": "matched",
            "verified_at": submitted_at,
            "storage_reference": "recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf",
            "document_status": "uploaded",
        }],
    }


def capture_cdpq_submission(
    root: Path, report: dict[str, object], *, sync_github: bool = True
) -> dict[str, str]:
    return capture_receipt(
        build_cdpq_receipt(root.resolve(), report),
        root.resolve(),
        sync_github=sync_github,
    )


def inventory(root: Path = REPO_ROOT) -> list[dict[str, str]]:
    payload = json.loads((root / CAPTURE_CONTRACT).read_text(encoding="utf-8"))
    return list(payload["csv_inventory"])


def reconcile_pending(root: Path = REPO_ROOT) -> list[dict[str, str]]:
    """Replay only captured confirmation receipts; never reopen the ATS."""
    paths = sorted((root / "runtime/private/capture_outbox").glob("receipt-*.json"))
    return [capture_receipt(json.loads(path.read_text(encoding="utf-8")), root) for path in paths]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    generic = subparsers.add_parser("capture", help="capture a generic secret-free receipt")
    generic.add_argument("--receipt", required=True)
    cdpq = subparsers.add_parser("reconcile-cdpq", help="capture an existing confirmed CDPQ report")
    cdpq.add_argument("--report", required=True)
    subparsers.add_parser("inventory", help="print the versioned CSV inventory and update policy")
    subparsers.add_parser("reconcile-pending", help="replay private pending receipts without ATS actions")
    return parser


def main(argv: list[str] | None = None) -> int:
    try:
        args = build_parser().parse_args(argv)
        if args.command == "inventory":
            print(json.dumps(inventory(), ensure_ascii=False, indent=2))
            return 0
        if args.command == "reconcile-pending":
            print(json.dumps(reconcile_pending(), sort_keys=True))
            return 0
        path = Path(args.receipt if args.command == "capture" else args.report)
        if not path.is_absolute():
            path = REPO_ROOT / path
        payload = json.loads(path.read_text(encoding="utf-8"))
        result = (
            capture_receipt(payload, sync_github=True)
            if args.command == "capture"
            else capture_cdpq_submission(REPO_ROOT, payload, sync_github=True)
        )
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except (
        OSError,
        json.JSONDecodeError,
        job_tracking.TrackingError,
        PostApplicationCaptureError,
        GitHubSyncError,
    ) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
