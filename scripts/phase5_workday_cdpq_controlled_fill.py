"""Controlled, readback-verified CDPQ My Information pilot (no Continue)."""

from __future__ import annotations

import json
import re
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Callable

from ats_automation.auth import AuthPolicy, CredentialLookupStatus, OnePasswordCliInjector
from ats_automation.browser.playwright_runtime import PlaywrightRuntime
from ats_automation.database import WorkflowDatabase
from ats_automation.enums import AccountState

try:
    from .phase5_cdpq_controlled_fill_core import (
        ControlledFillError, apply_plan, build_plan, match_live_metadata,
        metadata_difference, wait_for_stable_metadata, approved_conditional_preferred_names,
        approved_phone_layout, mark_step, record_failure, runner_mode,
        require_safe_fill_retry, require_reviewed_empty_retry,
        summarize_ambiguous_fill_report,
        previous_employer_from_verified_history,
    )
    from .phase5_workday_cdpq_acceptance import assert_exact_origin, load_pilot
    from .phase5_workday_cdpq_account_resolution import _open_create_account_page
    from .phase5_workday_cdpq_authenticated_inventory import (
        CHALLENGE_WAIT_SECONDS, CONTINUE_LABELS, SIGN_IN_FAILURE_MARKERS,
        WAIT_SECONDS, _safe_field_inventory, _validate_authenticated_progress, _visible_count,
    )
    from .phase5_workday_cdpq_field_metadata_inventory import (
        FIELD_SELECTOR, _safe_field_metadata, _safe_one_field_metadata,
    )
    from .phase5_workday_cdpq_verification_resend import WorkdaySignInSink, _challenge_present, _unique_interactive
except ImportError:
    from phase5_cdpq_controlled_fill_core import (
        ControlledFillError, apply_plan, build_plan, match_live_metadata,
        metadata_difference, wait_for_stable_metadata, approved_conditional_preferred_names,
        approved_phone_layout, mark_step, record_failure, runner_mode,
        require_safe_fill_retry, require_reviewed_empty_retry,
        summarize_ambiguous_fill_report,
        previous_employer_from_verified_history,
    )
    from phase5_workday_cdpq_acceptance import assert_exact_origin, load_pilot
    from phase5_workday_cdpq_account_resolution import _open_create_account_page
    from phase5_workday_cdpq_authenticated_inventory import (
        CHALLENGE_WAIT_SECONDS, CONTINUE_LABELS, SIGN_IN_FAILURE_MARKERS,
        WAIT_SECONDS, _safe_field_inventory, _validate_authenticated_progress, _visible_count,
    )
    from phase5_workday_cdpq_field_metadata_inventory import (
        FIELD_SELECTOR, _safe_field_metadata, _safe_one_field_metadata,
    )
    from phase5_workday_cdpq_verification_resend import WorkdaySignInSink, _challenge_present, _unique_interactive


APPROVAL_PHRASE = "APPROVE CDPQ CONTROLLED FILL"
ONE_SESSION_APPROVAL_PHRASE = "APPROVE CDPQ ONE SESSION PILOT"
REVIEWED_RETRY_APPROVAL_PHRASE = "APPROVE CDPQ REVIEWED RETRY"
SECOND_RETRY_APPROVAL_PHRASE = "APPROVE CDPQ SECOND REVIEWED RETRY"
KEYBOARD_RETRY_APPROVAL_PHRASE = "APPROVE CDPQ KEYBOARD REVIEWED RETRY"
BOUND_RETRY_APPROVAL_PHRASE = "APPROVE CDPQ BOUND REVIEWED RETRY"
ORIGIN_RETRY_APPROVAL_PHRASE = "APPROVE CDPQ ORIGIN REVIEWED RETRY"
TRACE_RETRY_APPROVAL_PHRASE = "APPROVE CDPQ TRACE REVIEWED RETRY"
REPORT_NAME = "phase5_workday_cdpq_controlled_fill.json"
ORCHESTRATOR_NAME = "phase5_cdpq_pilot_status.json"
METADATA_NAME = "phase5_workday_cdpq_field_metadata_inventory.json"
DRIFT_REPORT_NAME = "phase5_workday_cdpq_field_drift_diagnostic.json"
ONE_SESSION_REPORT_NAME = "phase5_workday_cdpq_one_session_pilot.json"
REVIEWED_RETRY_REPORT_NAME = "phase5_workday_cdpq_reviewed_retry.json"
READONLY_RECONCILIATION_NAME = "phase5_workday_cdpq_readonly_reconciliation.json"
POST_RETRY_RECONCILIATION_NAME = "phase5_workday_cdpq_post_retry_reconciliation.json"
SECOND_RETRY_REPORT_NAME = "phase5_workday_cdpq_second_reviewed_retry.json"
POST_SECOND_RETRY_RECONCILIATION_NAME = "phase5_workday_cdpq_post_second_retry_reconciliation.json"
KEYBOARD_RETRY_REPORT_NAME = "phase5_workday_cdpq_keyboard_reviewed_retry.json"
POST_KEYBOARD_RETRY_RECONCILIATION_NAME = "phase5_workday_cdpq_post_keyboard_retry_reconciliation.json"
BOUND_RETRY_REPORT_NAME = "phase5_workday_cdpq_bound_reviewed_retry.json"
POST_BOUND_RETRY_RECONCILIATION_NAME = "phase5_workday_cdpq_post_bound_retry_reconciliation.json"
ORIGIN_RETRY_REPORT_NAME = "phase5_workday_cdpq_origin_reviewed_retry.json"
POST_ORIGIN_RETRY_RECONCILIATION_NAME = "phase5_workday_cdpq_post_origin_retry_reconciliation.json"
TRACE_RETRY_REPORT_NAME = "phase5_workday_cdpq_trace_reviewed_retry.json"


