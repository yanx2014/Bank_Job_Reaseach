from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class FieldInspection:
    field_id: str
    label: str
    input_type: str
    required: bool
    options: tuple[str, ...] = ()
    options_complete: bool = True
    semantic: str = ""
    checked: bool | None = None


@dataclass(frozen=True, slots=True)
class FormSnapshot:
    origin: str
    platform: str
    fields: tuple[FieldInspection, ...]
    final_action_label: str
    application_language: str = "unknown"
    cv_path: str = ""
    candidate_email: str = ""
    workflow_stage: str = "single_page"
    workflow_step: int = 1
    workflow_step_count: int = 1
    continue_action_label: str = ""


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    code: str
    field: str
    message: str
    blocking: bool = True


class ATSAdapter(Protocol):
    """Contract implemented by each browser-backed ATS adapter."""

    name: str

    def detect(self, origin: str, page_text: str) -> bool: ...

    def inspect(self) -> FormSnapshot: ...

    def fill(self, answers: dict[str, object]) -> None: ...

    def validate(self) -> tuple[ValidationIssue, ...]: ...

    def submit(self, one_use_approval_id: str) -> None: ...

    def reconcile(self) -> str: ...
