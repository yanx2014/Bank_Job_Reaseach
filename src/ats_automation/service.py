from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from .database import DatabaseError, WorkflowDatabase
from .enums import ApplicationState, EventType
from .idempotency import canonical_job_key
from .models import JobOffer
from .state_machine import validate_transition


class WorkflowError(RuntimeError):
    pass


LEGACY_STATE_MAP = {
    "not_started": ApplicationState.DISCOVERED,
    "form_in_progress": ApplicationState.PREPARING,
    "awaiting_approval": ApplicationState.APPROVAL_PENDING,
    "submitted": ApplicationState.SUBMITTED,
    "blocked": ApplicationState.BLOCKED,
    "skipped": ApplicationState.WITHDRAWN,
    "out_of_scope": ApplicationState.WITHDRAWN,
}


class WorkflowService:
    def __init__(self, database: WorkflowDatabase) -> None:
        self.database = database

    def initialize(self) -> None:
        self.database.initialize()

    def register_job(self, offer: JobOffer) -> tuple[str, bool]:
        key = canonical_job_key(
            offer.source,
            offer.source_job_id,
            offer.employer,
            offer.title,
            offer.country,
        )
        inserted = self.database.insert_job(key, offer)
        return key, inserted

    def transition(
        self,
        job_key: str,
        target: ApplicationState,
        *,
        reason: str,
    ) -> None:
        if target in {ApplicationState.SUBMITTING, ApplicationState.SUBMITTED}:
            raise WorkflowError(
                "submission states require begin_submission or confirm_submission"
            )
        current = self._require_job(job_key).state
        validate_transition(current, target)
        self.database.transition_job(
            job_key,
            current,
            target,
            payload={"reason": reason},
        )

    def request_submission_approval(self, job_key: str, ttl_minutes: int = 30) -> str:
        if ttl_minutes < 1 or ttl_minutes > 120:
            raise WorkflowError("approval lifetime must be between 1 and 120 minutes")
        current = self._require_job(job_key).state
        validate_transition(current, ApplicationState.APPROVAL_PENDING)
        expires_at = (
            datetime.now(UTC) + timedelta(minutes=ttl_minutes)
        ).replace(microsecond=0).isoformat().replace("+00:00", "Z")
        return self.database.create_approval(job_key, expires_at)

    def approve_submission(self, approval_id: str) -> None:
        self.database.approve(approval_id)

    def begin_submission(self, job_key: str, approval_id: str) -> None:
        job = self._require_job(job_key)
        if job.state is not ApplicationState.APPROVAL_PENDING:
            raise WorkflowError("job is not awaiting submission approval")
        self.database.consume_approval(approval_id, job_key)

    def confirm_submission(self, job_key: str, evidence_reference: str) -> None:
        job = self._require_job(job_key)
        validate_transition(job.state, ApplicationState.SUBMITTED)
        self.database.transition_job(
            job_key,
            job.state,
            ApplicationState.SUBMITTED,
            payload={"evidence_reference": evidence_reference},
        )

    def import_legacy_registry(self, path: str | Path) -> tuple[int, int]:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        records = payload.get("records")
        if not isinstance(records, list):
            raise WorkflowError("legacy registry must contain a records array")
        inserted = 0
        existing = 0
        for record in records:
            if not isinstance(record, dict):
                raise WorkflowError("legacy registry records must be objects")
            state = LEGACY_STATE_MAP.get(str(record.get("application_status", "")))
            if state is None:
                raise WorkflowError(
                    f"unsupported legacy application_status: {record.get('application_status')!r}"
                )
            offer = JobOffer(
                source=str(record.get("source", "")),
                source_job_id=str(record.get("source_job_id", "")),
                source_url=str(record.get("source_url", "")),
                employer=str(record.get("company", "")),
                title=str(record.get("title", "")),
                country=str(record.get("country", "")),
                application_url=str(record.get("external_application_url", "")),
                ats_platform=str(record.get("ats_platform", "unknown")),
                language=str(record.get("offer_language", "unknown")),
                metadata={
                    "legacy_record_id": str(record.get("record_id", "")),
                    "screening_status": str(record.get("screening_status", "")),
                    "decision_reason": str(record.get("decision_reason", "")),
                    "internship_flag": bool(record.get("internship_flag", False)),
                    "skill_match_count": int(record.get("skill_match_count", 0)),
                    "experience_gate": str(record.get("experience_gate", "")),
                    "language_gate": str(record.get("language_gate", "")),
                },
            )
            key = canonical_job_key(
                offer.source,
                offer.source_job_id,
                offer.employer,
                offer.title,
                offer.country,
            )
            was_inserted = self.database.insert_job(
                key,
                offer,
                initial_state=state,
                event_type=EventType.LEGACY_IMPORTED,
                event_payload={"legacy_application_status": record["application_status"]},
            )
            inserted += int(was_inserted)
            existing += int(not was_inserted)
        return inserted, existing

    @staticmethod
    def field_fingerprint(
        ats_platform: str,
        employer_domain: str,
        normalized_label: str,
        input_type: str,
        options: tuple[str, ...] = (),
    ) -> tuple[str, str]:
        options_hash = hashlib.sha256(
            json.dumps(options, ensure_ascii=False, separators=(",", ":")).encode()
        ).hexdigest()[:16]
        material: dict[str, Any] = {
            "ats_platform": ats_platform.strip().lower(),
            "employer_domain": employer_domain.strip().lower(),
            "normalized_label": " ".join(normalized_label.lower().split()),
            "input_type": input_type.strip().lower(),
            "options_hash": options_hash,
        }
        fingerprint = hashlib.sha256(
            json.dumps(material, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        return fingerprint, options_hash

    def _require_job(self, job_key: str):
        job = self.database.get_job(job_key)
        if job is None:
            raise DatabaseError(f"job not found: {job_key}")
        return job