def _load_json(path: Path) -> dict[str, object]:
    if not path.is_file():
        raise ControlledFillError("checkpoint_missing")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise ControlledFillError("checkpoint_unreadable") from exc
    if not isinstance(data, dict):
        raise ControlledFillError("checkpoint_invalid")
    return data


class _LiveControl:
    def __init__(self, page, main, fingerprint: str, input_type: str, exact_origin: str,
                 *, text_entry_method: str = "fill", position: int | None = None,
                 expected_count: int | None = None, element_id: str | None = None,
                 field_context: str = ""):
        self.page = page
        self.main = main
        self.fingerprint = fingerprint
        self.input_type = input_type
        self.exact_origin = exact_origin
        if text_entry_method not in {"fill", "keyboard"}:
            raise ValueError("unsupported_text_entry_method")
        self.text_entry_method = text_entry_method
        if (position is None) != (expected_count is None):
            raise ValueError("bound_field_position_incomplete")
        self.position = position
        self.expected_count = expected_count
        self.element_id = element_id
        self.field_context = field_context

    def _locator(self):
        if self.element_id:
            assert_exact_origin(self.page.url, self.exact_origin)
            locator = self.main.locator(f"[id={json.dumps(self.element_id)}]")
            if locator.count() != 1:
                raise ControlledFillError("live_field_identity_changed")
            field = _safe_one_field_metadata(locator, exact_origin=self.exact_origin)
            if (field["field_fingerprint"] != self.fingerprint
                    or field["input_type"] != self.input_type):
                raise ControlledFillError("live_field_identity_changed")
            return locator
        if self.position is not None:
            # Workday can re-render between preflight and the first write. A
            # single-input check avoids another full-form evaluate_all scan.
            last_error = None
            for attempt in range(10):
                try:
                    assert_exact_origin(self.page.url, self.exact_origin)
                    visible = _visible_fields(self.main)
                    if visible.count() not in {self.expected_count, self.expected_count + 1}:
                        raise ControlledFillError("live_field_count_changed")
                    locator = visible.nth(self.position)
                    field = _safe_one_field_metadata(
                        locator, exact_origin=self.exact_origin,
                    )
                    if (field["field_fingerprint"] != self.fingerprint
                            or field["input_type"] != self.input_type):
                        raise ControlledFillError("live_field_identity_changed")
                    return locator
                except ValueError:
                    # An origin mismatch is a hard stop, never a retryable
                    # transient browser error.
                    raise
                except Exception as exc:
                    last_error = exc
                    if attempt < 9:
                        time.sleep(0.25)
            if isinstance(last_error, ControlledFillError):
                raise last_error
            raise ControlledFillError("live_field_lookup_unavailable") from last_error
        assert_exact_origin(self.page.url, self.exact_origin)
        fields = _safe_field_metadata(self.main, exact_origin=self.exact_origin)
        matches = [index for index, field in enumerate(fields)
                   if field["field_fingerprint"] == self.fingerprint
                   and field["input_type"] == self.input_type]
        if len(matches) != 1:
            raise ControlledFillError("live_field_identity_changed")
        visible = _visible_fields(self.main)
        if visible.count() != len(fields):
            raise ControlledFillError("live_field_count_changed")
        return visible.nth(matches[0])

    def read(self) -> str | bool:
        if self.field_context == "formField-countryPhoneCode":
            self._locator()
            selected = self.main.locator('[data-automation-id="formField-countryPhoneCode"] [data-automation-id="selectedItem"]')
            if selected.count() == 0:
                return ""
            if selected.count() != 1:
                raise ControlledFillError("phone_code_selection_ambiguous")
            code = re.search(r"\+\d{1,4}", selected.inner_text())
            if code is None:
                raise ControlledFillError("phone_code_selection_unreadable")
            return code.group()
        if self.input_type in {"checkbox", "radio"}:
            return bool(self._locator().is_checked())
        return str(self._locator().input_value())

    def fill(self, value: str | bool) -> None:
        if self.field_context == "formField-countryPhoneCode":
            if value != "+33":
                raise ControlledFillError("phone_code_requires_review")
            self._locator().fill(value)
            option = self.page.get_by_role("option", name=re.compile(r"^France\s*\(\+33\)$"))
            option.wait_for(state="visible", timeout=5000)
            assert_exact_origin(self.page.url, self.exact_origin)
            if option.count() != 1:
                raise ControlledFillError("phone_code_option_ambiguous")
            option.click()
            if self.read() != value:
                raise ControlledFillError("phone_code_selection_not_verified")
        elif self.input_type in {"checkbox", "radio"}:
            if type(value) is not bool:
                raise ControlledFillError("profile_answer_type_invalid")
            if self.input_type == "radio" and value is not True:
                raise ControlledFillError("radio_cannot_be_unchecked")
            locator = self._locator()
            action_error = None
            try:
                locator.check() if value else locator.uncheck()
            except Exception as exc:
                action_error = exc
            # Playwright checks the native state immediately after clicking.
            # A controlled checkbox may update asynchronously or be replaced.
            # Re-read the bound control; never repeat an uncertain click.
            for attempt in range(20):
                if self.read() is value:
                    return
                if attempt < 19:
                    time.sleep(0.1)
            raise ControlledFillError("checkbox_state_not_verified") from action_error
        else:
            if not isinstance(value, str):
                raise ControlledFillError("profile_answer_type_invalid")
            locator = self._locator()
            if self.text_entry_method == "keyboard":
                try:
                    locator.press_sequentially(value)
                except Exception as exc:
                    raise ControlledFillError("keyboard_entry_failed") from exc
            else:
                try:
                    locator.fill(value)
                except Exception as exc:
                    raise ControlledFillError("playwright_fill_failed") from exc


