"""Value-safe planning and readback for the CDPQ My Information pilot."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable, Protocol
import hashlib
import re
import time
import unicodedata


class ControlledFillError(RuntimeError):
    """An intentionally short, non-secret failure category."""


def previous_employer_from_verified_history(answers: dict[str, object], aliases: tuple[str, ...]) -> bool:
    complete = answers.get("employment.history_complete_to_cv_linkedin", {})
    history = answers.get("employment.employers", {})
    if any(not isinstance(item, dict) or item.get("status") != "verified"
           or item.get("scope") != "application_form" for item in (complete, history)):
        raise ControlledFillError("employment_history_unverified")
    employers = history.get("value")
    if complete.get("value") is not True or not isinstance(employers, list) or not employers:
        raise ControlledFillError("employment_history_incomplete")
    if not all(isinstance(employer, str) and employer.strip() for employer in employers):
        raise ControlledFillError("employment_history_invalid")
    def normalized(name):
        name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().casefold()
        return " ".join(re.sub(r"[^a-z0-9]+", " ", name).split())
    targets = {normalized(alias) for alias in aliases}
    return any(normalized(employer) in targets for employer in employers)


def require_safe_fill_retry(
    previous: dict[str, object], *, exact_origin: str, job_requisition_id: str
) -> None:
    """Allow a fresh fill only when the prior report proves no action was attempted."""
    if (previous.get("exact_origin") != exact_origin
            or previous.get("job_requisition_id") != job_requisition_id):
        raise ControlledFillError("previous_pilot_binding_mismatch")
    if previous.get("continue_clicked") is not False:
        raise ControlledFillError("continue_attempt_requires_reconciliation")
    if (previous.get("personal_data_entered") is not False
            or previous.get("fields_changed") != 0):
        raise ControlledFillError("fill_attempt_requires_reconciliation")


def require_reviewed_empty_retry(
    previous: dict[str, object], reconciliation: dict[str, object],
    *, exact_origin: str, job_requisition_id: str, allow_reconciled_continue: bool = False,
    allow_approved_values: bool = False,
) -> None:
    """Permit one deliberate restart only from the reviewed empty live form.

    Caller must also use a new one-use report path and checkpoint before each
    attempted field mutation. This does not authorize a final submission.
    """
    if (
        previous.get("status") != "FAIL"
        or previous.get("exact_origin") != exact_origin
        or previous.get("job_requisition_id") != job_requisition_id
        or previous.get("workflow_stage") != "my_information"
        or previous.get("personal_data_entered") is not True
        or previous.get("fields_changed") != "unknown_after_failure"
        or not (previous.get("continue_clicked") is False or
                (allow_reconciled_continue and previous.get("continue_clicked") is True
                 and previous.get("failure_category") in {"continue_result_not_confirmed", "intermediate_validation_failed"}))
        or previous.get("application_submitted") is not False
    ):
        raise ControlledFillError("reviewed_retry_previous_report_changed")
    counts = reconciliation.get("counts")
    safe_resume_counts = (
        allow_approved_values and isinstance(counts, dict)
        and set(counts) == {"approved_matches", "empty", "conflicts", "omitted_empty", "omitted_populated"}
        and all(type(value) is int and value >= 0 for value in counts.values())
        and counts["conflicts"] == counts["omitted_populated"] == 0
        and reconciliation.get("field_count") in {11, 13}
        and counts["omitted_empty"] in {3, 4}
        and sum(counts.values()) == reconciliation["field_count"]
        and reconciliation.get("outcome") in {"all_empty", "partial_approved", "all_approved_present"}
    )
    if (
        reconciliation.get("status") != "PASS"
        or reconciliation.get("exact_origin") != exact_origin
        or reconciliation.get("job_requisition_id") != job_requisition_id
        or reconciliation.get("workflow_stage") != "my_information"
        or (not safe_resume_counts and reconciliation.get("outcome") != "all_empty")
        or (not safe_resume_counts and reconciliation.get("field_count") != 11)
        or reconciliation.get("personal_data_entered") is not False
        or reconciliation.get("resume_uploaded") is not False
        or reconciliation.get("continue_clicked") is not False
        or reconciliation.get("application_submitted") is not False
        or reconciliation.get("retry_authorized") is not False
        or not isinstance(counts, dict)
        or (not safe_resume_counts and counts != {
            "approved_matches": 0, "empty": 7, "conflicts": 0,
            "omitted_empty": 4, "omitted_populated": 0,
        })
    ):
        raise ControlledFillError("reviewed_retry_reconciliation_changed")
    try:
        previous_at = datetime.fromisoformat(str(previous["checked_at_utc"]))
        reconciled_at = datetime.fromisoformat(str(reconciliation["checked_at_utc"]))
        if (previous_at.tzinfo is None or reconciled_at.tzinfo is None
                or reconciled_at <= previous_at):
            raise ValueError("checkpoint order")
    except (KeyError, TypeError, ValueError) as exc:
        raise ControlledFillError("reviewed_retry_checkpoint_order_invalid") from exc


def summarize_ambiguous_fill_report(report: dict[str, object]) -> dict[str, object]:
    """Return fixed categories and safe counters from an existing report."""
    def flag(name: str) -> bool | str:
        value = report.get(name)
        return value if type(value) is bool else "unknown"

    verified = report.get("fields_verified")
    verified_count = verified if type(verified) is int and 0 <= verified <= 100 else "unknown"
    changed = report.get("fields_changed")
    changed_count = changed if type(changed) is int and 0 <= changed <= 100 else "unknown"
    attempted = flag("personal_data_entered")
    continued = flag("continue_clicked")
    status = report.get("status")
    failure = report.get("failure_category")
    stage = report.get("workflow_stage")
    step = report.get("failure_step")
    return {
        "status": status if isinstance(status, str) and status in {"PASS", "FAIL"} else "unknown",
        "failure_category": "browser_error" if failure == "Error" else
            "known_controlled_failure" if isinstance(failure, str) and failure in {
                "live_field_metadata_changed", "stable_field_metadata_not_observed"
            } else "unknown",
        "failure_step": step if isinstance(step, str) and step in SAFE_FAILURE_STEPS else "unknown",
        "workflow_stage": stage if isinstance(stage, str) and stage in {
            "my_information", "my_experience", "not_observed"
        } else "unknown",
        "browser_headless": flag("browser_headless"),
        "browser_page_closed_on_failure": flag("browser_page_closed_on_failure"),
        "personal_data_entered_checkpoint": attempted,
        "fields_changed_confirmed_count": changed_count,
        "fields_verified_count": verified_count,
        "continue_attempt_checkpoint": continued,
        "mutation_outcome": "unknown" if attempted is not False or changed_count != 0
            or continued is not False else "no_write_checkpoint",
    }


SAFE_FAILURE_STEPS = frozenset({
    "required_choices",
    "browser_launch", "job_entry", "sign_in_navigation", "credential_handoff",
    "sign_in_submit", "my_information_wait", "field_inventory", "field_binding",
    "field_readback_and_fill", "post_fill_validation", "preferred_name",
    "continue_click", "my_experience_wait", "my_experience_inventory", "browser_close",
})


def mark_step(report: dict[str, object], step: str) -> None:
    """Record a fixed, non-secret operation name before interacting with a page."""
    if step not in SAFE_FAILURE_STEPS:
        raise ValueError("unknown_failure_step")
    report["failure_step"] = step


def record_failure(report: dict[str, object], exc: Exception, page: object | None) -> None:
    """Never serialize an exception message, browser URL, or form value."""
    name = type(exc).__name__
    report["failure_category"] = (
        str(exc) if isinstance(exc, ControlledFillError)
        else name if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,79}", name)
        else "unexpected_exception"
    )
    cause = exc.__cause__
    if cause is not None:
        # Only fixed repository code locations are retained. Never serialize
        # traceback source lines, exception messages, browser URLs, or values.
        safe_sites = []
        trace = cause.__traceback__
        while trace is not None:
            code = trace.tb_frame.f_code
            site = (Path(code.co_filename).name, code.co_name)
            if site in {
                ("phase5_workday_cdpq_controlled_fill.py", "_locator"),
                ("phase5_workday_cdpq_controlled_fill.py", "fill"),
                ("phase5_cdpq_controlled_fill_core.py", "apply_plan"),
            }:
                safe_sites.append(f"{site[0]}:{site[1]}:{trace.tb_lineno}")
            trace = trace.tb_next
        if safe_sites:
            report["failure_cause_code_sites"] = safe_sites[-5:]
        report["failure_cause_type"] = (
            type(cause).__name__ if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,79}",
                                                  type(cause).__name__)
            else "unexpected_exception"
        )
        if isinstance(cause, ControlledFillError) and str(cause) in SAFE_CAUSE_CODES:
            report["failure_cause_category"] = str(cause)
        else:
            message = str(cause).casefold()
            report["failure_cause_category"] = next(
                (category for marker, category in SAFE_BROWSER_CAUSES
                 if marker in message),
                "unclassified_browser_error",
            )
        root = cause.__cause__
        if root is not None:
            report["failure_root_type"] = (
                type(root).__name__ if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,79}",
                                                   type(root).__name__)
                else "unexpected_exception"
            )
            root_message = str(root).casefold()
            report["failure_root_category"] = next(
                (category for marker, category in SAFE_BROWSER_CAUSES
                 if marker in root_message),
                "unclassified_browser_error",
            )
    try:
        report["browser_page_closed_on_failure"] = bool(page.is_closed()) if page is not None else None
    except Exception:
        report["browser_page_closed_on_failure"] = None


SAFE_CAUSE_CODES = frozenset({
    "live_field_identity_changed", "live_field_count_changed",
    "profile_answer_type_invalid", "keyboard_entry_failed",
    "playwright_fill_failed",
    "checkbox_state_not_verified", "live_field_lookup_unavailable",
})
SAFE_BROWSER_CAUSES = (
    ("clicking the checkbox did not change its state", "checkbox_state_unchanged"),
    ("target page, context or browser has been closed", "target_closed"),
    ("execution context was destroyed", "context_destroyed"),
    ("element is not editable", "element_not_editable"),
    ("element is not visible", "element_not_visible"),
    ("element is not enabled", "element_not_enabled"),
    ("element is detached", "element_detached"),
    ("strict mode violation", "locator_ambiguous"),
    ("cannot fill input of type", "unsupported_input_type"),
    ("timeout", "browser_timeout"),
)


def runner_mode(args: list[str]) -> tuple[bool, bool, bool]:
    """Return (inspect, advance, headless); legacy advance is also headless."""
    if not args:
        return False, False, True
    if args == ["--inspect-fields"]:
        return True, False, True
    if args in (["--advance-one-stage"], ["--advance-one-stage", "--headless"]):
        return False, True, True
    raise ControlledFillError("unsupported_mode")


EXPECTED_BINDINGS = {
    "given_name_s": "identity.first_name",
    "family_name": "identity.last_name",
    "i_have_a_preferred_name": "identity.has_preferred_name",
    "street_name_and_type": "contact.address_line_1",
    "city": "contact.city",
    "postal_code": "contact.postal_code",
}


@dataclass(frozen=True)
class PlannedField:
    fingerprint: str
    answer_key: str
    input_type: str
    value: str | bool | None
    omit: bool = False


class FieldControl(Protocol):
    def read(self) -> str | bool: ...

    def fill(self, value: str | bool) -> None: ...


def _safe_descriptor(field: dict[str, object]) -> dict[str, object]:
    """Return field definitions only; never copy arbitrary source keys."""
    return {
        "field_fingerprint": field.get("field_fingerprint"),
        "label": field.get("label"),
        "normalized_label": field.get("normalized_label"),
        "input_type": field.get("input_type"),
        "required": field.get("required"),
    }


def metadata_difference(
    expected: list[dict[str, object]], observed: list[dict[str, object]]
) -> dict[str, object]:
    """Summarize a changed page using only safe control metadata."""
    old = {str(item.get("field_fingerprint")): item for item in expected}
    new = {str(item.get("field_fingerprint")): item for item in observed}
    duplicate = len(old) != len(expected) or len(new) != len(observed)
    old_keys, new_keys = set(old), set(new)
    changed = sorted(
        key for key in old_keys & new_keys
        if any(old[key].get(name) != new[key].get(name)
               for name in ("normalized_label", "input_type", "required"))
    )
    return {
        "expected_count": len(expected),
        "observed_count": len(observed),
        "duplicate_fingerprints": duplicate,
        "expected_only": [_safe_descriptor(old[key]) for key in sorted(old_keys - new_keys)],
        "observed_only": [_safe_descriptor(new[key]) for key in sorted(new_keys - old_keys)],
        "changed_semantics": [_safe_descriptor(new[key]) for key in changed],
        "reordered": [f.get("field_fingerprint") for f in expected]
        != [f.get("field_fingerprint") for f in observed],
    }


def match_live_metadata(
    expected: list[dict[str, object]], observed: list[dict[str, object]]
) -> list[int]:
    """Bind approved fields to their current positions; tolerate only reordering.

    Cosmetic label/autocomplete changes cannot redirect a value: each approved
    fingerprint still binds exact origin + normalized label + input type.
    """
    difference = metadata_difference(expected, observed)
    if (
        difference["duplicate_fingerprints"]
        or difference["expected_only"]
        or difference["observed_only"]
        or difference["changed_semantics"]
        or len(expected) != len(observed)
    ):
        raise ControlledFillError("live_field_metadata_changed")
    positions = {str(field["field_fingerprint"]): index for index, field in enumerate(observed)}
    return [positions[str(field["field_fingerprint"])] for field in expected]


def approved_phone_layout(
    expected: list[dict[str, object]],
    observed: list[dict[str, object]],
    candidate_answers: dict[str, object],
    *,
    exact_origin: str,
    allow_missing_group_answer: bool = False,
) -> tuple[list[dict[str, object]], list[PlannedField]]:
    """Approve only the observed Workday phone controls, without guessing radios.

    An older six-field inventory may have captured the form before the phone
    section mounted. Both required phone fields must be present together.
    """
    old = {str(field.get("field_fingerprint")): field for field in expected}
    current = {str(field.get("field_fingerprint")): field for field in observed}
    if len(old) != len(expected) or len(current) != len(observed) or not set(old).issubset(current):
        raise ControlledFillError("phone_layout_ambiguous")
    for key, field in old.items():
        if any(field.get(name) != current[key].get(name)
               for name in ("normalized_label", "input_type", "required")):
            raise ControlledFillError("existing_field_semantics_changed")
    specs = {
        "country_phone_code": ("text", True),
        "phone_number": ("text", True),
        "phone_extension": ("text", False),
        "yes": ("radio", False),
        "no": ("radio", False),
    }
    additions = [field for field in observed if str(field.get("field_fingerprint")) not in old]
    if {field.get("normalized_label") for field in additions} != set(specs):
        raise ControlledFillError("phone_layout_needs_classification")
    for field in additions:
        label = str(field.get("normalized_label"))
        kind, required = specs[label]
        fingerprint = hashlib.sha256(f"{exact_origin}\n{label}\n{kind}".encode()).hexdigest()[:16]
        if (field.get("input_type") != kind or field.get("required") is not required
                or field.get("field_fingerprint") != fingerprint):
            raise ControlledFillError("phone_field_identity_changed")
    answer = candidate_answers.get("contact.phone")
    if not isinstance(answer, dict) or answer.get("status") != "verified" or answer.get("scope") != "application_form":
        raise ControlledFillError("phone_answer_unverified")
    value = answer.get("value")
    if not isinstance(value, str) or not re.fullmatch(r"\+33\s*[1-9](?:\s*\d){8}", value):
        raise ControlledFillError("phone_format_requires_review")
    # The explicit +33 prefix and the nine significant national digits are
    # separate fields on this observed form. No new number is invented.
    national = re.sub(r"\s", "", value)[3:]
    planned = []
    for field in additions:
        label = str(field["normalized_label"])
        if label == "country_phone_code":
            planned.append(PlannedField(str(field["field_fingerprint"]), "contact.phone", "text", "+33"))
        elif label == "phone_number":
            planned.append(PlannedField(str(field["field_fingerprint"]), "contact.phone", "text", national))
        elif (label in {"yes", "no"}
              and field.get("field_context") == "formField-candidateIsPreviousWorker"
              and field.get("group_required") is True):
            previous = candidate_answers.get("employment.cdpq_previous_worker", {})
            if not isinstance(previous, dict):
                previous = {}
            valid = (previous.get("status") == "verified" and previous.get("scope") == "application_form"
                     and type(previous.get("value")) is bool)
            if not valid and not allow_missing_group_answer:
                raise ControlledFillError("previous_worker_answer_required")
            chosen = valid and ((label == "yes") is previous["value"])
            planned.append(PlannedField(str(field["field_fingerprint"]), "employment.cdpq_previous_worker",
                                        "radio", True if chosen else None, not chosen))
        else:
            planned.append(PlannedField(str(field["field_fingerprint"]), "", str(field["input_type"]), None, True))
    return expected + additions, planned


def wait_for_stable_metadata(
    read_fields: Callable[[], list[dict[str, object]]],
    *,
    expected: list[dict[str, object]] | None = None,
    accept: Callable[[list[dict[str, object]]], bool] | None = None,
    timeout_seconds: float = 12,
    interval_seconds: float = 0.2,
    stable_samples: int = 3,
    clock: Callable[[], float] = time.monotonic,
    pause: Callable[[float], None] = time.sleep,
) -> list[dict[str, object]]:
    """Wait for a stable DOM definition, tolerating transient Workday renders.

    The callback reads field definitions only. No form values are accessed.
    Unknown persistent fields never qualify as the approved expected layout.
    """
    if timeout_seconds <= 0 or interval_seconds <= 0 or stable_samples < 2:
        raise ValueError("invalid metadata stability configuration")
    deadline = clock() + timeout_seconds
    previous_signature: tuple[tuple[object, ...], ...] | None = None
    consecutive = 0
    while True:
        observed = read_fields()
        signature = tuple(
            (item.get("field_fingerprint"), item.get("normalized_label"),
             item.get("input_type"), item.get("required")) for item in observed
        )
        compatible = accept(observed) if accept is not None else True
        if expected is not None:
            try:
                match_live_metadata(expected, observed)
            except ControlledFillError:
                compatible = False
        consecutive = consecutive + 1 if compatible and signature == previous_signature else (1 if compatible else 0)
        if consecutive >= stable_samples:
            return observed
        if clock() >= deadline:
            raise ControlledFillError("stable_field_metadata_not_observed")
        previous_signature = signature
        pause(interval_seconds)


def approved_conditional_preferred_names(
    expected: list[dict[str, object]],
    observed: list[dict[str, object]],
    candidate_answers: dict[str, object],
) -> list[PlannedField]:
    """Resolve a single preferred name or the scoped given/family-name pair."""
    known = {str(field.get("field_fingerprint")): field for field in expected}
    current = {str(field.get("field_fingerprint")): field for field in observed}
    if len(known) != len(expected) or len(current) != len(observed):
        raise ControlledFillError("dynamic_field_layout_ambiguous")
    if not set(known).issubset(current):
        raise ControlledFillError("previous_field_disappeared")
    if any(
        old.get("normalized_label") != current[key].get("normalized_label")
        or old.get("input_type") != current[key].get("input_type")
        or old.get("required") != current[key].get("required")
        for key, old in known.items()
    ):
        raise ControlledFillError("previous_field_semantics_changed")
    additions = [field for field in observed if str(field.get("field_fingerprint")) not in known]
    if not additions:
        return []
    if len(additions) > 2:
        raise ControlledFillError("dynamic_field_layout_ambiguous")
    planned = []
    keys = set()
    for field in additions:
        label = field.get("normalized_label")
        if label in {"preferred_name", "preferred_first_name", "preferred_given_name", "preferred_given_name_s"}:
            key = "identity.preferred_name"
        elif (label in {"preferred_family_name", "preferred_last_name"}
              and field.get("semantic_scope") == "preferred_name"):
            # The verified preferred given name does not replace the candidate's
            # verified family name; no different preferred surname is invented.
            key = "identity.last_name"
        else:
            raise ControlledFillError("dynamic_field_needs_classification")
        if field.get("input_type") != "text" or key in keys:
            raise ControlledFillError("dynamic_field_layout_ambiguous")
        if len(additions) == 2 and field.get("semantic_scope") != "preferred_name":
            raise ControlledFillError("dynamic_field_layout_ambiguous")
        keys.add(key)
        answer = candidate_answers.get(key)
        if not isinstance(answer, dict) or answer.get("status") != "verified" or answer.get("scope") != "application_form":
            raise ControlledFillError("preferred_name_unverified")
        value = answer.get("value")
        if not isinstance(value, str) or not value.strip() or len(value) > 100:
            raise ControlledFillError("preferred_name_invalid")
        planned.append(PlannedField(str(field["field_fingerprint"]), key, "text", value))
    return planned


def approved_conditional_preferred_name(expected, observed, candidate_answers) -> PlannedField | None:
    """Compatibility for callers expecting only the historical single field."""
    fields = approved_conditional_preferred_names(expected, observed, candidate_answers)
    if len(fields) > 1:
        raise ControlledFillError("dynamic_field_layout_ambiguous")
    return fields[0] if fields else None


def build_plan(
    status: dict[str, object],
    metadata: dict[str, object],
    candidate_answers: dict[str, object],
    *,
    exact_origin: str,
    job_requisition_id: str,
) -> list[PlannedField]:
    if (
        status.get("status") != "PASS"
        or status.get("checkpoint") != "ready_for_controlled_fill"
        or status.get("next_action") != "run_controlled_fill_gate"
        or status.get("exact_origin") != exact_origin
        or status.get("job_requisition_id") != job_requisition_id
        or status.get("unresolved_field_count") != 0
        or status.get("missing_required_count") != 0
        or status.get("personal_data_entered") is not False
        or status.get("application_submitted") is not False
        or metadata.get("status") != "PASS"
        or metadata.get("exact_origin") != exact_origin
        or metadata.get("job_requisition_id") != job_requisition_id
        or metadata.get("workflow_stage") != "my_information"
        or metadata.get("field_values_read") is not False
        or metadata.get("application_submitted") is not False
    ):
        raise ControlledFillError("checkpoint_precondition_failed")
    fields = metadata.get("field_metadata")
    decisions = status.get("field_decisions")
    if not isinstance(fields, list) or not isinstance(decisions, list):
        raise ControlledFillError("field_plan_invalid")
    if not fields or len(fields) != len(decisions) or status.get("field_count") != len(fields):
        raise ControlledFillError("field_plan_count_changed")
    if len(fields) != len(EXPECTED_BINDINGS):
        raise ControlledFillError("unexpected_pilot_field_layout")
    plan: list[PlannedField] = []
    seen: set[str] = set()
    for field, decision in zip(fields, decisions, strict=True):
        if not isinstance(field, dict) or not isinstance(decision, dict):
            raise ControlledFillError("field_plan_invalid")
        fingerprint = field.get("field_fingerprint")
        field_type = field.get("input_type")
        if (
            not isinstance(fingerprint, str)
            or not fingerprint
            or fingerprint in seen
            or fingerprint != decision.get("field_fingerprint")
            or field_type != decision.get("input_type")
            or field.get("label") != decision.get("label")
            or field.get("required") != decision.get("required")
        ):
            raise ControlledFillError("field_plan_mismatch")
        seen.add(fingerprint)
        status_name = decision.get("status")
        answer_key = decision.get("answer_key")
        if EXPECTED_BINDINGS.get(field.get("normalized_label")) != answer_key:
            raise ControlledFillError("field_answer_mapping_changed")
        if status_name == "omit_optional" and field.get("required") is False:
            plan.append(PlannedField(fingerprint, str(answer_key or ""), str(field_type), None, True))
            continue
        # The private answer catalog contains references, not values; resolving
        # those is a separate gate. Never guess or expose them here.
        if status_name != "ready_profile" or not isinstance(answer_key, str):
            raise ControlledFillError("secure_answer_resolution_required")
        answer = candidate_answers.get(answer_key)
        if not isinstance(answer, dict) or answer.get("status") != "verified":
            raise ControlledFillError("profile_answer_unverified")
        if answer_key == "contact.location" and answer.get("scope") != "general_location_field_only":
            raise ControlledFillError("profile_scope_mismatch")
        if answer_key == "contact.address_line_1" and answer.get("scope") != "street_field_only":
            raise ControlledFillError("profile_scope_mismatch")
        value = answer.get("value")
        if field_type in {"text", "email", "tel"}:
            if not isinstance(value, str) or not value.strip() or len(value) > 500:
                raise ControlledFillError("profile_answer_type_invalid")
        elif field_type == "checkbox":
            if not isinstance(value, bool):
                raise ControlledFillError("profile_answer_type_invalid")
        else:
            raise ControlledFillError("unsupported_field_type")
        plan.append(PlannedField(fingerprint, answer_key, field_type, value))
    if (
        status.get("ready_field_count") != sum(not item.omit for item in plan)
        or status.get("omitted_optional_count") != sum(item.omit for item in plan)
    ):
        raise ControlledFillError("field_plan_count_changed")
    return plan


def apply_plan(
    plan: list[PlannedField], controls: list[FieldControl],
    *, before_mutation: Callable[[], None] | None = None,
    on_field: Callable[[PlannedField], None] | None = None,
    on_progress: Callable[[int, int], None] | None = None,
) -> tuple[int, int]:
    """Preflight all controls, fill text first, checkbox last, verify every readback.

    Returns (changed, verified). A failed operation is never retried here.
    """
    if len(plan) != len(controls):
        raise ControlledFillError("live_field_count_changed")
    try:
        before = [control.read() for control in controls]
    except Exception as exc:
        raise ControlledFillError("field_preflight_read_failed") from exc
    for field, current in zip(plan, before, strict=True):
        if field.omit:
            if current not in ("", False):
                raise ControlledFillError("omitted_field_already_populated")
        elif current != field.value and current not in ("", False):
            raise ControlledFillError("existing_field_value_conflict")
    changed = 0
    verified = 0
    # Checkboxes can reveal new Workday fields, so change them only after text.
    order = sorted(range(len(plan)), key=lambda index: plan[index].input_type == "checkbox")
    for index in order:
        field = plan[index]
        if field.omit:
            continue
        control = controls[index]
        if on_field is not None:
            on_field(field)
        if before[index] != field.value:
            if before_mutation is not None:
                before_mutation()
            try:
                control.fill(field.value)  # type: ignore[arg-type]
            except Exception as exc:
                raise ControlledFillError("field_mutation_result_unknown") from exc
            changed += 1
        try:
            readback = control.read()
        except Exception as exc:
            raise ControlledFillError("field_readback_unavailable") from exc
        if readback != field.value:
            raise ControlledFillError("field_readback_mismatch")
        verified += 1
        if on_progress is not None:
            on_progress(changed, verified)
    return changed, verified
