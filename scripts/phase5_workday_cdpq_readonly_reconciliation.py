"""Observe the ambiguous CDPQ fill without changing application fields or stages."""

from __future__ import annotations

import json
import re
import sqlite3
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from ats_automation.auth import AuthPolicy, CredentialLookupStatus, OnePasswordCliInjector
from ats_automation.browser.playwright_runtime import PlaywrightRuntime
from ats_automation.enums import AccountState

try:
    from .phase5_cdpq_controlled_fill_core import (
        ControlledFillError, approved_conditional_preferred_names,
        approved_phone_layout, build_plan, match_live_metadata,
        wait_for_stable_metadata, SAFE_BROWSER_CAUSES,
        previous_employer_from_verified_history,
    )
    from .phase5_workday_cdpq_acceptance import assert_exact_origin, load_pilot
    from .phase5_workday_cdpq_account_resolution import _open_create_account_page
    from .phase5_workday_cdpq_authenticated_inventory import (
        CHALLENGE_WAIT_SECONDS, SIGN_IN_FAILURE_MARKERS, WAIT_SECONDS,
    )
    from .phase5_workday_cdpq_controlled_fill import (
        _LiveControl, _require_stage, _write_safe_report,
    )
    from .phase5_workday_cdpq_field_metadata_inventory import _safe_field_metadata
    from .phase5_workday_cdpq_verification_resend import (
        WorkdaySignInSink, _challenge_present, _unique_interactive,
    )
except ImportError:
    from phase5_cdpq_controlled_fill_core import (
        ControlledFillError, approved_conditional_preferred_names,
        approved_phone_layout, build_plan, match_live_metadata,
        wait_for_stable_metadata, SAFE_BROWSER_CAUSES,
        previous_employer_from_verified_history,
    )
    from phase5_workday_cdpq_acceptance import assert_exact_origin, load_pilot
    from phase5_workday_cdpq_account_resolution import _open_create_account_page
    from phase5_workday_cdpq_authenticated_inventory import (
        CHALLENGE_WAIT_SECONDS, SIGN_IN_FAILURE_MARKERS, WAIT_SECONDS,
    )
    from phase5_workday_cdpq_controlled_fill import (
        _LiveControl, _require_stage, _write_safe_report,
    )
    from phase5_workday_cdpq_field_metadata_inventory import _safe_field_metadata
    from phase5_workday_cdpq_verification_resend import (
        WorkdaySignInSink, _challenge_present, _unique_interactive,
    )


REPORT_NAME = "phase5_workday_cdpq_readonly_reconciliation.json"
POST_RETRY_REPORT_NAME = "phase5_workday_cdpq_post_retry_reconciliation.json"
REVIEWED_RETRY_REPORT_NAME = "phase5_workday_cdpq_reviewed_retry.json"
POST_SECOND_RETRY_REPORT_NAME = "phase5_workday_cdpq_post_second_retry_reconciliation.json"
SECOND_RETRY_REPORT_NAME = "phase5_workday_cdpq_second_reviewed_retry.json"
POST_KEYBOARD_RETRY_REPORT_NAME = "phase5_workday_cdpq_post_keyboard_retry_reconciliation.json"
KEYBOARD_RETRY_REPORT_NAME = "phase5_workday_cdpq_keyboard_reviewed_retry.json"
POST_BOUND_RETRY_REPORT_NAME = "phase5_workday_cdpq_post_bound_retry_reconciliation.json"
BOUND_RETRY_REPORT_NAME = "phase5_workday_cdpq_bound_reviewed_retry.json"
POST_ORIGIN_RETRY_REPORT_NAME = "phase5_workday_cdpq_post_origin_retry_reconciliation.json"
ORIGIN_RETRY_REPORT_NAME = "phase5_workday_cdpq_origin_reviewed_retry.json"
POST_TRACE_RETRY_REPORT_NAME = "phase5_workday_cdpq_post_trace_retry_reconciliation.json"
TRACE_RETRY_REPORT_NAME = "phase5_workday_cdpq_trace_reviewed_retry.json"


def _json(path: Path) -> dict[str, object]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ControlledFillError("invalid_local_checkpoint")
    return data