def _visible_fields(main):
    # Locators re-resolve after Workday re-renders. ElementHandle references
    # become stale when React replaces an input after the initial inventory.
    return main.locator(f":is({FIELD_SELECTOR}):visible")


def _require_stage(page, main, exact_origin: str) -> None:
    assert_exact_origin(page.url, exact_origin)
    heading = main.get_by_role("heading", name="My Information", exact=True)
    if heading.count() != 1 or not heading.is_visible():
        raise ControlledFillError("my_information_stage_changed")
    _validate_authenticated_progress(main.inner_text(timeout=5000), {})
    continue_count = sum(
        _visible_count(main.get_by_role("button", name=label, exact=True))
        for label in CONTINUE_LABELS
    )
    if continue_count != 1 or _visible_count(
        main.get_by_role("button", name=re.compile(r"^(Submit|Soumettre)$", re.IGNORECASE))
    ):
        raise ControlledFillError("unexpected_action_controls")


def _write_safe_report(path: Path, report: dict[str, object]) -> None:
    report["checked_at_utc"] = datetime.now(UTC).isoformat()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def _pause_before_browser_close(*, requested: bool, runtime: object | None) -> None:
    if requested and runtime is not None:
        print("Pause de 5 secondes dans le navigateur avant sa fermeture.")
        time.sleep(5)


def _complete_required_button_choice(page, main, exact_origin, context, desired, checkpoint) -> int:
    """Select one inspected option and verify its display; defaults are read first."""
    assert_exact_origin(page.url, exact_origin)
    group = main.locator(f'[data-automation-id={json.dumps(context)}]')
    button = group.get_by_role("button")
    if group.count() != 1 or button.count() != 1:
        raise ControlledFillError("required_choice_control_ambiguous")
    current = " ".join(button.inner_text().split())
    if current == desired:
        return 0
    if current not in {"", "Select One", "Select one", "Sélectionnez une option", "Sélectionner"}:
        raise ControlledFillError("existing_choice_value_conflict")
    button.click()
    option = page.get_by_role("option", name=desired, exact=True)
    option.wait_for(state="visible", timeout=5000)
    assert_exact_origin(page.url, exact_origin)
    if option.count() != 1:
        raise ControlledFillError("required_choice_option_ambiguous")
    checkpoint()
    option.click()
    for attempt in range(20):
        assert_exact_origin(page.url, exact_origin)
        if " ".join(button.inner_text().split()) == desired:
            return 1
        time.sleep(0.1)
    raise ControlledFillError("required_choice_readback_mismatch")


def _safe_validation_state(main):
    return main.locator('[data-automation-id^="formField-"]').evaluate_all(r"""roots => roots
      .filter(root => Array.from(root.querySelectorAll('[aria-invalid="true"], [role="alert"], [data-automation-id="errorMessage"]'))
        .some(el => el.getBoundingClientRect().width > 0 && el.getBoundingClientRect().height > 0 && getComputedStyle(el).visibility !== 'hidden'))
      .map(root => root.getAttribute('data-automation-id'))
      .filter(context => /^formField-[A-Za-z0-9_-]{1,100}$/.test(context || ''))""")


def _advance_to_my_experience(page, main, exact_origin: str,
                              report: dict[str, object],
                              checkpoint: Callable[[], None],
                              *, headless: bool = False) -> None:
    """Save this intermediate stage once and inventory the next stage."""
    _require_stage(page, main, exact_origin)
    if _challenge_present(page):
        raise ControlledFillError(
            "challenge_requires_headed_handoff" if headless else "manual_challenge_required"
        )
    controls = []
    for label in CONTINUE_LABELS:
        locator = main.get_by_role("button", name=label, exact=True)
        for index in range(locator.count()):
            candidate = locator.nth(index)
            if candidate.is_visible():
                controls.append(candidate)
    if len(controls) != 1:
        raise ControlledFillError("continue_control_ambiguous")
    # If the click times out or the response is ambiguous, this persisted bit
    # locks the pilot from attempting the same Continue action again.
    report["continue_clicked"] = True
    report["failure_category"] = "continue_result_unknown"
    checkpoint()
    mark_step(report, "continue_click")
    controls[0].click()
    mark_step(report, "my_experience_wait")
    deadline = time.monotonic() + WAIT_SECONDS
    challenge_deadline = None
    while True:
        assert_exact_origin(page.url, exact_origin)
        if _challenge_present(page):
            if headless:
                raise ControlledFillError("challenge_requires_headed_handoff")
            if challenge_deadline is None:
                challenge_deadline = time.monotonic() + CHALLENGE_WAIT_SECONDS
                print("HIGH PRIORITY: CAPTCHA detected. Solve it in the visible browser.")
            if time.monotonic() >= challenge_deadline:
                raise ControlledFillError("manual_captcha_timeout")
            time.sleep(1)
            continue
        if challenge_deadline is not None:
            challenge_deadline = None
            deadline = time.monotonic() + WAIT_SECONDS
        heading = main.get_by_role("heading", name="My Experience", exact=True)
        if heading.count() == 1 and heading.is_visible():
            break
        invalid = _safe_validation_state(main)
        if invalid:
            report["invalid_field_contexts"] = invalid
            raise ControlledFillError("intermediate_validation_failed")
        if time.monotonic() >= deadline:
            raise ControlledFillError("continue_result_not_confirmed")
        time.sleep(0.5)
    assert_exact_origin(page.url, exact_origin)
    if _visible_count(main.get_by_role(
        "button", name=re.compile(r"^(Submit|Soumettre)$", re.IGNORECASE)
    )):
        raise ControlledFillError("unexpected_final_submit_on_my_experience")
    report["workflow_stage"] = "my_experience"
    mark_step(report, "my_experience_inventory")
    report["next_stage_field_metadata"] = wait_for_stable_metadata(
        lambda: _safe_field_metadata(main, exact_origin=exact_origin),
        timeout_seconds=8, interval_seconds=0.35,
    )
    report["next_stage_field_inventory"] = _safe_field_inventory(main)
    report["status"] = "PASS"
    report["failure_category"] = ""
    report["next_action"] = "classify_my_experience_from_safe_report"


