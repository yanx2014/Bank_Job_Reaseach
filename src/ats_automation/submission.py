from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol
from urllib.parse import urlsplit

from .browser.preparation import BrowserPreparationError, OriginPolicy
from .database import DatabaseError, WorkflowDatabase
from .enums import ApplicationState, EventType
from .models import BrowserCheckpoint
from .security import assert_no_secrets
from .service import WorkflowService


class Phase5SubmissionError(RuntimeError):
    """Raised before a final browser action when a Phase 5 guard fails."""


class SubmissionStatus(StrEnum):
    CONFIRMED = "confirmed"
    CHALLENGE_REQUIRED = "challenge_required"
    MANUAL_REVIEW_REQUIRED = "manual_review_required"


class SubmissionPagePort(Protocol):
    @property
    def url(self) -> str: ...

    def challenge_category(self) -> str | None: ...

    def submit_final_action(self) -> None: ...

    def submission_evidence(self) -> str | None: ...


@dataclass(frozen=True, slots=True)
class SubmissionResult:
    job_key: str
    status: SubmissionStatus
    evidence_reference: str = ""
    issue: str = ""

    def as_dict(self) -> dict[str, str]:
        return {
            "job_key": self.job_key,
            "status": self.status.value,
            "evidence_reference": self.evidence_reference,
            "issue": self.issue,
        }


class Phase5SubmissionCoordinator:
    """Runs one approval-gated final action and never retries an ambiguous result."""

    SUPPORTED_PLATFORMS = frozenset({"greenhouse", "successfactors", "workday"})

    def __init__(self, database: WorkflowDatabase, origin_policy: OriginPolicy) -> None:
        self.database = database
        self.workflow = WorkflowService(database)
        self.origin_policy = origin_policy

    def submit(
        self,
        *,
        job_key: str,
        approval_id: str,
        page: SubmissionPagePort,
    ) -> SubmissionResult:
        self.workflow.initialize()
        job = self.database.get_job(job_key)
        if job is None:
            raise DatabaseError(f"job not found: {job_key}")
        if job.state is ApplicationState.SUBMISSION_UNKNOWN:
            raise Phase5SubmissionError(
                "submission result is unknown; automatic retry is forbidden"
            )
        if job.state is not ApplicationState.APPROVAL_PENDING:
            raise Phase5SubmissionError("job is not awaiting an approved final action")

        platform = self._platform_key(job.offer.ats_platform)
        if platform not in self.SUPPORTED_PLATFORMS:
            raise Phase5SubmissionError(
                "Phase 5 live submission supports Greenhouse, SuccessFactors, and Workday"
            )

        expected_origin = self._canonical_https_origin(job.offer.application_url)
        try:
            self.origin_policy.assert_allowed(page.url)
        except BrowserPreparationError as exc:
            raise Phase5SubmissionError(str(exc)) from exc
        page_origin = self._canonical_https_origin(page.url)
        if page_origin != expected_origin:
            raise Phase5SubmissionError("live page origin does not match the job origin")

        checkpoint = self.database.get_browser_checkpoint(job_key)
        if checkpoint is None:
            raise Phase5SubmissionError("a prepared browser checkpoint is required")
        if checkpoint.state != "prepared" or checkpoint.phase != "prepared":
            raise Phase5SubmissionError("browser checkpoint is not ready for submission")
        if self._canonical_https_origin(checkpoint.origin) != expected_origin:
            raise Phase5SubmissionError("browser checkpoint origin does not match the job origin")
        if self._platform_key(checkpoint.adapter) != platform:
            raise Phase5SubmissionError("browser checkpoint ATS does not match the job ATS")

        challenge = page.challenge_category()
        if challenge:
            self.database.record_job_event(
                job_key,
                EventType.BROWSER_PAUSED,
                {
                    "reason": "challenge_before_submission",
                    "challenge_category": challenge,
                    "origin": expected_origin,
                },
            )
            return SubmissionResult(
                job_key=job_key,
                status=SubmissionStatus.CHALLENGE_REQUIRED,
                issue=challenge,
            )

        self.workflow.begin_submission(job_key, approval_id)
        self.database.record_job_event(
            job_key,
            EventType.SUBMISSION_ATTEMPTED,
            {"origin": expected_origin, "platform": platform, "attempt_count": 1},
        )

        try:
            page.submit_final_action()
        except Exception:
            return self._manual_review(job_key, checkpoint, "submission_outcome_ambiguous")

        try:
            post_submit_origin = self._canonical_https_origin(page.url)
            evidence = page.submission_evidence()
            if isinstance(evidence, str):
                evidence = evidence.strip()
                assert_no_secrets(evidence)
        except Exception:
            return self._manual_review(job_key, checkpoint, "submission_outcome_ambiguous")
        if post_submit_origin != expected_origin:
            return self._manual_review(job_key, checkpoint, "unexpected_post_submit_origin")
        if not isinstance(evidence, str) or not evidence:
            return self._manual_review(job_key, checkpoint, "confirmation_not_observed")

        try:
            self.workflow.confirm_submission(job_key, evidence)
        except Exception:
            return self._manual_review(job_key, checkpoint, "confirmation_persistence_failed")

        return SubmissionResult(
            job_key=job_key,
            status=SubmissionStatus.CONFIRMED,
            evidence_reference=evidence,
        )

    def _manual_review(
        self,
        job_key: str,
        checkpoint: BrowserCheckpoint,
        reason: str,
    ) -> SubmissionResult:
        job = self.database.get_job(job_key)
        if job is None:
            raise DatabaseError(f"job not found: {job_key}")
        if job.state is ApplicationState.SUBMITTING:
            self.database.transition_job(
                job_key,
                ApplicationState.SUBMITTING,
                ApplicationState.SUBMISSION_UNKNOWN,
                event_type=EventType.SUBMISSION_AMBIGUOUS,
                payload={"reason": reason, "automatic_retry": False},
            )
        self.database.save_browser_checkpoint(
            job_key=job_key,
            adapter=checkpoint.adapter,
            origin=checkpoint.origin,
            page_url=checkpoint.page_url,
            phase="submission_reconciliation",
            form_fingerprint=checkpoint.form_fingerprint,
            completed_fields=checkpoint.completed_fields,
            answer_fingerprints=checkpoint.answer_fingerprints,
            state="submission_unknown",
            last_error_category=reason,
        )
        return SubmissionResult(
            job_key=job_key,
            status=SubmissionStatus.MANUAL_REVIEW_REQUIRED,
            issue=reason,
        )

    @staticmethod
    def _platform_key(value: str) -> str:
        return "".join(character for character in value.casefold() if character.isalnum())

    @staticmethod
    def _canonical_https_origin(url: str) -> str:
        parsed = urlsplit(url)
        if parsed.scheme.casefold() != "https" or not parsed.hostname:
            raise Phase5SubmissionError("job, checkpoint, and page URLs must use HTTPS")
        if parsed.username is not None or parsed.password is not None:
            raise Phase5SubmissionError("URLs containing user information are forbidden")
        try:
            port = parsed.port
        except ValueError as exc:
            raise Phase5SubmissionError("URL contains an invalid port") from exc
        hostname = parsed.hostname.casefold().rstrip(".")
        host = f"[{hostname}]" if ":" in hostname else hostname
        port_suffix = "" if port in {None, 443} else f":{port}"
        return f"https://{host}{port_suffix}"
