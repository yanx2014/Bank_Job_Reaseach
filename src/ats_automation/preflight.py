from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from typing import Any

from .database import WorkflowDatabase
from .eligibility import EligibilityDecision, EligibilityEngine, EligibilityStatus, JobPosting
from .enums import ApplicationState
from .idempotency import canonical_job_key
from .models import JobOffer
from .service import WorkflowService


class PreflightAction(StrEnum):
    APPLY = "apply"
    RESUME_EXISTING = "resume_existing"
    BLOCK_ALREADY_SUBMITTED = "block_already_submitted"
    SKIP = "skip"
    MANUAL_REVIEW = "manual_review"


@dataclass(frozen=True, slots=True)
class PreflightResult:
    job_key: str
    action: PreflightAction
    decision: EligibilityDecision | None
    existing_state: ApplicationState | None
    recorded: bool

    def as_dict(self) -> dict[str, Any]:
        return {
            "job_key": self.job_key,
            "action": self.action.value,
            "existing_state": self.existing_state.value if self.existing_state else None,
            "recorded": self.recorded,
            "decision": self.decision.as_dict() if self.decision else None,
        }


class PreflightService:
    def __init__(self, database: WorkflowDatabase, engine: EligibilityEngine) -> None:
        self.database = database
        self.workflow = WorkflowService(database)
        self.engine = engine

    def evaluate(
        self,
        posting: JobPosting,
        *,
        evaluated_on: date | None = None,
        record: bool = False,
    ) -> PreflightResult:
        self.workflow.initialize()
        key = canonical_job_key(
            posting.offer.source,
            posting.offer.source_job_id,
            posting.offer.employer,
            posting.offer.title,
            posting.offer.country,
        )
        existing = self.database.get_job(key)
        if existing is not None and existing.state in {
            ApplicationState.SUBMITTED, ApplicationState.SUBMISSION_UNKNOWN, ApplicationState.SUBMITTING
        }:
            action = (PreflightAction.BLOCK_ALREADY_SUBMITTED
                      if existing.state is ApplicationState.SUBMITTED else PreflightAction.MANUAL_REVIEW)
            return PreflightResult(
                job_key=key,
                action=action,
                decision=None,
                existing_state=existing.state,
                recorded=False,
            )

        decision = self.engine.evaluate(posting, evaluated_on=evaluated_on)
        action = {
            EligibilityStatus.ELIGIBLE: PreflightAction.APPLY,
            EligibilityStatus.INELIGIBLE: PreflightAction.SKIP,
            EligibilityStatus.NEEDS_REVIEW: PreflightAction.MANUAL_REVIEW,
        }[decision.status]
        if existing is not None:
            return PreflightResult(
                job_key=key,
                action=PreflightAction.RESUME_EXISTING if decision.eligible else action,
                decision=decision,
                existing_state=existing.state,
                recorded=False,
            )
        recorded = False
        if record:
            metadata = {
                "preflight": decision.as_dict(),
                "posting_date": posting.posting_date.isoformat(),
                "contract_type": posting.contract_type,
            }
            offer = JobOffer(
                source=posting.offer.source,
                source_job_id=posting.offer.source_job_id,
                source_url=posting.offer.source_url,
                employer=posting.offer.employer,
                title=posting.offer.title,
                country=posting.offer.country,
                application_url=posting.offer.application_url,
                ats_platform=posting.offer.ats_platform,
                language=decision.application_language,
                metadata=metadata,
            )
            _, inserted = self.workflow.register_job(offer)
            if inserted:
                self.workflow.transition(
                    key, ApplicationState.SCREENED, reason=decision.status.value
                )
                if decision.status is EligibilityStatus.ELIGIBLE:
                    self.workflow.transition(
                        key, ApplicationState.ELIGIBLE, reason="all deterministic gates passed"
                    )
                elif decision.status is EligibilityStatus.INELIGIBLE:
                    self.workflow.transition(
                        key, ApplicationState.WITHDRAWN, reason="one or more mandatory gates failed"
                    )
                recorded = True
        return PreflightResult(
            job_key=key,
            action=action,
            decision=decision,
            existing_state=None,
            recorded=recorded,
        )