def run_gate(repo_root: Path, *, inspect_only: bool = False,
             advance_one_stage: bool = False, headless: bool = False,
             reviewed_retry: bool = False, second_retry: bool = False,
             keyboard_retry: bool = False, bound_retry: bool = False,
             origin_retry: bool = False, trace_retry: bool = False,
             reviewed_resume: tuple[str, str, str] | None = None) -> dict[str, object]:
    if reviewed_resume is not None:
        if (len(reviewed_resume) != 3 or len(set(reviewed_resume)) != 3
                or any(not re.fullmatch(r"phase5_workday_cdpq_[a-z0-9_]+\.json", name)
                       for name in reviewed_resume)):
            raise ControlledFillError("invalid_reviewed_report_names")
    if ((inspect_only and advance_one_stage)
            or ((reviewed_retry or second_retry or keyboard_retry or bound_retry
                 or origin_retry or trace_retry or reviewed_resume is not None)
                and not advance_one_stage)
            or sum((reviewed_retry, second_retry, keyboard_retry,
                    bound_retry, origin_retry, trace_retry, reviewed_resume is not None)) > 1):
        raise ControlledFillError("mode_conflict")
    pilot = load_pilot(repo_root / "config" / "workday_pilots.json")
    status = _load_json(repo_root / "runtime" / ORCHESTRATOR_NAME)
    metadata = _load_json(repo_root / "runtime" / METADATA_NAME)
    if inspect_only:
        previous = _load_json(repo_root / "runtime" / REPORT_NAME)
        if (
            previous.get("status") != "FAIL"
            or previous.get("failure_category") != "live_field_metadata_changed"
            or previous.get("personal_data_entered") is not False
            or previous.get("fields_changed") != 0
            or previous.get("exact_origin") != pilot.exact_origin
            or previous.get("job_requisition_id") != pilot.job_requisition_id
            or previous.get("application_submitted") is not False
        ):
            raise ControlledFillError("read_only_diagnostic_precondition_failed")
        if (
            status.get("checkpoint") != "ready_for_controlled_fill"
            or status.get("exact_origin") != pilot.exact_origin
            or status.get("job_requisition_id") != pilot.job_requisition_id
            or metadata.get("status") != "PASS"
            or metadata.get("exact_origin") != pilot.exact_origin
            or metadata.get("job_requisition_id") != pilot.job_requisition_id
            or metadata.get("workflow_stage") != "my_information"
            or metadata.get("field_values_read") is not False
            or not isinstance(metadata.get("field_metadata"), list)
        ):
            raise ControlledFillError("checkpoint_precondition_failed")
        plan = None
    else:
        candidate = _load_json(repo_root / "profile" / "job_application" / "candidate_profile.json")
        answers = candidate.get("answers")
        if not isinstance(answers, dict):
            raise ControlledFillError("candidate_profile_invalid")
        if "employment.history_complete_to_cv_linkedin" in answers:
            answers = dict(answers)
            answers["employment.cdpq_previous_worker"] = {
                "value": previous_employer_from_verified_history(
                    answers, ("CDPQ", "La Caisse", "Caisse de dépôt et placement du Québec")),
                "status": "verified", "scope": "application_form",
            }
        plan = build_plan(status, metadata, answers, exact_origin=pilot.exact_origin,
                          job_requisition_id=pilot.job_requisition_id)
        if advance_one_stage:
            diagnostic = _load_json(repo_root / "runtime" / DRIFT_REPORT_NAME)
            if (
                diagnostic.get("status") != "COMPATIBLE"
                or diagnostic.get("exact_origin") != pilot.exact_origin
                or diagnostic.get("job_requisition_id") != pilot.job_requisition_id
                or diagnostic.get("personal_data_entered") is not False
                or diagnostic.get("application_submitted") is not False
            ):
                raise ControlledFillError("compatible_diagnostic_required")
        previous_path = repo_root / "runtime" / (
            ONE_SESSION_REPORT_NAME if advance_one_stage else REPORT_NAME
        )
        if reviewed_retry or second_retry or keyboard_retry or bound_retry or origin_retry or trace_retry or reviewed_resume is not None:
            retry_path = repo_root / "runtime" / (
                reviewed_resume[2] if reviewed_resume is not None else
                TRACE_RETRY_REPORT_NAME if trace_retry else
                ORIGIN_RETRY_REPORT_NAME if origin_retry else
                BOUND_RETRY_REPORT_NAME if bound_retry else
                KEYBOARD_RETRY_REPORT_NAME if keyboard_retry else
                SECOND_RETRY_REPORT_NAME if second_retry else REVIEWED_RETRY_REPORT_NAME
            )
            if retry_path.exists():
                raise ControlledFillError("reviewed_retry_already_attempted")
            previous = _load_json(
                repo_root / "runtime" / (
                    reviewed_resume[0] if reviewed_resume is not None else
                    ORIGIN_RETRY_REPORT_NAME if trace_retry else
                    BOUND_RETRY_REPORT_NAME if origin_retry else
                    KEYBOARD_RETRY_REPORT_NAME if bound_retry else
                    SECOND_RETRY_REPORT_NAME if keyboard_retry else
                    REVIEWED_RETRY_REPORT_NAME if second_retry else
                    ONE_SESSION_REPORT_NAME
                )
            )
            reconciliation = _load_json(
                repo_root / "runtime" / (
                    reviewed_resume[1] if reviewed_resume is not None else
                    POST_ORIGIN_RETRY_RECONCILIATION_NAME if trace_retry else
                    POST_BOUND_RETRY_RECONCILIATION_NAME if origin_retry else
                    POST_KEYBOARD_RETRY_RECONCILIATION_NAME if bound_retry else
                    POST_SECOND_RETRY_RECONCILIATION_NAME if keyboard_retry else
                    POST_RETRY_RECONCILIATION_NAME if second_retry
                    else READONLY_RECONCILIATION_NAME
                )
            )
            require_reviewed_empty_retry(
                previous, reconciliation, exact_origin=pilot.exact_origin,
                job_requisition_id=pilot.job_requisition_id,
                allow_reconciled_continue=reviewed_resume is not None,
                allow_approved_values=reviewed_resume is not None,
            )
        elif previous_path.is_file():
            previous = _load_json(previous_path)
            require_safe_fill_retry(
                previous, exact_origin=pilot.exact_origin,
                job_requisition_id=pilot.job_requisition_id,
            )
    database = WorkflowDatabase(repo_root / "runtime" / "ats_automation.db")
    database.initialize()
    account = database.get_account("workday:cdpq")
    if account is None or account.exact_origin != pilot.exact_origin or account.state is not AccountState.AUTHENTICATED:
        raise ControlledFillError("account_not_authenticated")
    policy = AuthPolicy.from_file(repo_root / "config" / "auth_policy.json")
    injector = OnePasswordCliInjector(allowed_alias_prefix=policy.credential_alias_prefix,
                                     service_account_env=policy.service_account_env)
    lookup = injector.find_login_for_origin(pilot.exact_origin)
    if lookup.status is not CredentialLookupStatus.FOUND:
        raise ControlledFillError("exact_origin_credential_not_found")

    report: dict[str, object] = {
        "schema_version": "1.0.0", "checked_at_utc": datetime.now(UTC).isoformat(),
        "status": "FAIL", "exact_origin": pilot.exact_origin,
        "job_requisition_id": pilot.job_requisition_id,
        "browser_headless": headless,
        "workflow_stage": "not_observed", "field_count": len(metadata["field_metadata"]),
        "fields_changed": 0, "fields_verified": 0,
        "optional_fields_omitted": 0 if plan is None else sum(x.omit for x in plan),
        "personal_data_entered": False, "credential_secret_returned": False,
        "resume_uploaded": False, "continue_clicked": False, "application_submitted": False,
        "new_field_metadata": [], "field_drift": {},
        "conditional_fields_resolved": 0, "next_stage_field_inventory": {},
        "next_stage_field_metadata": [],
        "next_action": "manual_review", "failure_category": "",
        "failure_step": "browser_launch", "browser_page_closed_on_failure": None,
        "browser_close_failed": False,
    }
    report_path = repo_root / "runtime" / (
        reviewed_resume[2] if reviewed_resume is not None else
        TRACE_RETRY_REPORT_NAME if trace_retry else
        ORIGIN_RETRY_REPORT_NAME if origin_retry else
        BOUND_RETRY_REPORT_NAME if bound_retry else
        KEYBOARD_RETRY_REPORT_NAME if keyboard_retry else
        SECOND_RETRY_REPORT_NAME if second_retry else
        REVIEWED_RETRY_REPORT_NAME if reviewed_retry else
        DRIFT_REPORT_NAME if inspect_only else
        ONE_SESSION_REPORT_NAME if advance_one_stage else REPORT_NAME
    )
    runtime = None
    page = None
    main = None
    controls = None
    try:
        runtime = PlaywrightRuntime.launch(
            user_data_dir=repo_root / "runtime" / "workday-cdpq-account-discovery-profile",
            headless=headless, timeout_ms=30000,
        )
        page = runtime.active_native_page()
        mark_step(report, "job_entry")
        _open_create_account_page(page, pilot, {})
        main = page.get_by_role("main")
        if main.count() != 1 or not main.is_visible():
            raise ControlledFillError("application_main_changed")
        mark_step(report, "sign_in_navigation")
        _unique_interactive(main, ("Sign In", "Se connecter"),
                            missing_category="sign_in_missing",
                            ambiguous_category="sign_in_ambiguous").click()
        main.get_by_role("heading", name=re.compile(r"^(Sign In|Se connecter)$", re.IGNORECASE)).wait_for(state="visible")
        assert_exact_origin(page.url, pilot.exact_origin)
        mark_step(report, "credential_handoff")
        injector.inject(lookup.credential_alias, WorkdaySignInSink(page, pilot.exact_origin))
        mark_step(report, "sign_in_submit")
        _unique_interactive(main, ("Sign In", "Se connecter"),
                            missing_category="sign_in_submit_missing",
                            ambiguous_category="sign_in_submit_ambiguous").click()
        mark_step(report, "my_information_wait")
        deadline = time.monotonic() + WAIT_SECONDS
        challenge_deadline = None
        while True:
            assert_exact_origin(page.url, pilot.exact_origin)
            if _challenge_present(page):
                if headless:
                    raise ControlledFillError("challenge_requires_headed_handoff")
                if challenge_deadline is None:
                    challenge_deadline = time.monotonic() + CHALLENGE_WAIT_SECONDS
                    print("HIGH PRIORITY: CAPTCHA detected. Solve it in the visible browser.")
                if time.monotonic() >= challenge_deadline:
                    raise ControlledFillError("manual_captcha_timeout")
                time.sleep(1)
                continue
            if challenge_deadline is not None:
                challenge_deadline = None
                deadline = time.monotonic() + WAIT_SECONDS
            heading = main.get_by_role("heading", name="My Information", exact=True)
            if heading.count() == 1 and heading.is_visible():
                break
            if any(marker in main.inner_text(timeout=5000).casefold() for marker in SIGN_IN_FAILURE_MARKERS):
                raise ControlledFillError("sign_in_rejected")
            if time.monotonic() >= deadline:
                raise ControlledFillError("my_information_stage_not_observed")
            time.sleep(1)

        mark_step(report, "field_inventory")
        _require_stage(page, main, pilot.exact_origin)
        expected = metadata["field_metadata"]
        observed = _safe_field_metadata(main, exact_origin=pilot.exact_origin)
        report["workflow_stage"] = "my_information"
        report["field_drift"] = metadata_difference(expected, observed)
        if inspect_only:
            try:
                match_live_metadata(expected, observed)
            except ControlledFillError:
                report["status"] = "DRIFT"
                report["next_action"] = "review_safe_field_drift"
            else:
                report["status"] = "COMPATIBLE"
                report["next_action"] = "review_before_fresh_fill"
            return report
        def current_metadata():
            assert_exact_origin(page.url, pilot.exact_origin)
            if _challenge_present(page):
                raise ControlledFillError(
                    "challenge_requires_headed_handoff" if headless else "manual_challenge_required"
                )
            return _safe_field_metadata(main, exact_origin=pilot.exact_origin)

        # The old six-field inventory was captured before the phone section
        # mounted. Require the exact reviewed five additions before mutation.
        def approved_snapshot(fields):
            try:
                if advance_one_stage:
                    approved_phone_layout(expected, fields, answers, exact_origin=pilot.exact_origin)
                else:
                    match_live_metadata(expected, fields)
                return True
            except ControlledFillError:
                return False

        try:
            observed = wait_for_stable_metadata(current_metadata, accept=approved_snapshot)
        except ControlledFillError as exc:
            report["field_drift"] = metadata_difference(expected, current_metadata())
            raise exc
        report["field_drift"] = metadata_difference(expected, observed)
        approved_layout = expected
        if advance_one_stage:
            approved_layout, additions = approved_phone_layout(
                expected, observed, answers, exact_origin=pilot.exact_origin,
            )
            plan = plan + additions
            report["field_count"] = len(plan)
            report["optional_fields_omitted"] = sum(item.omit for item in plan)
        mark_step(report, "field_binding")
        match_live_metadata(approved_layout, observed)
        live_fields = _visible_fields(main)
        observed_again = current_metadata()
        if [f["field_fingerprint"] for f in observed_again] != [f["field_fingerprint"] for f in observed]:
            raise ControlledFillError("live_field_metadata_changed_during_binding")
        if live_fields.count() != len(observed):
            raise ControlledFillError("live_field_count_changed")
        positions = {str(field["field_fingerprint"]): index
                     for index, field in enumerate(observed)}
        controls = [_LiveControl(page, main, field.fingerprint, field.input_type,
                                 pilot.exact_origin, position=positions[field.fingerprint],
                                 expected_count=len(observed),
                                 element_id=live_fields.nth(positions[field.fingerprint]).get_attribute("id"),
                                 field_context=str(observed[positions[field.fingerprint]].get("field_context", "")),
                                 text_entry_method="keyboard" if keyboard_retry else "fill")
                    for field in plan]
        # Preflight all controls before marking a possible write. The callback
        # persists the uncertainty immediately before each attempted mutation.
        def checkpoint_before_mutation():
            report["personal_data_entered"] = True
            _write_safe_report(report_path, report)

        def record_active_field(field):
            report["active_field_fingerprint"] = field.fingerprint
            report["active_field_type"] = field.input_type

        def record_progress(changed, verified):
            report["fields_changed"] = changed
            report["fields_verified"] = verified
            _write_safe_report(report_path, report)

        mark_step(report, "required_choices")
        report["choice_controls_verified"] = 0
        report["choice_controls_changed"] = 0
        for context, key in (("formField-country", "contact.country"),
                             ("formField-phoneType", "contact.phone_type")):
            answer = answers.get(key, {})
            if (answer.get("status") != "verified" or answer.get("scope") != "application_form"
                    or not isinstance(answer.get("value"), str)):
                raise ControlledFillError("required_choice_answer_unverified")
            report["active_field_type"] = "choice"
            report["active_field_context"] = context
            report["choice_controls_changed"] += _complete_required_button_choice(
                page, main, pilot.exact_origin, context, answer["value"], checkpoint_before_mutation,
            )
            report["choice_controls_verified"] += 1
            _write_safe_report(report_path, report)

        mark_step(report, "field_readback_and_fill")
        changed, verified = apply_plan(
            plan, controls, before_mutation=checkpoint_before_mutation,
            on_field=record_active_field, on_progress=record_progress,
        )
        report["fields_changed"] = changed
        report["fields_verified"] = verified
        mark_step(report, "post_fill_validation")
        _require_stage(page, main, pilot.exact_origin)
        if _challenge_present(page):
            if headless:
                raise ControlledFillError("challenge_requires_headed_handoff")
            print("HIGH PRIORITY: CAPTCHA detected after field entry. Manual review required.")
            raise ControlledFillError("manual_challenge_required")
        after = wait_for_stable_metadata(
            current_metadata, timeout_seconds=8, interval_seconds=0.35,
        )
        try:
            match_live_metadata(approved_layout, after)
        except ControlledFillError:
            known = {field["field_fingerprint"] for field in approved_layout}
            new_fields = [field for field in after if field["field_fingerprint"] not in known]
            report["new_field_metadata"] = new_fields
            report["field_drift"] = metadata_difference(approved_layout, after)
            if not advance_one_stage:
                report["status"] = "NEEDS_RECLASSIFICATION"
                report["next_action"] = "classify_new_fields"
                return report
        if advance_one_stage:
            mark_step(report, "preferred_name")
            conditional_fields = approved_conditional_preferred_names(approved_layout, after, answers)
            report["field_count"] += len(conditional_fields)
            for conditional in conditional_fields:
                live_fields = _visible_fields(main)
                if live_fields.count() != len(after):
                    raise ControlledFillError("dynamic_field_count_changed")
                index = next(i for i, field in enumerate(after)
                             if field["field_fingerprint"] == conditional.fingerprint)
                extra = _LiveControl(page, main, conditional.fingerprint, "text", pilot.exact_origin,
                                     element_id=live_fields.nth(index).get_attribute("id"))
                record_active_field(conditional)
                current = extra.read()
                allowed = ["", conditional.value]
                if conditional.answer_key == "identity.preferred_name":
                    legal = answers.get("identity.first_name", {})
                    if legal.get("status") == "verified" and legal.get("scope") == "application_form":
                        allowed.append(legal.get("value"))
                if current not in allowed:
                    raise ControlledFillError("existing_conditional_value_conflict")
                if current != conditional.value:
                    checkpoint_before_mutation()
                    extra.fill(conditional.value)
                    report["fields_changed"] += 1
                if extra.read() != conditional.value:
                    raise ControlledFillError("conditional_readback_mismatch")
                report["conditional_fields_resolved"] += 1
                report["fields_verified"] += 1
                _write_safe_report(report_path, report)
                after_again = wait_for_stable_metadata(
                    current_metadata, timeout_seconds=5, interval_seconds=0.35,
                )
                if [f["field_fingerprint"] for f in after_again] != [f["field_fingerprint"] for f in after]:
                    raise ControlledFillError("new_fields_after_conditional_answer")
            _advance_to_my_experience(
                page, main, pilot.exact_origin, report,
                checkpoint=lambda: _write_safe_report(report_path, report),
                headless=headless,
            )
        else:
            report["status"] = "PASS"
            report["next_action"] = "prepare_my_experience_gate"
        return report
    except Exception as exc:
        if report["personal_data_entered"]:
            report["fields_changed"] = "unknown_after_failure"
            if controls is not None and not report["continue_clicked"]:
                # Closing an unsaved Workday page can discard values. Observe
                # this same session before closing; retain counts, never values.
                try:
                    _require_stage(page, main, pilot.exact_origin)
                    counts = {"approved_matches": 0, "empty": 0, "conflicts": 0,
                              "omitted_empty": 0, "omitted_populated": 0}
                    for field, control in zip(plan, controls, strict=True):
                        current = control.read()
                        empty = current is False if field.input_type in {"checkbox", "radio"} else current == ""
                        if field.omit:
                            counts["omitted_empty" if empty else "omitted_populated"] += 1
                        elif current == field.value and type(current) is type(field.value):
                            counts["approved_matches"] += 1
                        else:
                            counts["empty" if empty else "conflicts"] += 1
                    report["same_session_reconciliation"] = {"status": "PASS", "counts": counts}
                except Exception:
                    report["same_session_reconciliation"] = {"status": "unavailable"}
            # If a checkbox revealed additional fields before a browser
            # readback failure, capture metadata only for review.
            try:
                current = _safe_field_metadata(main, exact_origin=pilot.exact_origin)
                known = {field["field_fingerprint"] for field in metadata["field_metadata"]}
                report["new_field_metadata"] = [
                    field for field in current if field["field_fingerprint"] not in known
                ]
                if report["new_field_metadata"]:
                    report["next_action"] = "classify_new_fields_before_retry"
            except Exception:
                pass
        record_failure(report, exc, page)
        raise
    finally:
        try:
            if runtime is not None:
                try:
                    _pause_before_browser_close(requested=origin_retry or trace_retry or reviewed_resume is not None,
                                                runtime=runtime)
                    runtime.close()
                except Exception as close_exc:
                    report["browser_close_failed"] = True
                    if not report["failure_category"]:
                        mark_step(report, "browser_close")
                        record_failure(report, close_exc, page)
                        raise
        finally:
            _write_safe_report(report_path, report)


