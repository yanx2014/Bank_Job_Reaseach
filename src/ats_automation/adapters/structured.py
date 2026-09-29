from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .base import FieldInspection, FormSnapshot, ValidationIssue


class AdapterError(ValueError):
    pass


class BrowserIntegrationRequired(RuntimeError):
    pass


OPTION_INPUT_TYPES = frozenset({"select", "combobox", "radio", "multiselect", "checkbox_group"})


class StructuredFormAdapter:
    """Safe form-planning adapter backed by a complete structured snapshot."""

    name = "structured"
    origin_markers: tuple[str, ...] = ()
    text_markers: tuple[str, ...] = ()

    def __init__(self, snapshot: FormSnapshot, page_text: str = "") -> None:
        self._snapshot = snapshot
        self._page_text = page_text
        self._answers: dict[str, object] = {}

    @classmethod
    def from_fixture(cls, path: str | Path) -> StructuredFormAdapter:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        fields = tuple(
            FieldInspection(
                field_id=str(field["field_id"]),
                label=str(field["label"]),
                input_type=str(field["input_type"]),
                required=bool(field.get("required", False)),
                options=tuple(str(option) for option in field.get("options", [])),
                options_complete=bool(field.get("options_complete", True)),
                semantic=str(field.get("semantic", "")),
                checked=field.get("checked"),
            )
            for field in payload["fields"]
        )
        snapshot = FormSnapshot(
            origin=str(payload["origin"]),
            platform=str(payload["platform"]),
            fields=fields,
            final_action_label=str(payload["final_action_label"]),
            application_language=str(payload.get("application_language", "unknown")),
            cv_path=str(payload.get("cv_path", "")),
            candidate_email=str(payload.get("candidate_email", "")),
            workflow_stage=str(payload.get("workflow_stage", "single_page")),
            workflow_step=int(payload.get("workflow_step", 1)),
            workflow_step_count=int(payload.get("workflow_step_count", 1)),
            continue_action_label=str(payload.get("continue_action_label", "")),
        )
        return cls(snapshot, str(payload.get("page_text", "")))

    def detect(self, origin: str, page_text: str) -> bool:
        normalized_origin = origin.casefold()
        normalized_text = page_text.casefold()
        return any(marker in normalized_origin for marker in self.origin_markers) or any(
            marker in normalized_text for marker in self.text_markers
        )

    def inspect(self) -> FormSnapshot:
        issues = self._inspection_issues()
        if issues:
            raise AdapterError("; ".join(issue.message for issue in issues))
        return self._snapshot

    def choose_option(
        self,
        field_id: str,
        preferred: str,
        *,
        aliases: tuple[str, ...] = (),
        allow_other: bool = False,
    ) -> str:
        field = self._field(field_id)
        self._require_complete_options(field)
        normalized = {self._normalize(option): option for option in field.options}
        for candidate in (preferred, *aliases):
            match = normalized.get(self._normalize(candidate))
            if match is not None:
                return match
        if allow_other:
            other = normalized.get("other")
            if other is not None:
                return other
        raise AdapterError(f"no verified option for {field.label}: {preferred}")

    def fill(self, answers: dict[str, object]) -> None:
        known_ids = {field.field_id for field in self._snapshot.fields}
        unknown = set(answers) - known_ids
        if unknown:
            raise AdapterError(f"unknown fields: {sorted(unknown)}")
        for field_id, value in answers.items():
            field = self._field(field_id)
            if field.semantic == "final_submit":
                raise AdapterError("the final submit control cannot be filled")
            self._validate_answer(field, value)
            self._answers[field_id] = value

    def validate(self) -> tuple[ValidationIssue, ...]:
        issues = list(self._inspection_issues())
        for field in self._snapshot.fields:
            if field.semantic == "final_submit":
                continue
            value = self._answers.get(field.field_id)
            if field.required and self._is_empty(value):
                issues.append(
                    ValidationIssue(
                        code="required_missing",
                        field=field.field_id,
                        message=f"required field is empty: {field.label}",
                    )
                )
            if (
                field.semantic == "resume"
                and value
                and self._snapshot.cv_path
                and value != self._snapshot.cv_path
            ):
                issues.append(
                    ValidationIssue(
                        code="wrong_cv_language_or_path",
                        field=field.field_id,
                        message="uploaded CV does not match the posting-language reference CV",
                    )
                )

        email_fields = {
            field.semantic: self._answers.get(field.field_id)
            for field in self._snapshot.fields
            if field.semantic in {"email", "email_confirmation"}
        }
        if (
            "email_confirmation" in email_fields
            and email_fields.get("email") != email_fields.get("email_confirmation")
        ):
            issues.append(
                ValidationIssue(
                    code="email_confirmation_mismatch",
                    field="email_confirmation",
                    message="email confirmation does not match the designated email field",
                )
            )
        primary_email = email_fields.get("email")
        if (
            primary_email
            and self._snapshot.candidate_email
            and primary_email != self._snapshot.candidate_email
        ):
            issues.append(
                ValidationIssue(
                    code="unapproved_candidate_email",
                    field="email",
                    message="email does not match the only approved application address",
                )
            )
        if primary_email:
            allowed_semantics = {"email", "email_confirmation"}
            for field in self._snapshot.fields:
                if (
                    field.semantic not in allowed_semantics
                    and self._answers.get(field.field_id) == primary_email
                ):
                    issues.append(
                        ValidationIssue(
                            code="email_repeated_outside_email_field",
                            field=field.field_id,
                            message="candidate email appears outside a designated email field",
                        )
                    )

        for field in self._snapshot.fields:
            if field.semantic == "marketing_opt_in" and self._answers.get(field.field_id) is True:
                issues.append(
                    ValidationIssue(
                        code="marketing_opt_in",
                        field=field.field_id,
                        message="optional marketing or job-alert consent must remain disabled",
                    )
                )
        return tuple(issues)

    def submit(self, one_use_approval_id: str) -> None:
        raise BrowserIntegrationRequired(
            "live browser submission belongs to Phase 3 and still requires one-use approval"
        )

    def reconcile(self) -> str:
        return "browser_not_connected"

    @property
    def planned_answers(self) -> dict[str, object]:
        return dict(self._answers)

    def _inspection_issues(self) -> tuple[ValidationIssue, ...]:
        issues: list[ValidationIssue] = []
        ids = [field.field_id for field in self._snapshot.fields]
        if len(ids) != len(set(ids)):
            issues.append(
                ValidationIssue(
                    code="duplicate_field_id",
                    field="form",
                    message="form snapshot contains duplicate field identifiers",
                )
            )
        for field in self._snapshot.fields:
            if field.input_type in OPTION_INPUT_TYPES and not field.options_complete:
                issues.append(
                    ValidationIssue(
                        code="options_not_complete",
                        field=field.field_id,
                        message=f"all options must be inspected before selecting {field.label}",
                    )
                )
            if field.input_type in OPTION_INPUT_TYPES and not field.options:
                issues.append(
                    ValidationIssue(
                        code="options_missing",
                        field=field.field_id,
                        message=f"option field has no enumerated choices: {field.label}",
                    )
                )
        return tuple(issues)

    def _validate_answer(self, field: FieldInspection, value: object) -> None:
        if field.input_type in OPTION_INPUT_TYPES:
            self._require_complete_options(field)
        if field.input_type in {"select", "combobox", "radio"}:
            if not isinstance(value, str) or value not in field.options:
                raise AdapterError(f"answer is not an enumerated option for {field.label}")
        elif field.input_type in {"multiselect", "checkbox_group"}:
            if not isinstance(value, (list, tuple)):
                raise AdapterError(f"answer must be a list for {field.label}")
            invalid = set(str(item) for item in value) - set(field.options)
            if invalid:
                raise AdapterError(f"unrecognized options for {field.label}: {sorted(invalid)}")
        elif field.input_type == "checkbox" and not isinstance(value, bool):
            raise AdapterError(f"answer must be true or false for {field.label}")

    def _require_complete_options(self, field: FieldInspection) -> None:
        if field.input_type not in OPTION_INPUT_TYPES:
            raise AdapterError(f"field is not option-based: {field.label}")
        if not field.options_complete or not field.options:
            raise AdapterError(f"complete options are required for {field.label}")

    def _field(self, field_id: str) -> FieldInspection:
        for field in self._snapshot.fields:
            if field.field_id == field_id:
                return field
        raise AdapterError(f"field not found: {field_id}")

    @staticmethod
    def _normalize(value: str) -> str:
        return " ".join(value.casefold().split())

    @staticmethod
    def _is_empty(value: object) -> bool:
        return value is None or value == "" or value == [] or value == ()