def require_ambiguous_pilot(report: dict[str, object], *, origin: str, requisition: str,
                            allow_continue: bool = False) -> None:
    if not (
        report.get("status") == "FAIL"
        and report.get("exact_origin") == origin
        and report.get("job_requisition_id") == requisition
        and report.get("workflow_stage") == "my_information"
        and report.get("personal_data_entered") is True
        and report.get("fields_changed") == "unknown_after_failure"
        and (report.get("continue_clicked") is False or
             (allow_continue and report.get("continue_clicked") is True
              and report.get("failure_category") in {"continue_result_not_confirmed", "intermediate_validation_failed"}))
        and report.get("application_submitted") is False
    ):
        raise ControlledFillError("ambiguous_pilot_precondition_changed")


def _account_authenticated(db_path: Path, origin: str) -> bool:
    # A read-only SQLite URI prevents diagnostic preflight from modifying state.
    with sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True) as db:
        row = db.execute(
            "SELECT exact_origin, state FROM ats_accounts WHERE account_key = ?",
            ("workday:cdpq",),
        ).fetchone()
    return bool(row and row[0] == origin and row[1] == AccountState.AUTHENTICATED.value)


def _approved_layout(expected, observed, answers, origin):
    preferred = [f for f in observed if f.get("semantic_scope") == "preferred_name" or f.get("normalized_label") in {
        "preferred_name", "preferred_first_name", "preferred_given_name",
    }]
    if len(preferred) > 2:
        raise ControlledFillError("dynamic_field_layout_ambiguous")
    base = [f for f in observed if f not in preferred]
    approved, additions = approved_phone_layout(expected, base, answers, exact_origin=origin,
                                                allow_missing_group_answer=True)
    match_live_metadata(approved, base)
    conditional = approved_conditional_preferred_names(approved, observed, answers)
    return approved, additions, conditional


def classify_values(plan, read_value, on_result=None) -> dict[str, int]:
    """Only aggregate comparisons leave this function; values stay in memory."""
    counts = {"approved_matches": 0, "empty": 0, "conflicts": 0,
              "omitted_empty": 0, "omitted_populated": 0}
    for field in plan:
        current = read_value(field)
        empty = current is False if field.input_type in {"checkbox", "radio"} else current == ""
        if field.omit:
            state = "omitted_empty" if empty else "omitted_populated"
        elif current == field.value and type(current) is type(field.value):
            state = "approved_matches"
        elif empty:
            state = "empty"
        else:
            state = "conflicts"
        counts[state] += 1
        if on_result is not None:
            on_result(field, state)
    return counts


