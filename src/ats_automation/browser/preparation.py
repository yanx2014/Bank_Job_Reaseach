from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from urllib.parse import urlparse

from ..adapters import (
    GreenhouseAdapter,
    StructuredFormAdapter,
    SuccessFactorsAdapter,
    WorkdayAdapter,
    WorkdayStage,
)
from ..adapters.base import FormSnapshot, ValidationIssue
from ..database import DatabaseError, WorkflowDatabase
from ..enums import ApplicationState, EventType
from ..models import BrowserCheckpoint
from ..security import assert_no_secrets
from ..service import WorkflowService
from .contracts import BrowserPagePort


class BrowserPreparationError(RuntimeError):
    pass


class BrowserPreparationStatus(StrEnum):
    PREPARED = "prepared"
    ALREADY_PREPARED = "already_prepared"
    AUTHENTICATION_REQUIRED = "authentication_required"
    CHALLENGE_REQUIRED = "challenge_required"
    STAGE_READY = "stage_ready"
    BLOCKED = "blocked"


@dataclass(frozen=True, slots=True)
class OriginPolicy:
    allowed_origins: tuple[str, ...]
    allowed_host_suffixes: tuple[str, ...] = ()

    def assert_allowed(self, url: str) -> str:
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.hostname:
            raise BrowserPreparationError("browser URL must use HTTPS")
        origin = f"{parsed.scheme}://{parsed.netloc}"
        if origin in self.allowed_origins:
            return origin
        hostname = parsed.hostname.casefold()
        if any(
            hostname == suffix.casefold().lstrip(".")
            or hostname.endswith("." + suffix.casefold().lstrip("."))
            for suffix in self.allowed_host_suffixes
        ):
            return origin
        raise BrowserPreparationError(f"origin is not allowlisted: {origin}")


@dataclass(frozen=True, slots=True)
class BrowserPreparationResult:
    job_key: str
    status: BrowserPreparationStatus
    page_url: str
    completed_fields: tuple[str, ...]
    issues: tuple[ValidationIssue, ...]
    challenge_category: str = ""
    workflow_stage: str = ""
    continue_action_label: str = ""

    def as_dict(self) -> dict[str, object]:
        return {
            "job_key": self.job_key,
            "status": self.status.value,
            "page_url": self.page_url,
            "completed_fields": list(self.completed_fields),
            "issues": [
                {
                    "code": issue.code,
                    "field": issue.field,
                    "message": issue.message,
                    "blocking": issue.blocking,
                }
                for issue in self.issues
            ],
            "challenge_category": self.challenge_category,
            "workflow_stage": self.workflow_stage,
            "continue_action_label": self.continue_action_label,
        }