def main() -> int:
    if sys.argv[1:] == ["--reconcile-report"]:
        try:
            existing = _load_json(Path(__file__).resolve().parents[1] / "runtime" /
                                  ONE_SESSION_REPORT_NAME)
        except ControlledFillError as exc:
            print(f"FAILED: {exc}")
            return 1
        print(json.dumps(summarize_ambiguous_fill_report(existing), sort_keys=True))
        return 0
    reviewed_retry = sys.argv[1:] == ["--reviewed-retry"]
    second_retry = sys.argv[1:] == ["--second-reviewed-retry"]
    keyboard_retry = sys.argv[1:] == ["--keyboard-reviewed-retry"]
    bound_retry = sys.argv[1:] == ["--bound-reviewed-retry"]
    origin_retry = sys.argv[1:] == ["--origin-reviewed-retry"]
    trace_retry = sys.argv[1:] == ["--trace-reviewed-retry"]
    if reviewed_retry or second_retry or keyboard_retry or bound_retry or origin_retry or trace_retry:
        inspect_only, advance_one_stage, headless_advance = False, True, False
    else:
        try:
            inspect_only, advance_one_stage, headless_advance = runner_mode(sys.argv[1:])
        except ControlledFillError:
            print("FAILED: unsupported mode")
            return 2
    print("=" * 60)
    print("Phase 5 Workday CDPQ field drift diagnostic" if inspect_only
          else "Phase 5 Workday CDPQ one-session pilot" if advance_one_stage
          else "Phase 5 Workday CDPQ controlled My Information fill")
    print("=" * 60)
    if inspect_only:
        print("This diagnostic signs in and compares field definitions only.")
        print("It never reads form values or fills fields.")
    else:
        print("This Gate fills only verified profile fields and checks browser readback.")
        if advance_one_stage:
            print("It saves My Information once, then inventories My Experience.")
            print("It does not upload a CV or submit an application.")
            if headless_advance:
                print("Browser mode: headless. Challenges stop for a headed handoff.")
        else:
            print("It does not click Continue, upload a CV, or submit an application.")
        phrase = (TRACE_RETRY_APPROVAL_PHRASE if trace_retry else
                  ORIGIN_RETRY_APPROVAL_PHRASE if origin_retry else
                  BOUND_RETRY_APPROVAL_PHRASE if bound_retry else
                  KEYBOARD_RETRY_APPROVAL_PHRASE if keyboard_retry else
                  SECOND_RETRY_APPROVAL_PHRASE if second_retry else
                  REVIEWED_RETRY_APPROVAL_PHRASE if reviewed_retry else
                  ONE_SESSION_APPROVAL_PHRASE if advance_one_stage else APPROVAL_PHRASE)
        if input(f"Type {phrase} to continue: ").strip() != phrase:
            print("CANCELLED: no Workday action occurred.")
            return 2
    try:
        report = run_gate(Path(__file__).resolve().parents[1],
                          inspect_only=inspect_only, advance_one_stage=advance_one_stage,
                          headless=headless_advance, reviewed_retry=reviewed_retry,
                          second_retry=second_retry, keyboard_retry=keyboard_retry,
                          bound_retry=bound_retry, origin_retry=origin_retry,
                          trace_retry=trace_retry)
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__}")
        safe_path = Path(__file__).resolve().parents[1] / "runtime" / (
            TRACE_RETRY_REPORT_NAME if trace_retry else
            ORIGIN_RETRY_REPORT_NAME if origin_retry else
            BOUND_RETRY_REPORT_NAME if bound_retry else
            KEYBOARD_RETRY_REPORT_NAME if keyboard_retry else
            SECOND_RETRY_REPORT_NAME if second_retry else
            REVIEWED_RETRY_REPORT_NAME if reviewed_retry else
            DRIFT_REPORT_NAME if inspect_only else
            ONE_SESSION_REPORT_NAME if advance_one_stage else REPORT_NAME
        )
        try:
            safe = _load_json(safe_path)
            print(f"Failure step: {safe.get('failure_step', 'unknown')}")
            print(f"Browser page closed on failure: {safe.get('browser_page_closed_on_failure')}")
            if safe.get("failure_cause_category"):
                print(f"Safe failure cause: {safe['failure_cause_category']}")
            print(f"Personal data may have been entered: {safe.get('personal_data_entered')}")
            print(f"Continue may have been clicked: {safe.get('continue_clicked')}")
        except ControlledFillError:
            pass
        if isinstance(exc, ControlledFillError):
            print(f"Failure category: {exc}")
            if str(exc) in {"stable_field_metadata_not_observed", "live_field_metadata_changed"}:
                safe_path = Path(__file__).resolve().parents[1] / "runtime" / (
                    ONE_SESSION_REPORT_NAME if advance_one_stage else REPORT_NAME
                )
                try:
                    safe = _load_json(safe_path)
                    if safe.get("personal_data_entered") is False:
                        difference = safe.get("field_drift", {})
                        if isinstance(difference, dict):
                            print("Expected only (safe metadata):",
                                  json.dumps(difference.get("expected_only", []), ensure_ascii=False))
                            print("Observed only (safe metadata):",
                                  json.dumps(difference.get("observed_only", []), ensure_ascii=False))
                            print("Changed semantics (safe metadata):",
                                  json.dumps(difference.get("changed_semantics", []), ensure_ascii=False))
                except ControlledFillError:
                    pass
        print("Do not retry automatically. No CV was uploaded and no application was submitted.")
        return 1
    if inspect_only:
        difference = report["field_drift"]
        print(f"Status: {report['status']}")
        print(f"Expected fields: {difference['expected_count']}; observed fields: {difference['observed_count']}")
        print(f"Reordered: {difference['reordered']}")
        print("Expected only (safe metadata):", json.dumps(difference["expected_only"], ensure_ascii=False))
        print("Observed only (safe metadata):", json.dumps(difference["observed_only"], ensure_ascii=False))
        print("Changed semantics (safe metadata):", json.dumps(difference["changed_semantics"], ensure_ascii=False))
        print(f"Safe report: {Path(__file__).resolve().parents[1] / 'runtime' / DRIFT_REPORT_NAME}")
        print("Form values read: no; personal data entered: no; application submitted: no.")
        return 0
    print(f"Status: {report['status']}")
    print(f"Fields verified: {report['fields_verified']}/{report['field_count']}")
    if advance_one_stage:
        print(f"Conditional preferred name fields resolved: {report['conditional_fields_resolved']}")
        print(f"Stage reached: {report['workflow_stage']}")
        print(f"Next-stage visible fields inventoried: {len(report['next_stage_field_metadata'])}")
    print(f"New fields requiring classification: {len(report['new_field_metadata'])}")
    print(f"Next action: {report['next_action']}")
    print(f"Continue clicked: {'yes' if report['continue_clicked'] else 'no'}; "
          "CV uploaded: no; application submitted: no.")
    if not advance_one_stage:
        print("Field changes on this page may not survive closing this browser session.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