def _write_report(path: Path, report: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def run_reconciliation(repo_root: Path, *, reviewed_retry: bool = False,
                       second_retry: bool = False,
                       keyboard_retry: bool = False,
                       bound_retry: bool = False,
                       origin_retry: bool = False,
                       trace_retry: bool = False,
                       reviewed_source: tuple[str, str] | None = None,
                       inspect_after_pass: bool = False) -> dict[str, object]:
    if reviewed_source is not None and (len(reviewed_source) != 2 or len(set(reviewed_source)) != 2
            or any(not re.fullmatch(r"phase5_workday_cdpq_[a-z0-9_]+\.json", name) for name in reviewed_source)):
        raise ControlledFillError("invalid_reviewed_report_names")
    if sum((reviewed_retry, second_retry, keyboard_retry, bound_retry, origin_retry, trace_retry,
            reviewed_source is not None)) > 1:
        raise ControlledFillError("mode_conflict")
    pilot = load_pilot(repo_root / "config" / "workday_pilots.json")
    previous = _json(repo_root / "runtime" / (
        reviewed_source[0] if reviewed_source is not None else
        TRACE_RETRY_REPORT_NAME if trace_retry else
        ORIGIN_RETRY_REPORT_NAME if origin_retry else
        BOUND_RETRY_REPORT_NAME if bound_retry else
        KEYBOARD_RETRY_REPORT_NAME if keyboard_retry else
        SECOND_RETRY_REPORT_NAME if second_retry else
        REVIEWED_RETRY_REPORT_NAME if reviewed_retry else
        "phase5_workday_cdpq_one_session_pilot.json"
    ))
    if inspect_after_pass:
        if (reviewed_source is None or previous.get("status") != "PASS"
                or previous.get("exact_origin") != pilot.exact_origin
                or previous.get("job_requisition_id") != pilot.job_requisition_id
                or previous.get("workflow_stage") != "my_experience"
                or previous.get("continue_clicked") is not True
                or previous.get("application_submitted") is not False):
            raise ControlledFillError("passed_experience_checkpoint_required")
    else:
        require_ambiguous_pilot(previous, origin=pilot.exact_origin,
                                requisition=pilot.job_requisition_id,
                                allow_continue=reviewed_source is not None)
    status = _json(repo_root / "runtime" / "phase5_cdpq_pilot_status.json")
    metadata = _json(repo_root / "runtime" / "phase5_workday_cdpq_field_metadata_inventory.json")
    candidate = _json(repo_root / "profile" / "job_application" / "candidate_profile.json")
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
    if not _account_authenticated(repo_root / "runtime" / "ats_automation.db", pilot.exact_origin):
        raise ControlledFillError("account_not_authenticated")
    policy = AuthPolicy.from_file(repo_root / "config" / "auth_policy.json")
    injector = OnePasswordCliInjector(allowed_alias_prefix=policy.credential_alias_prefix,
                                     service_account_env=policy.service_account_env)
    lookup = injector.find_login_for_origin(pilot.exact_origin)
    if lookup.status is not CredentialLookupStatus.FOUND:
        raise ControlledFillError("exact_origin_credential_not_found")

    report = {
        "schema_version": "1.0.0", "checked_at_utc": datetime.now(UTC).isoformat(),
        "status": "FAIL", "exact_origin": pilot.exact_origin,
        "job_requisition_id": pilot.job_requisition_id,
        "workflow_stage": "not_observed", "failure_category": "",
        "field_count": 0, "counts": {}, "outcome": "not_observed",
        "personal_data_entered": False, "resume_uploaded": False,
        "continue_clicked": False, "application_submitted": False,
        "retry_authorized": False, "next_action": "manual_review",
    }
    path = repo_root / "runtime" / (
        reviewed_source[1] if reviewed_source is not None else
        POST_TRACE_RETRY_REPORT_NAME if trace_retry else
        POST_ORIGIN_RETRY_REPORT_NAME if origin_retry else
        POST_BOUND_RETRY_REPORT_NAME if bound_retry else
        POST_KEYBOARD_RETRY_REPORT_NAME if keyboard_retry else
        POST_SECOND_RETRY_REPORT_NAME if second_retry else
        POST_RETRY_REPORT_NAME if reviewed_retry else REPORT_NAME
    )
    runtime = None
    try:
        runtime = PlaywrightRuntime.launch(
            user_data_dir=repo_root / "runtime" / "workday-cdpq-account-discovery-profile",
            headless=False, timeout_ms=30000,
        )
        page = runtime.active_native_page()
        _open_create_account_page(page, pilot, {})
        main = page.get_by_role("main")
        if main.count() != 1 or not main.is_visible():
            raise ControlledFillError("application_main_changed")
        _unique_interactive(main, ("Sign In", "Se connecter"),
                            missing_category="sign_in_missing",
                            ambiguous_category="sign_in_ambiguous").click()
        main.get_by_role("heading", name=re.compile(r"^(Sign In|Se connecter)$", re.IGNORECASE)).wait_for(state="visible")
        assert_exact_origin(page.url, pilot.exact_origin)
        injector.inject(lookup.credential_alias, WorkdaySignInSink(page, pilot.exact_origin))
        _unique_interactive(main, ("Sign In", "Se connecter"),
                            missing_category="sign_in_submit_missing",
                            ambiguous_category="sign_in_submit_ambiguous").click()
        deadline = time.monotonic() + WAIT_SECONDS
        challenge_deadline = None
        while True:
            assert_exact_origin(page.url, pilot.exact_origin)
            if _challenge_present(page):
                if challenge_deadline is None:
                    challenge_deadline = time.monotonic() + CHALLENGE_WAIT_SECONDS
                    print("CAPTCHA détecté : résolution manuelle dans le navigateur visible.")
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
            experience = main.get_by_role("heading", name="My Experience", exact=True)
            if reviewed_source is not None and experience.count() == 1 and experience.is_visible():
                report.update(status="PASS", workflow_stage="my_experience", outcome="advanced_confirmed")
                report["field_metadata"] = wait_for_stable_metadata(
                    lambda: _safe_field_metadata(main, exact_origin=pilot.exact_origin))
                report["field_count"] = len(report["field_metadata"])
                report["experience_structure"] = main.locator('[data-automation-id]').evaluate_all(r"""els => els
                  .map(el => ({tag: el.tagName.toLowerCase(), automation: el.getAttribute('data-automation-id'), role: el.getAttribute('role')}))
                  .filter(el => /^[a-zA-Z0-9_-]{1,100}$/.test(el.automation || ''))""")
                report["file_inputs"] = main.locator('input[type="file"]').evaluate_all("els => els.map(el => ({multiple: el.multiple, accept: el.accept}))")
                return report
            if any(marker in main.inner_text(timeout=5000).casefold() for marker in SIGN_IN_FAILURE_MARKERS):
                raise ControlledFillError("sign_in_rejected")
            if time.monotonic() >= deadline:
                body_text = page.locator("body").inner_text(timeout=5000).casefold()
                report["page_markers"] = [marker for marker in (
                    "candidate home", "my applications", "application status", "in progress",
                    "continue application", "already applied", "already started", "sign in",
                    "draft", "application submitted", "start your application", "my experience",
                    "resume application", "r04871", "my information",
                ) if marker in body_text]
                report["available_actions"] = []
                report["visible_stage_headings"] = page.get_by_role("heading").evaluate_all(r"""els => els
                  .filter(el => el.getBoundingClientRect().width > 0 && el.getBoundingClientRect().height > 0)
                  .map(el => ({tag: el.tagName.toLowerCase(), stages: ['My Information','My Experience','Application Questions','Voluntary Disclosures','Review']
                    .filter(stage => (el.innerText || '').includes(stage))})).filter(el => el.stages.length)""")
                report["main_count"] = main.count()
                report["flow_containers"] = page.locator('[data-automation-id^="applyFlow"]').evaluate_all(r"""els => els
                  .filter(el => el.getBoundingClientRect().width > 0 && el.getBoundingClientRect().height > 0)
                  .map(el => el.getAttribute('data-automation-id')).filter(x => /^[a-zA-Z0-9_-]{1,100}$/.test(x))""")
                try:
                    report["unclassified_field_metadata"] = _safe_field_metadata(main, exact_origin=pilot.exact_origin)
                except Exception:
                    report["unclassified_field_metadata"] = []
                for role in ("button", "link"):
                    for label in ("Continue Application", "Continue", "Resume Application", "View Application",
                                  "Edit Application", "Candidate Home", "My Applications", "Sign In", "Apply",
                                  "Cancel", "OK", "View", "Edit", "Start Application", "Continue Applying",
                                  "Save and Continue", "Back", "Go Back"):
                        locators = page.get_by_role(role, name=label, exact=True)
                        count = sum(locators.nth(i).is_visible() for i in range(locators.count()))
                        if count:
                            report["available_actions"].append({"role": role, "label": label, "count": count})
                raise ControlledFillError("my_information_stage_not_observed")
            time.sleep(1)

        _require_stage(page, main, pilot.exact_origin)
        report["workflow_stage"] = "my_information"
        expected = metadata["field_metadata"]
        def current_metadata():
            assert_exact_origin(page.url, pilot.exact_origin)
            if _challenge_present(page):
                raise ControlledFillError("manual_challenge_required")
            return _safe_field_metadata(main, exact_origin=pilot.exact_origin)
        def approved_snapshot(fields):
            try:
                _approved_layout(expected, fields, answers, pilot.exact_origin)
                return True
            except ControlledFillError:
                return False
        observed = wait_for_stable_metadata(current_metadata, accept=approved_snapshot)
        approved, additions, conditional = _approved_layout(
            expected, observed, answers, pilot.exact_origin,
        )
        full_plan = plan + additions + conditional
        if len(full_plan) != len(observed):
            raise ControlledFillError("field_plan_count_changed")
        report["field_count"] = len(full_plan)
        if trace_retry or reviewed_source is not None:
            report["control_structure"] = main.locator("input:visible").evaluate_all(r"""els => els.map(el => {
              const ancestors = []; let node = el;
              for (let i = 0; node && i < 8; i++, node = node.parentElement) {
                const automation = node.getAttribute('data-automation-id') || '';
                if (/^[a-zA-Z0-9_-]{1,100}$/.test(automation)) ancestors.push(automation);
              }
              return {type: el.type, has_id: !!el.id, ancestors};
            })""")
            report["phone_component_structure"] = main.locator('[data-automation-id="formField-countryPhoneCode"]').evaluate_all(r"""els => els.flatMap(root => Array.from(root.querySelectorAll('*')).map(el => ({
              tag: el.tagName.toLowerCase(), role: el.getAttribute('role'),
              automation: /^[a-zA-Z0-9_-]{1,100}$/.test(el.getAttribute('data-automation-id') || '') ? el.getAttribute('data-automation-id') : null
            })).filter(el => el.role || el.automation))""")
            report["form_groups"] = main.locator('[data-automation-id^="formField-"]').evaluate_all(r"""els => els.map(root => {
              const label = root.querySelector('label, legend, [data-automation-id="formLabel"]');
              return {context: root.getAttribute('data-automation-id'),
                label: label ? label.textContent.trim().slice(0, 180) : '',
                required: !!label && label.textContent.includes('*'),
                control_types: Array.from(root.querySelectorAll('input, select, button, [role="combobox"]'))
                  .map(el => el.getAttribute('type') || el.getAttribute('role') || el.tagName.toLowerCase())};
            })""")
            phone_selected = main.locator('[data-automation-id="formField-countryPhoneCode"] [data-automation-id="selectedItem"]')
            report["phone_selected_count"] = phone_selected.count()
            if phone_selected.count() == 1:
                code = re.search(r"\+\d{1,4}", phone_selected.inner_text())
                report["phone_selected_matches_approved"] = bool(code and code.group() == "+33")
            group = main.locator('[data-automation-id="formField-candidateIsPreviousWorker"]')
            if group.count() == 1:
                text = group.inner_text()
                report["previous_worker_question"] = {
                    "label": " ".join(text.split())[:500],
                    "required_marker": "*" in text,
                    "previous_worker_semantics": bool(re.search(r"previous|formerly|already|ever|worked", text, re.I)),
                }
        positions = {str(field["field_fingerprint"]): index
                     for index, field in enumerate(observed)}
        if len(positions) != len(observed):
            raise ControlledFillError("duplicate_live_field_fingerprint")
        # Every control read rechecks exact origin and its field fingerprint.
        def read_value(field):
            _require_stage(page, main, pilot.exact_origin)
            if _challenge_present(page):
                raise ControlledFillError("manual_challenge_required")
            return _LiveControl(page, main, field.fingerprint, field.input_type,
                                pilot.exact_origin,
                                position=positions[field.fingerprint],
                                expected_count=len(observed),
                                field_context=str(observed[positions[field.fingerprint]].get("field_context", ""))).read()
        report["field_readback_states"] = []
        def record_read_state(field, state):
            report["field_readback_states"].append({
                "field_fingerprint": field.fingerprint, "input_type": field.input_type,
                "answer_key": field.answer_key, "state": state,
                "field_context": observed[positions[field.fingerprint]].get("field_context", ""),
            })
        report["counts"] = classify_values(full_plan, read_value, record_read_state)
        report["binding_strategy"] = "single_control_identity"
        text_fields = [field for field in full_plan
                       if field.input_type in {"text", "email", "tel"}]
        text_controls = [
            _LiveControl(page, main, field.fingerprint, field.input_type,
                         pilot.exact_origin, position=positions[field.fingerprint],
                         expected_count=len(observed))._locator()
            for field in text_fields
        ]
        report["text_control_count"] = len(text_controls)
        report["text_controls_visible"] = sum(control.is_visible() for control in text_controls)
        report["text_controls_enabled"] = sum(control.is_enabled() for control in text_controls)
        report["text_controls_editable"] = sum(control.is_editable() for control in text_controls)
        report["first_text_control_editable"] = (
            text_controls[0].is_editable() if text_controls else None
        )
        if text_controls:
            try:
                # Playwright's trial checks actionability without clicking.
                text_controls[0].click(trial=True, timeout=5000)
            except Exception as exc:
                report["first_text_trial_actionable"] = False
                report["first_text_trial_error_type"] = type(exc).__name__
            else:
                report["first_text_trial_actionable"] = True
        if bound_retry or origin_retry:
            # Reproduce the last read-only boundary before a proposed write:
            # persist a separate safe checkpoint, then re-resolve and read the
            # first input. This never invokes fill or clicks Continue.
            _write_safe_report(
                repo_root / "runtime" / "phase5_workday_cdpq_readonly_checkpoint_probe.json",
                report.copy(),
            )
            report["post_checkpoint_read_status"] = "not_started"
            try:
                read_value(full_plan[0])
            except Exception as exc:
                message = str(exc).casefold()
                report["post_checkpoint_read_status"] = "FAIL"
                report["post_checkpoint_read_error_type"] = type(exc).__name__
                report["post_checkpoint_read_error_category"] = next(
                    (category for marker, category in SAFE_BROWSER_CAUSES
                     if marker in message),
                    "unclassified_browser_error",
                )
            else:
                report["post_checkpoint_read_status"] = "PASS"
            report["repeat_read_completed"] = 0
            for index in range(20):
                try:
                    read_value(full_plan[0])
                except Exception as exc:
                    message = str(exc).casefold()
                    report["repeat_read_status"] = "FAIL"
                    report["repeat_read_error_type"] = type(exc).__name__
                    report["repeat_read_error_category"] = next(
                        (category for marker, category in SAFE_BROWSER_CAUSES
                         if marker in message),
                        "unclassified_browser_error",
                    )
                    report["repeat_read_error_markers"] = [
                        marker for marker in (
                            "locator", "frame", "context", "closed", "destroyed",
                            "element", "detached", "timeout", "evaluate", "page",
                            "browser", "undefined", "null", "strict", "protocol",
                            "cannot",
                        ) if marker in message
                    ]
                    break
                report["repeat_read_completed"] = index + 1
            else:
                report["repeat_read_status"] = "PASS"
        report["status"] = "PASS"
        counts = report["counts"]
        report["outcome"] = (
            "all_approved_present" if counts["approved_matches"] ==
            len([field for field in full_plan if not field.omit]) and
            counts["omitted_populated"] == 0 else
            "all_empty" if counts["approved_matches"] == 0 and
            counts["conflicts"] == 0 and counts["omitted_populated"] == 0 else
            "partial_approved" if counts["conflicts"] == 0 and counts["omitted_populated"] == 0 else
            "partial_or_conflicting"
        )
        return report
    except Exception as exc:
        report["failure_category"] = (
            str(exc) if isinstance(exc, ControlledFillError) else type(exc).__name__
        )
        raise
    finally:
        if runtime is not None:
            try:
                runtime.close()
            except Exception:
                report["browser_close_failed"] = True
                report["status"] = "FAIL"
                if not report.get("failure_category"):
                    report["failure_category"] = "browser_close_failed"
                report["next_action"] = "manual_review"
        report["checked_at_utc"] = datetime.now(UTC).isoformat()
        _write_report(path, report)


def main() -> int:
    reviewed_source = None
    inspect_after_pass = len(sys.argv) == 6 and sys.argv[5] == "--after-pass"
    if len(sys.argv) in {5, 6} and sys.argv[1] == "--source-report" and sys.argv[3] == "--report" and (len(sys.argv) == 5 or inspect_after_pass):
        reviewed_source = (sys.argv[2], sys.argv[4])
    if reviewed_source is None and sys.argv[1:] not in (
        [], ["--reviewed-retry"], ["--second-reviewed-retry"],
        ["--keyboard-reviewed-retry"], ["--bound-reviewed-retry"],
        ["--origin-reviewed-retry"],
        ["--trace-reviewed-retry"],
    ):
        print("Mode non pris en charge.")
        return 2
    print("Rapprochement CDPQ en lecture seule : aucune saisie ni changement d'étape.")
    try:
        report = run_reconciliation(
            Path(__file__).resolve().parents[1],
            reviewed_retry=sys.argv[1:] == ["--reviewed-retry"],
            second_retry=sys.argv[1:] == ["--second-reviewed-retry"],
            keyboard_retry=sys.argv[1:] == ["--keyboard-reviewed-retry"],
            bound_retry=sys.argv[1:] == ["--bound-reviewed-retry"],
            origin_retry=sys.argv[1:] == ["--origin-reviewed-retry"],
            trace_retry=sys.argv[1:] == ["--trace-reviewed-retry"],
            reviewed_source=reviewed_source,
            inspect_after_pass=inspect_after_pass,
        )
    except Exception as exc:
        print(f"ÉCHEC : {type(exc).__name__}. Rapport sûr conservé si le navigateur a démarré.")
        return 1
    print(f"Résultat : {report['outcome']} ; contrôles observés : {report['field_count']}.")
    print("Nouvelle saisie et soumission toujours interdites.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