class BrowserPreparationService:
    def __init__(self, database: WorkflowDatabase, origin_policy: OriginPolicy) -> None:
        self.database = database
        self.workflow = WorkflowService(database)
        self.origin_policy = origin_policy

    def prepare(
        self,
        *,
        job_key: str,
        page: BrowserPagePort,
        platform: str,
        answers: dict[str, object],
        application_language: str,
        cv_path: str,
        candidate_email: str,
    ) -> BrowserPreparationResult:
        self.workflow.initialize()
        assert_no_secrets(answers)
        origin = self.origin_policy.assert_allowed(page.url)
        job = self.database.get_job(job_key)
        if job is None:
            raise DatabaseError(f"job not found: {job_key}")
        if job.state is ApplicationState.SUBMITTED:
            raise BrowserPreparationError("submitted applications cannot be prepared again")
        if job.state is ApplicationState.PREPARED:
            checkpoint = self.database.get_browser_checkpoint(job_key)
            return BrowserPreparationResult(
                job_key=job_key,
                status=BrowserPreparationStatus.ALREADY_PREPARED,
                page_url=page.url,
                completed_fields=checkpoint.completed_fields if checkpoint else (),
                issues=(),
            )
        checkpoint = self.database.get_browser_checkpoint(job_key)
        resumable_completed = self._resumable_completed_fields(
            checkpoint=checkpoint,
            platform=platform,
            origin=origin,
            answers=answers,
        )
        self._enter_preparing(job_key, job.state)

        challenge = page.challenge_category()
        if challenge:
            return self._pause_for_challenge(
                job_key=job_key,
                page=page,
                platform=platform,
                origin=origin,
                challenge=challenge,
            )

        snapshot = page.inventory(
            platform=platform,
            application_language=application_language,
            cv_path=cv_path,
            candidate_email=candidate_email,
        )
        auth_fields = tuple(
            field.field_id
            for field in snapshot.fields
            if field.input_type == "password"
            or field.semantic in {"credential", "verification_code"}
        )
        if auth_fields:
            return self._pause_for_challenge(
                job_key=job_key,
                page=page,
                platform=platform,
                origin=origin,
                challenge="authentication_required",
            )

        adapter = self._adapter(platform, snapshot)
        try:
            adapter.inspect()
            adapter.fill(answers)
            issues = adapter.validate()
        except ValueError as exc:
            issues = (
                ValidationIssue(
                    code="form_plan_invalid",
                    field="form",
                    message=str(exc),
                ),
            )
        if any(issue.blocking for issue in issues):
            self._save_checkpoint(
                job_key=job_key,
                platform=platform,
                origin=origin,
                page_url=page.url,
                phase="validation",
                snapshot=snapshot,
                completed_fields=(),
                answers=answers,
                state="blocked",
                last_error_category="form_validation",
                event_type=EventType.BROWSER_PAUSED,
            )
            return BrowserPreparationResult(
                job_key=job_key,
                status=BrowserPreparationStatus.BLOCKED,
                page_url=page.url,
                completed_fields=(),
                issues=issues,
            )

        completed: list[str] = []
        for field_id, value in answers.items():
            if field_id in resumable_completed:
                try:
                    if self._readback_matches(page.read_field(field_id), value):
                        completed.append(field_id)
                        continue
                except Exception:
                    pass
            page.fill_field(field_id, value)
            if not self._readback_matches(page.read_field(field_id), value):
                issue = ValidationIssue(
                    code="readback_mismatch",
                    field=field_id,
                    message="browser value does not match the planned answer",
                )
                self._save_checkpoint(
                    job_key=job_key,
                    platform=platform,
                    origin=origin,
                    page_url=page.url,
                    phase="fill",
                    snapshot=snapshot,
                    completed_fields=tuple(completed),
                    answers=answers,
                    state="blocked",
                    last_error_category="readback_mismatch",
                    event_type=EventType.BROWSER_PAUSED,
                )
                return BrowserPreparationResult(
                    job_key=job_key,
                    status=BrowserPreparationStatus.BLOCKED,
                    page_url=page.url,
                    completed_fields=tuple(completed),
                    issues=(issue,),
                )
            completed.append(field_id)
            self._save_checkpoint(
                job_key=job_key,
                platform=platform,
                origin=origin,
                page_url=page.url,
                phase="fill",
                snapshot=snapshot,
                completed_fields=tuple(completed),
                answers=answers,
                state="in_progress",
            )

        if (
            isinstance(adapter, WorkdayAdapter)
            and snapshot.workflow_stage != WorkdayStage.REVIEW.value
        ):
            self._save_checkpoint(
                job_key=job_key,
                platform=platform,
                origin=origin,
                page_url=page.url,
                phase=f"workday:{snapshot.workflow_stage}:ready",
                snapshot=snapshot,
                completed_fields=tuple(completed),
                answers=answers,
                state="in_progress",
            )
            return BrowserPreparationResult(
                job_key=job_key,
                status=BrowserPreparationStatus.STAGE_READY,
                page_url=page.url,
                completed_fields=tuple(completed),
                issues=(),
                workflow_stage=snapshot.workflow_stage,
                continue_action_label=snapshot.continue_action_label,
            )

        current = self.database.get_job(job_key)
        if current is None:
            raise DatabaseError(f"job disappeared during preparation: {job_key}")
        self.database.transition_job(
            job_key,
            current.state,
            ApplicationState.PREPARED,
            event_type=EventType.BROWSER_PREPARED,
            payload={"adapter": platform, "page_url": page.url},
        )
        self._save_checkpoint(
            job_key=job_key,
            platform=platform,
            origin=origin,
            page_url=page.url,
            phase="prepared",
            snapshot=snapshot,
            completed_fields=tuple(completed),
            answers=answers,
            state="prepared",
            event_type=EventType.BROWSER_PREPARED,
        )
        return BrowserPreparationResult(
            job_key=job_key,
            status=BrowserPreparationStatus.PREPARED,
            page_url=page.url,
            completed_fields=tuple(completed),
            issues=(),
        )

    def _enter_preparing(self, job_key: str, state: ApplicationState) -> None:
        if state is ApplicationState.PREPARING:
            return
        if state in {
            ApplicationState.ELIGIBLE,
            ApplicationState.AUTH_PENDING,
            ApplicationState.BLOCKED,
            ApplicationState.FAILED,
        }:
            self.workflow.transition(
                job_key,
                ApplicationState.PREPARING,
                reason="browser preparation",
            )
            return
        raise BrowserPreparationError(f"job cannot enter browser preparation from {state.value}")

    def _pause_for_challenge(
        self,
        *,
        job_key: str,
        page: BrowserPagePort,
        platform: str,
        origin: str,
        challenge: str,
    ) -> BrowserPreparationResult:
        current = self.database.get_job(job_key)
        if current and current.state is ApplicationState.PREPARING:
            self.database.transition_job(
                job_key,
                ApplicationState.PREPARING,
                ApplicationState.AUTH_PENDING,
                event_type=EventType.BROWSER_PAUSED,
                payload={"challenge_category": challenge, "page_url": page.url},
            )
        empty_snapshot = FormSnapshot(
            origin=origin,
            platform=platform,
            fields=(),
            final_action_label="",
        )
        self._save_checkpoint(
            job_key=job_key,
            platform=platform,
            origin=origin,
            page_url=page.url,
            phase="authentication",
            snapshot=empty_snapshot,
            completed_fields=(),
            answers={},
            state="paused",
            last_error_category=challenge,
            event_type=EventType.BROWSER_PAUSED,
        )
        status = (
            BrowserPreparationStatus.AUTHENTICATION_REQUIRED
            if challenge == "authentication_required"
            else BrowserPreparationStatus.CHALLENGE_REQUIRED
        )
        return BrowserPreparationResult(
            job_key=job_key,
            status=status,
            page_url=page.url,
            completed_fields=(),
            issues=(),
            challenge_category=challenge,
        )

    def _save_checkpoint(
        self,
        *,
        job_key: str,
        platform: str,
        origin: str,
        page_url: str,
        phase: str,
        snapshot: FormSnapshot,
        completed_fields: tuple[str, ...],
        answers: dict[str, object],
        state: str,
        last_error_category: str = "",
        event_type: EventType = EventType.BROWSER_CHECKPOINTED,
    ) -> None:
        self.database.save_browser_checkpoint(
            job_key=job_key,
            adapter=platform,
            origin=origin,
            page_url=page_url,
            phase=phase,
            form_fingerprint=self._form_fingerprint(snapshot),
            completed_fields=completed_fields,
            answer_fingerprints={
                field_id: self._answer_fingerprint(value)
                for field_id, value in answers.items()
            },
            state=state,
            last_error_category=last_error_category,
            event_type=event_type,
        )

    @staticmethod
    def _adapter(platform: str, snapshot: FormSnapshot) -> StructuredFormAdapter:
        normalized = platform.casefold()
        if "greenhouse" in normalized:
            return GreenhouseAdapter(snapshot)
        if "successfactors" in normalized:
            return SuccessFactorsAdapter(snapshot)
        if "workday" in normalized:
            return WorkdayAdapter(snapshot)
        raise BrowserPreparationError(f"unsupported live ATS platform: {platform}")

    @staticmethod
    def _form_fingerprint(snapshot: FormSnapshot) -> str:
        payload = {
            "workflow_stage": snapshot.workflow_stage,
            "workflow_step": snapshot.workflow_step,
            "workflow_step_count": snapshot.workflow_step_count,
            "continue_action_label": snapshot.continue_action_label,
            "fields": [
                {
                    "field_id": field.field_id,
                    "label": field.label,
                    "input_type": field.input_type,
                    "required": field.required,
                    "options": list(field.options),
                    "options_complete": field.options_complete,
                    "semantic": field.semantic,
                }
                for field in snapshot.fields
            ],
        }
        return hashlib.sha256(
            json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()
        ).hexdigest()

    @staticmethod
    def _answer_fingerprint(value: object) -> str:
        return hashlib.sha256(
            json.dumps(value, ensure_ascii=False, sort_keys=True).encode()
        ).hexdigest()

    @staticmethod
    def _readback_matches(actual: object, expected: object) -> bool:
        if isinstance(expected, str) and Path(expected).suffix.lower() in {".pdf", ".doc", ".docx"}:
            if isinstance(actual, (list, tuple)):
                return Path(expected).name in {str(item) for item in actual}
        if isinstance(expected, (list, tuple)):
            if not isinstance(actual, (list, tuple)):
                return False
            return sorted(str(item) for item in expected) == sorted(str(item) for item in actual)
        return actual == expected

    @classmethod
    def _resumable_completed_fields(
        cls,
        *,
        checkpoint: BrowserCheckpoint | None,
        platform: str,
        origin: str,
        answers: dict[str, object],
    ) -> frozenset[str]:
        if checkpoint is None:
            return frozenset()
        if checkpoint.state not in {"in_progress", "paused", "blocked"}:
            return frozenset()
        if checkpoint.origin != origin or checkpoint.adapter.casefold() != platform.casefold():
            return frozenset()
        return frozenset(
            field_id
            for field_id in checkpoint.completed_fields
            if field_id in answers
            and checkpoint.answer_fingerprints.get(field_id)
            == cls._answer_fingerprint(answers[field_id])
        )
