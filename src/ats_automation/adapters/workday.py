from __future__ import annotations

from enum import StrEnum
from urllib.parse import urlsplit

from .base import ValidationIssue
from .structured import StructuredFormAdapter


class WorkdayStage(StrEnum):
    ACCOUNT = "account"
    MY_INFORMATION = "my_information"
    MY_EXPERIENCE = "my_experience"
    APPLICATION_QUESTIONS = "application_questions"
    REVIEW = "review"
    UNKNOWN = "unknown"


class WorkdayAdapter(StructuredFormAdapter):
    """Workday adapter with explicit multi-step and tenant-origin guards."""

    name = "workday"
    origin_markers = (".myworkdayjobs.com",)
    text_markers = ("workday, inc.", "application progress")

    _STAGE_HEADINGS = {
        "create account": WorkdayStage.ACCOUNT,
        "sign in": WorkdayStage.ACCOUNT,
        "my information": WorkdayStage.MY_INFORMATION,
        "my experience": WorkdayStage.MY_EXPERIENCE,
        "application questions": WorkdayStage.APPLICATION_QUESTIONS,
        "review": WorkdayStage.REVIEW,
    }

    @classmethod
    def classify_stage(cls, active_heading: str) -> WorkdayStage:
        normalized = " ".join(active_heading.casefold().split())
        return cls._STAGE_HEADINGS.get(normalized, WorkdayStage.UNKNOWN)

    def validate(self) -> tuple[ValidationIssue, ...]:
        issues = list(super().validate())
        parsed = urlsplit(self._snapshot.origin)
        hostname = (parsed.hostname or "").casefold().rstrip(".")
        if parsed.scheme.casefold() != "https" or not hostname.endswith(
            ".myworkdayjobs.com"
        ):
            issues.append(
                ValidationIssue(
                    code="invalid_workday_origin",
                    field="form",
                    message="Workday applications require an exact HTTPS myworkdayjobs.com origin",
                )
            )

        stage = self._snapshot.workflow_stage
        allowed_stages = {
            member.value for member in WorkdayStage if member is not WorkdayStage.UNKNOWN
        }
        if stage not in allowed_stages:
            issues.append(
                ValidationIssue(
                    code="unknown_workday_stage",
                    field="form",
                    message="the active Workday application stage could not be verified",
                )
            )

        if self._snapshot.workflow_step_count not in {4, 5}:
            issues.append(
                ValidationIssue(
                    code="unexpected_workday_progress",
                    field="form",
                    message=(
                        "the approved CDPQ Workday flow must expose four authenticated "
                        "application stages or five stages including account access"
                    ),
                )
            )

        final_controls = tuple(
            field for field in self._snapshot.fields if field.semantic == "final_submit"
        )
        continue_controls = tuple(
            field for field in self._snapshot.fields if field.semantic == "stage_continue"
        )
        if stage == WorkdayStage.REVIEW.value:
            if len(final_controls) != 1 or not self._snapshot.final_action_label:
                issues.append(
                    ValidationIssue(
                        code="workday_final_action_not_unique",
                        field="form",
                        message="Workday review must expose exactly one inspected final action",
                    )
                )
            if continue_controls:
                issues.append(
                    ValidationIssue(
                        code="workday_review_has_continue_action",
                        field="form",
                        message="Workday review cannot expose an intermediate continue action",
                    )
                )
        elif stage not in {WorkdayStage.ACCOUNT.value, WorkdayStage.UNKNOWN.value}:
            if final_controls:
                issues.append(
                    ValidationIssue(
                        code="premature_workday_submit",
                        field="form",
                        message="a final submit action is forbidden before Workday review",
                    )
                )
            if len(continue_controls) != 1 or not self._snapshot.continue_action_label:
                issues.append(
                    ValidationIssue(
                        code="workday_continue_action_not_unique",
                        field="form",
                        message=(
                            "an intermediate Workday stage requires one inspected "
                            "continue action"
                        ),
                    )
                )
        return tuple(issues)
