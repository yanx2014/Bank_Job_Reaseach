"""CDPQ supervised iteration: new browser, Apply Manually, first page, no submit.

Prior runtime reports and browser profiles are never inputs to this runner.
Candidate facts come from reviewed sources; experience text comes from the
canonical CV under the user's title rule. A server-side draft is observed afresh
and navigated back, not deleted or cloned.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import time
from datetime import UTC, datetime
from urllib.parse import urlsplit
from pathlib import Path

from ats_automation.auth import AuthPolicy, CredentialLookupStatus, OnePasswordCliInjector
from scripts.phase5_cdpq_controlled_fill_core import (
    ControlledFillError, EXPECTED_BINDINGS, PlannedField,
    approved_conditional_preferred_names, approved_phone_layout,
    previous_employer_from_verified_history, wait_for_stable_metadata,
    record_failure, mark_step,
)
from scripts.phase5_workday_cdpq_acceptance import assert_exact_origin, load_pilot
from scripts.phase5_workday_cdpq_account_resolution import _open_create_account_page
from scripts.phase5_workday_cdpq_authenticated_inventory import (
    CHALLENGE_WAIT_SECONDS, CONTINUE_LABELS, SIGN_IN_FAILURE_MARKERS, WAIT_SECONDS,
    _validate_authenticated_progress,
)
from scripts.phase5_workday_cdpq_controlled_fill import (
    _LiveControl, _visible_fields, _write_safe_report, _safe_validation_state,
)
from scripts.phase5_workday_cdpq_field_metadata_inventory import _safe_field_metadata, _normalize_field_metadata
from scripts.phase5_workday_cdpq_verification_resend import (
    WorkdaySignInSink, _challenge_present, _unique_interactive,
)

STAGES = ("My Information", "My Experience", "Application Questions",
          "Voluntary Disclosures", "Review")
LOAD_ERROR_MARKERS = ("something went wrong", "unable to load", "system error",
                      "temporarily unavailable", "unexpected error")


def visible(locator):
    return [locator.nth(i) for i in range(locator.count()) if locator.nth(i).is_visible()]


def stage_on_page(main):
    # Responsive Workday can retain hidden copies of a heading.
    stages = [stage for stage in STAGES if visible(main.get_by_role("heading", name=stage, exact=True))]
    return stages[0] if len(stages) == 1 else None


def stage_control_metadata(main, origin):
    """Readiness includes Workday button-based dropdowns, not just HTML inputs."""
    fields = _safe_field_metadata(main, exact_origin=origin)
    choices = main.locator('[data-automation-id^="formField-"]').evaluate_all(r"""roots => roots
      .filter(root => Array.from(root.querySelectorAll('button')).some(el => {
        const r=el.getBoundingClientRect(); return r.width>0 && r.height>0 && getComputedStyle(el).visibility!=='hidden'; }))
      .map(root => {const label=root.querySelector('label,legend,[data-automation-id="formLabel"]');
        return {label:label ? label.textContent.trim() : '', input_type:'button_choice',
          field_context:root.getAttribute('data-automation-id'), required:!!label && label.textContent.includes('*')};})
      .filter(field => field.label)""")
    return fields + _normalize_field_metadata(choices, exact_origin=origin)


def safe_structure(page, main, origin):
    assert_exact_origin(page.url, origin)
    actions = []
    for label in ("Back", "Go Back", "Save and Continue", "Continue", "Add", "Add Another",
                  "Add Work Experience", "Add Education", "Upload", "Select files", "Submit"):
        count = len(visible(main.get_by_role("button", name=label, exact=True)))
        if count:
            actions.append({"label": label, "count": count})
    page_actions = []
    for label in ("Continue Application", "Start a New Application", "Start New Application",
                  "Start Over", "Use My Last Application", "Apply Manually", "OK", "Close",
                  "Cancel", "Continue", "My Information", "My Experience"):
        for role in ("button", "link"):
            count = len(visible(page.get_by_role(role, name=label, exact=True)))
            if count:
                page_actions.append({"label": label, "role": role, "count": count})
    body = page.locator("body").inner_text().casefold()
    return {
        "stage": stage_on_page(main),
        "fields": _safe_field_metadata(main, exact_origin=origin),
        "actions": actions,
        "structure": main.locator('[data-automation-id]').evaluate_all(r"""els => els
          .filter(el => el.getBoundingClientRect().width > 0 && el.getBoundingClientRect().height > 0)
          .map(el => ({tag: el.tagName.toLowerCase(), automation: el.getAttribute('data-automation-id'), role: el.getAttribute('role')}))
          .filter(el => /^[a-zA-Z0-9_-]{1,100}$/.test(el.automation || ''))"""),
        "file_inputs": main.locator('input[type="file"]').evaluate_all(
            "els => els.map(el => ({accept: el.accept, multiple: el.multiple}))"),
        "section_headers": [label for label in ("Work Experience", "Education", "Resume/CV", "Websites", "Languages", "Certifications", "Skills")
                            if visible(main.get_by_role("heading", name=label, exact=True))],
        "question_groups": main.locator('[data-automation-id^="formField-"]').evaluate_all(r"""els => els.map(root => {
          const label = root.querySelector('label, legend, [data-automation-id="formLabel"]');
          return {context: root.getAttribute('data-automation-id'), label: label ? label.textContent.trim().slice(0,1600) : '',
            required: !!label && label.textContent.includes('*'),
            control_types: Array.from(root.querySelectorAll('input, select, button, [role="combobox"]'))
              .map(el => el.getAttribute('type') || el.getAttribute('role') || el.tagName.toLowerCase())};
        })"""),
        "page_actions": page_actions,
        "page_markers": [marker for marker in (
            "something went wrong", "try again", "application already", "already applied",
            "last application", "continue application", "temporarily unavailable", "loading",
            "please wait", "access denied", "too many requests", "start over", "error",
        ) if marker in body],
        "page_structure": page.locator('[data-automation-id]').evaluate_all(r"""els => els
          .filter(el => el.getBoundingClientRect().width > 0 && el.getBoundingClientRect().height > 0)
          .map(el => ({tag: el.tagName.toLowerCase(), automation: el.getAttribute('data-automation-id'), role: el.getAttribute('role')}))
          .filter(el => /^[a-zA-Z0-9_-]{1,100}$/.test(el.automation || ''))"""),
        "progress_steps": main.locator('[data-automation-id^="progressBar"] li, li[data-automation-id^="progressBar"]').evaluate_all(r"""els => els.map(el => ({
          tag:el.tagName.toLowerCase(), automation:el.getAttribute('data-automation-id'), role:el.getAttribute('role'),
          tabindex:el.getAttribute('tabindex'), aria_disabled:el.getAttribute('aria-disabled'),
          stage:['My Information','My Experience','Application Questions','Voluntary Disclosures','Review']
            .find(stage => (el.innerText || '').trim().includes(stage)) || ''
        })).filter(item => item.stage)"""),
    }


def attach_safe_network_diagnostics(page, report, origin):
    """Record categories only: never request URLs, headers, bodies or console text."""
    report["network_failures"] = []
    report["page_error_categories"] = []
    def identity(request):
        parsed = urlsplit(request.url)
        host = parsed.hostname or ""
        domain = ".".join(host.split(".")[-2:])
        return {"same_origin": f"{parsed.scheme}://{parsed.netloc}" == origin,
                "resource_type": request.resource_type, "method": request.method,
                "workday_cxs": parsed.path.startswith("/wday/cxs/"),
                "service_domain": domain if re.fullmatch(r"[a-z-]{2,35}\.[a-z]{2,10}", domain) else "other"}
    def response_seen(response):
        if response.status >= 400:
            entry = identity(response.request)
            entry["status"] = response.status
            report["network_failures"].append(entry)
    def failed(request):
        entry = identity(request)
        match = re.fullmatch(r"net::ERR_[A-Z_]+", request.failure or "")
        entry["failure"] = match.group() if match else "request_failed"
        report["network_failures"].append(entry)
    def page_error(error):
        message = str(error).casefold()
        report["page_error_categories"].append([category for category in (
            "typeerror", "referenceerror", "syntaxerror", "undefined", "null", "network",
            "failed to fetch", "loading chunk", "dynamically imported", "script error",
        ) if category in message] or ["unclassified_page_error"])
    page.on("response", response_seen)
    page.on("requestfailed", failed)
    page.on("pageerror", page_error)


def guard(page, main, origin, stage):
    assert_exact_origin(page.url, origin)
    if _challenge_present(page):
        raise ControlledFillError("manual_challenge_required")
    if stage_on_page(main) != stage:
        raise ControlledFillError("live_stage_changed")


def wait_stage(page, main, origin):
    deadline = time.monotonic() + 90
    challenge_deadline = None
    while True:
        assert_exact_origin(page.url, origin)
        if _challenge_present(page):
            if challenge_deadline is None:
                challenge_deadline = time.monotonic() + CHALLENGE_WAIT_SECONDS
                print("CAPTCHA : résolution manuelle dans la fenêtre ouverte.", flush=True)
            if time.monotonic() >= challenge_deadline:
                raise ControlledFillError("manual_captcha_timeout")
            time.sleep(1)
            continue
        if challenge_deadline is not None:
            challenge_deadline = None
            deadline = time.monotonic() + WAIT_SECONDS
        stage = stage_on_page(main)
        if stage:
            return stage
        text = main.inner_text(timeout=5000).casefold()
        if any(marker in text for marker in SIGN_IN_FAILURE_MARKERS):
            raise ControlledFillError("sign_in_rejected")
        if any(marker in page.locator("body").inner_text().casefold() for marker in LOAD_ERROR_MARKERS):
            raise ControlledFillError("visible_page_load_error")
        if time.monotonic() >= deadline:
            raise ControlledFillError("application_stage_not_observed")
        time.sleep(0.4)


def return_to_first_page(page, main, origin, checkpoint):
    for _ in range(len(STAGES)):
        stage = wait_stage(page, main, origin)
        if stage == "My Information":
            _validate_authenticated_progress(main.inner_text(), {})
            return
        guard(page, main, origin, stage)
        buttons = [button for label in ("Back", "Go Back")
                   for button in visible(main.get_by_role("button", name=label, exact=True))]
        if len(buttons) != 1:
            raise ControlledFillError("back_to_start_control_ambiguous")
        checkpoint()
        buttons[0].click()
        deadline = time.monotonic() + WAIT_SECONDS
        while stage_on_page(main) in {None, stage}:
            assert_exact_origin(page.url, origin)
            if time.monotonic() >= deadline:
                raise ControlledFillError("back_to_start_not_confirmed")
            time.sleep(0.3)
    raise ControlledFillError("first_page_not_reached")


def load_error_instruction(text):
    """Interpret only known load-recovery instructions, never arbitrary page commands."""
    text = " ".join(text.casefold().split())
    if any(marker in text for marker in ("contact support", "contact your administrator", "access denied",
                                         "too many requests", "try again later", "réessayez plus tard")):
        return "wait_or_support"
    if any(marker in text for marker in ("sign in again", "log in again", "session has expired")):
        return "reauthentication_required"
    if any(marker in text for marker in ("reload", "refresh", "rechargez", "actualisez")):
        return "reload_instructed"
    if any(marker in text for marker in ("try again", "réessayer", "réessayez")):
        return "retry_instructed"
    return "no_specific_instruction"


def recover_initial_loading(page, main, origin, report, checkpoint):
    """One user-authorized recovery, only before application writes or Continue."""
    assert_exact_origin(page.url, origin)
    if (report["personal_data_entered"] or report["continue_clicked"]
            or report.get("page_reloads", 0) or _challenge_present(page)):
        raise ControlledFillError("load_recovery_not_safe")
    text = page.locator("body").inner_text()
    instruction = load_error_instruction(text)
    report["page_recovery_instruction"] = instruction
    checkpoint()
    if instruction in {"wait_or_support", "reauthentication_required"}:
        raise ControlledFillError(instruction)
    # An inspected Retry button can retry an unknown action. A page reload is
    # the user's fallback, but never silently replaces an explicit button instruction.
    if instruction == "retry_instructed" and any(
        visible(page.get_by_role("button", name=label, exact=True))
        for label in ("Try Again", "Retry", "Réessayer")
    ):
        raise ControlledFillError("specific_retry_control_requires_classification")
    report["page_reloads"] = 1
    checkpoint()
    print("Erreur de chargement : rechargement unique, puis contrôle depuis la première page.", flush=True)
    page.reload(wait_until="domcontentloaded")
    assert_exact_origin(page.url, origin)


def verified_answer(answers, key):
    answer = answers.get(key, {})
    scope = "street_field_only" if key == "contact.address_line_1" else "application_form"
    value = answer.get("value")
    if (answer.get("status") != "verified" or answer.get("scope") != scope
            or not isinstance(value, (str, bool)) or (isinstance(value, str) and not value.strip())):
        raise ControlledFillError("profile_answer_unverified")
    return value


def apply_reusable_identity_answers(repo_root, answers):
    """Make the reviewed CSV authoritative for reusable identity preferences."""
    with (repo_root / "profile/job_application/reusable_form_answers.csv").open(
        encoding="utf-8", newline=""
    ) as stream:
        matches = [row for row in csv.DictReader(stream)
                   if row.get("normalized_question_key") == "identity.preferred_name"]
    if (len(matches) != 1 or matches[0].get("user_validated", "").casefold() != "true"
            or matches[0].get("scope") != "all_application_forms"
            or not matches[0].get("answer", "").strip()):
        raise ControlledFillError("preferred_name_csv_unverified")
    profile_entry = answers.get("identity.preferred_name")
    if not isinstance(profile_entry, dict):
        raise ControlledFillError("preferred_name_profile_missing")
    profile_entry["value"] = matches[0]["answer"].strip()


def information_plan(observed, answers, origin):
    """Classify this session's complete layout, never a saved checkpoint."""
    base = [field for field in observed if field["normalized_label"] in EXPECTED_BINDINGS]
    if len(base) != len(EXPECTED_BINDINGS) or len({f["normalized_label"] for f in base}) != len(base):
        raise ControlledFillError("fresh_base_layout_changed")
    plan = []
    for field in base:
        key = EXPECTED_BINDINGS[field["normalized_label"]]
        kind = "checkbox" if key == "identity.has_preferred_name" else "text"
        if field["input_type"] != kind:
            raise ControlledFillError("fresh_base_control_changed")
        omit = key == "contact.address_line_1" and answers.get(key, {}).get("status") == "missing"
        if omit and field["required"]:
            raise ControlledFillError("required_street_answer_missing")
        value = None if omit else verified_answer(answers, key)
        if not omit and ((kind == "checkbox") != (type(value) is bool)):
            raise ControlledFillError("profile_answer_type_invalid")
        plan.append(PlannedField(field["field_fingerprint"], key, kind, value, omit))
    nonpreferred = [field for field in observed if field.get("semantic_scope") != "preferred_name"]
    approved, additions = approved_phone_layout(base, nonpreferred, answers, exact_origin=origin)
    preferred = approved_conditional_preferred_names(approved, observed, answers)
    return plan + additions + preferred


def bind_controls(page, main, origin, observed, plan):
    live = _visible_fields(main)
    if live.count() != len(observed):
        raise ControlledFillError("binding_count_changed")
    positions = {field["field_fingerprint"]: i for i, field in enumerate(observed)}
    if len(positions) != len(observed):
        raise ControlledFillError("binding_identity_ambiguous")
    controls = []
    for field in plan:
        index = positions[field.fingerprint]
        element_id = live.nth(index).get_attribute("id")
        if not element_id:
            raise ControlledFillError("stable_control_id_missing")
        controls.append(_LiveControl(page, main, field.fingerprint, field.input_type, origin,
                                     element_id=element_id,
                                     field_context=observed[index].get("field_context", "")))
    return controls


def refill(plan, controls, before_write, progress):
    """Replay verified facts; restored draft values are not candidate evidence."""
    for field, control in zip(plan, controls, strict=True):
        current = control.read()
        if field.omit and field.input_type != "radio" and current not in ("", False):
            raise ControlledFillError("unverified_optional_draft_value")
    for i in sorted(range(len(plan)), key=lambda i: plan[i].input_type == "checkbox"):
        field, control = plan[i], controls[i]
        if field.omit:
            continue
        before_write(field)
        # Assignment, not append; check/uncheck is idempotent for current state.
        if not (getattr(control, "field_context", "") == "formField-countryPhoneCode"
                and control.read() == field.value):
            control.fill(field.value)
        if control.read() != field.value:
            raise ControlledFillError("fresh_fill_readback_mismatch")
        progress(field)
    for field, control in zip(plan, controls, strict=True):
        if field.omit and field.input_type == "radio" and control.read() is not False:
            raise ControlledFillError("opposite_radio_still_selected")


def choose_verified(page, main, origin, context, desired, checkpoint):
    guard(page, main, origin, "My Information")
    group = main.locator(f'[data-automation-id={json.dumps(context)}]')
    buttons = visible(group.get_by_role("button"))
    if group.count() != 1 or len(buttons) != 1:
        raise ControlledFillError("choice_control_ambiguous")
    if " ".join(buttons[0].inner_text().split()) != desired:
        buttons[0].click()
        option = page.get_by_role("option", name=desired, exact=True)
        option.wait_for(state="visible", timeout=5000)
        assert_exact_origin(page.url, origin)
        if len(visible(option)) != 1:
            raise ControlledFillError("choice_option_ambiguous")
        checkpoint()
        visible(option)[0].click()
    if " ".join(buttons[0].inner_text().split()) != desired:
        raise ControlledFillError("choice_readback_mismatch")


def fill_information(page, main, origin, answers, report, checkpoint):
    def metadata():
        assert_exact_origin(page.url, origin)
        if _challenge_present(page):
            raise ControlledFillError("manual_challenge_required")
        if any(marker in page.locator("body").inner_text().casefold() for marker in LOAD_ERROR_MARKERS):
            raise ControlledFillError("visible_page_load_error")
        stage = stage_on_page(main)
        if stage is None:
            return []
        if stage != "My Information":
            raise ControlledFillError("live_stage_changed")
        return _safe_field_metadata(main, exact_origin=origin)
    def compatible(fields):
        try:
            information_plan(fields, answers, origin)
            return True
        except ControlledFillError:
            return False
    observed = wait_for_stable_metadata(metadata, accept=compatible, timeout_seconds=45)
    plan = information_plan(observed, answers, origin)
    controls = bind_controls(page, main, origin, observed, plan)
    report["field_count"] = len(observed)
    def before_write(field):
        guard(page, main, origin, "My Information")
        report["active_answer_key"] = field.answer_key
        report["personal_data_entered"] = True
        checkpoint()
    def progress(field):
        report["fields_verified"] += 1
        checkpoint()
    # Preflight before any choice or field mutation.
    for field, control in zip(plan, controls, strict=True):
        current = control.read()
        if field.omit and field.input_type != "radio" and current not in ("", False):
            raise ControlledFillError("unverified_optional_draft_value")
    for context, key in (("formField-country", "contact.country"), ("formField-phoneType", "contact.phone_type")):
        def before_choice():
            report["personal_data_entered"] = True
            report["active_answer_key"] = key
            checkpoint()
        choose_verified(page, main, origin, context, verified_answer(answers, key), before_choice)
    refill(plan, controls, before_write, progress)
    after = wait_for_stable_metadata(metadata, accept=compatible)
    expanded_plan = information_plan(after, answers, origin)
    known = {field.fingerprint for field in plan}
    extras = [field for field in expanded_plan if field.fingerprint not in known]
    if extras:
        refill(extras, bind_controls(page, main, origin, after, extras), before_write, progress)
    # Verify all sources again after dynamic fields mount.
    for field, control in zip(expanded_plan, bind_controls(page, main, origin, after, expanded_plan), strict=True):
        if not field.omit and control.read() != field.value:
            raise ControlledFillError("final_information_readback_mismatch")
    report["field_count"] = len(after)


def continue_once(page, main, origin, stage, expected, report, checkpoint):
    guard(page, main, origin, stage)
    if stage == "Review" or visible(main.get_by_role("button", name=re.compile(r"^(Submit|Soumettre)$", re.I))):
        raise ControlledFillError("final_submission_forbidden")
    buttons = [button for label in CONTINUE_LABELS
               for button in visible(main.get_by_role("button", name=label, exact=True))]
    if len(buttons) != 1:
        raise ControlledFillError("intermediate_continue_ambiguous")
    report["continue_clicked"] = True
    report["continue_attempts"].append(stage)
    checkpoint()
    buttons[0].click()
    deadline = time.monotonic() + WAIT_SECONDS
    while True:
        assert_exact_origin(page.url, origin)
        if _challenge_present(page):
            raise ControlledFillError("manual_challenge_required")
        current = stage_on_page(main)
        if current == expected:
            report["workflow_stage"] = expected.casefold().replace(" ", "_")
            checkpoint()
            if expected == "Review":
                final = main.get_by_role("button", name=re.compile(r"^(Submit|Soumettre)$", re.I))
                final.wait_for(state="visible", timeout=15000)
                if len(visible(final)) != 1:
                    raise ControlledFillError("review_final_control_ambiguous")
                report["final_submit_observed_not_clicked"] = True
            else:
                wait_for_stable_metadata(lambda: stage_control_metadata(main, origin),
                                         accept=lambda fields: bool(fields), timeout_seconds=30)
            return
        invalid = _safe_validation_state(main)
        if invalid:
            report["invalid_field_contexts"] = invalid
            raise ControlledFillError("intermediate_validation_failed")
        if time.monotonic() >= deadline:
            raise ControlledFillError("intermediate_result_not_confirmed")
        time.sleep(0.3)


def language_validation_retry_allowed(report):
    """Retry only a rejected My Experience transition with both verified languages invalid."""
    invalid = report.get("invalid_field_contexts")
    return (
        report.get("workflow_stage") == "my_experience"
        and report.get("language_entries_verified") == 2
        and isinstance(invalid, list)
        and len(invalid) == 2
        and set(invalid) == {"formField-language"}
    )


def wait_for_user_close(page):
    """Leave Review open; a normal user close must not turn PASS into FAIL."""
    while not page.is_closed():
        try:
            page.wait_for_timeout(1000)
        except Exception:
            if not page.is_closed():
                raise


def submit_final_once(page, main, origin, report, checkpoint):
    """Submit exactly once from verified Review and require a visible success state."""
    deadline = time.monotonic() + 30
    stable = 0
    chosen = None
    while time.monotonic() < deadline:
        assert_exact_origin(page.url, origin)
        if _challenge_present(page):
            raise ControlledFillError("manual_challenge_required_before_submit")
        finals = visible(main.get_by_role("button", name=re.compile(r"^(Submit|Soumettre)$", re.I)))
        active = visible(main.locator('[data-automation-id="progressBarActiveStep"]'))
        active_review = len(active) == 1 and "review" in active[0].inner_text().casefold()
        ready = len(finals) == 1 and (stage_on_page(main) == "Review" or active_review)
        stable = stable + 1 if ready else 0
        if stable >= 2:
            chosen = finals[0]
            break
        time.sleep(0.2)
    if chosen is None:
        raise ControlledFillError("review_final_control_ambiguous")
    report["application_submit_attempted"] = True
    report["failure_category"] = "final_submission_result_unknown"
    checkpoint()
    chosen.click()
    deadline = time.monotonic() + 45
    markers = (
        "application submitted", "application received", "your application has been submitted",
        "thank you for applying", "candidature envoyée", "candidature reçue",
    )
    while time.monotonic() < deadline:
        assert_exact_origin(page.url, origin)
        if _challenge_present(page):
            raise ControlledFillError("manual_challenge_required_after_submit")
        body = " ".join(page.locator("body").inner_text().casefold().split())
        if any(marker in body for marker in markers):
            report["application_submitted"] = True
            report["final_submit_observed_not_clicked"] = False
            report["submission_confirmation_observed"] = True
            report["submitted_at_utc"] = (
                datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
            )
            report["workflow_stage"] = "submitted"
            report["failure_category"] = ""
            checkpoint()
            return
        invalid = _safe_validation_state(main)
        if invalid:
            report["invalid_field_contexts"] = invalid
            raise ControlledFillError("final_submission_validation_failed")
        time.sleep(0.3)
    raise ControlledFillError("final_submission_result_unknown")


def navigate_to_questions_readonly(page, main, origin, checkpoint):
    """Navigate with the progress bar only; never fill or click Continue."""
    stage = wait_stage(page, main, origin)
    if stage == "Application Questions":
        return stage
    if stage != "My Information":
        raise ControlledFillError("questions_not_available_readonly")
    progress = main.locator('[data-automation-id="progressBar"]')
    candidates = []
    for role in ("button", "link"):
        candidates.extend(visible(progress.get_by_role(role, name="Application Questions", exact=True)))
    if len(candidates) != 1:
        raise ControlledFillError("questions_progress_control_ambiguous")
    checkpoint()
    candidates[0].click()
    deadline = time.monotonic() + WAIT_SECONDS
    while True:
        assert_exact_origin(page.url, origin)
        current = stage_on_page(main)
        if current == "Application Questions":
            return current
        if time.monotonic() >= deadline:
            raise ControlledFillError("questions_progress_navigation_unconfirmed")
        time.sleep(0.25)


def run(repo_root, report_name, *, authorized_fill, through_experience=False, to_review=False,
        questions_readonly=False, inspect_languages=False, submit_final=False):
    if questions_readonly and (authorized_fill or through_experience or to_review):
        raise ControlledFillError("readonly_mode_disallows_fill")
    if inspect_languages and (not authorized_fill or through_experience or to_review or questions_readonly):
        raise ControlledFillError("language_inventory_mode_invalid")
    if to_review:
        through_experience = True
    if submit_final and not to_review:
        raise ControlledFillError("final_submission_requires_review_mode")
    if through_experience and not authorized_fill:
        raise ControlledFillError("experience_fill_requires_authorized_mode")
    if not re.fullmatch(r"phase5_workday_cdpq_fresh_[a-z0-9_]+\.json", report_name):
        raise ControlledFillError("invalid_fresh_report_name")
    path = repo_root / "runtime" / report_name
    if path.exists():
        raise ControlledFillError("fresh_report_already_exists")
    pilot = load_pilot(repo_root / "config/workday_pilots.json")
    answers = json.loads((repo_root / "profile/job_application/candidate_profile.json").read_text(encoding="utf-8"))["answers"]
    apply_reusable_identity_answers(repo_root, answers)
    answers["employment.cdpq_previous_worker"] = {
        "value": previous_employer_from_verified_history(answers, ("CDPQ", "La Caisse", "Caisse de dépôt et placement du Québec")),
        "status": "verified", "scope": "application_form",
    }
    if through_experience:
        from scripts.phase5_cdpq_experience import load_experience, fill_experience, upload_resume
        from scripts.phase5_cdpq_languages import load_language_records, fill_languages
        records = load_experience(repo_root)
        language_records = load_language_records(repo_root, answers)
    if to_review or questions_readonly:
        from scripts.phase5_cdpq_questions import (
            load_question_answers, fill_questions, inspect_questions, inspect_question_option_shapes,
        )
        question_answers = load_question_answers(repo_root, pilot.exact_origin, pilot.job_requisition_id,
                                                require_consent_scope=not questions_readonly)
    policy = AuthPolicy.from_file(repo_root / "config/auth_policy.json")
    injector = OnePasswordCliInjector(allowed_alias_prefix=policy.credential_alias_prefix,
                                     service_account_env=policy.service_account_env)
    lookup = injector.find_login_for_origin(pilot.exact_origin)
    if lookup.status is not CredentialLookupStatus.FOUND:
        raise ControlledFillError("exact_origin_credential_not_found")
    report = {"status": "FAIL", "exact_origin": pilot.exact_origin,
              "job_requisition_id": pilot.job_requisition_id, "entry_mode": "Apply Manually",
              "fresh_browser_context": True, "prior_reports_used": False,
              "start_page_verified": False, "workflow_stage": "not_observed", "fields_verified": 0,
              "personal_data_entered": False, "continue_clicked": False, "continue_attempts": [],
              "resume_uploaded": False, "application_submitted": False,
              "failure_category": "", "browser_close_failed": False,
              "post_application_capture_status": "not_required"}
    def checkpoint():
        _write_safe_report(path, report)
    from playwright.sync_api import sync_playwright
    page = main = browser = None
    with sync_playwright() as manager:
        try:
            mark_step(report, "browser_launch")
            browser = manager.chromium.launch(headless=False)
            context = browser.new_context(accept_downloads=False)
            context.set_default_timeout(30000)
            page = context.new_page()
            attach_safe_network_diagnostics(page, report, pilot.exact_origin)
            mark_step(report, "job_entry")
            checkpoint()
            _open_create_account_page(page, pilot, {})
            main = page.get_by_role("main")
            mark_step(report, "sign_in_navigation")
            checkpoint()
            _unique_interactive(main, ("Sign In", "Se connecter"), missing_category="sign_in_missing",
                                ambiguous_category="sign_in_ambiguous").click()
            main.get_by_role("heading", name=re.compile(r"^(Sign In|Se connecter)$", re.I)).wait_for(state="visible")
            assert_exact_origin(page.url, pilot.exact_origin)
            mark_step(report, "credential_handoff")
            checkpoint()
            injector.inject(lookup.credential_alias, WorkdaySignInSink(page, pilot.exact_origin))
            mark_step(report, "sign_in_submit")
            checkpoint()
            _unique_interactive(main, ("Sign In", "Se connecter"), missing_category="sign_in_submit_missing",
                                ambiguous_category="sign_in_submit_ambiguous").click()
            mark_step(report, "my_information_wait")
            checkpoint()
            if questions_readonly:
                for attempt in range(2):
                    try:
                        stage = navigate_to_questions_readonly(page, main, pilot.exact_origin, checkpoint)
                        break
                    except ControlledFillError as exc:
                        if attempt or str(exc) not in {"application_stage_not_observed", "visible_page_load_error"}:
                            raise
                        recover_initial_loading(page, main, pilot.exact_origin, report, checkpoint)
                report["workflow_stage"] = stage.casefold().replace(" ", "_")
                if stage != "Application Questions":
                    raise ControlledFillError("questions_not_available_readonly")
                wait_for_stable_metadata(lambda: stage_control_metadata(main, pilot.exact_origin),
                                         accept=lambda fields: len(fields) == 4, timeout_seconds=30)
                report["question_readback"] = inspect_questions(page, main, pilot.exact_origin, question_answers)
                report["question_option_shapes"] = inspect_question_option_shapes(
                    page, main, pilot.exact_origin, question_answers)
                report["status"] = "PASS"
                report["readonly_reconciliation"] = True
                return report
            for attempt in range(2):
                try:
                    return_to_first_page(page, main, pilot.exact_origin, checkpoint)
                    report["start_page_verified"] = True
                    report["workflow_stage"] = "my_information"
                    print("Début vérifié : My Information, nouvelle session Apply Manually.", flush=True)
                    if authorized_fill:
                        mark_step(report, "field_readback_and_fill")
                        fill_information(page, main, pilot.exact_origin, answers, report, checkpoint)
                    else:
                        # A heading or empty skeleton is not a successful inventory.
                        wait_for_stable_metadata(lambda: _safe_field_metadata(main, exact_origin=pilot.exact_origin),
                                                 accept=lambda fields: len(fields) >= 11, timeout_seconds=45)
                    break
                except ControlledFillError as exc:
                    if (attempt or report["personal_data_entered"] or report["continue_clicked"]
                            or str(exc) not in {"application_stage_not_observed", "visible_page_load_error"}):
                        raise
                    report["before_reload_inventory"] = safe_structure(page, main, pilot.exact_origin)
                    recover_initial_loading(page, main, pilot.exact_origin, report, checkpoint)
            if authorized_fill:
                print("Première page saisie et relue ; Continue intermédiaire unique.", flush=True)
                mark_step(report, "continue_click")
                continue_once(page, main, pilot.exact_origin, "My Information", "My Experience", report, checkpoint)
                report["workflow_stage"] = "my_experience"
            if inspect_languages:
                from scripts.phase5_cdpq_languages import safe_language_inventory
                safe_language_inventory(page, main, pilot.exact_origin, report, checkpoint)
                report["live_inventory"] = safe_structure(page, main, pilot.exact_origin)
                report["status"] = "PASS"
                report["next_action"] = "implement_verified_language_controls"
                return report
            if through_experience:
                print("My Experience : saisie depuis les sources vérifiées et chargement du Resume canonique.", flush=True)
                mark_step(report, "field_readback_and_fill")
                fill_experience(page, main, pilot.exact_origin, records, answers, report, checkpoint)
                fill_languages(
                    page, main, pilot.exact_origin, language_records, report, checkpoint,
                    replace_existing=True,
                )
                upload_resume(page, main, pilot.exact_origin, repo_root, report, checkpoint)
                try:
                    continue_once(page, main, pilot.exact_origin, "My Experience", "Application Questions", report, checkpoint)
                except ControlledFillError as exc:
                    if str(exc) != "intermediate_validation_failed" or not language_validation_retry_allowed(report):
                        raise
                    # The first transition was conclusively rejected by two visible Language
                    # validation errors. Re-select only those verified values to dispatch the
                    # Workday widget change event, then make one bounded transition retry.
                    report["language_validation_reconciliation_attempted"] = True
                    checkpoint()
                    fill_languages(
                        page, main, pilot.exact_origin, language_records, report, checkpoint,
                        force_language_choice=True,
                    )
                    report["invalid_field_contexts"] = []
                    checkpoint()
                    continue_once(
                        page, main, pilot.exact_origin, "My Experience", "Application Questions",
                        report, checkpoint,
                    )
                report["workflow_stage"] = "application_questions"
            if to_review:
                fill_questions(page, main, pilot.exact_origin, question_answers, report, checkpoint)
                continue_once(page, main, pilot.exact_origin, "Application Questions", "Review", report, checkpoint)
            report["live_inventory"] = safe_structure(page, main, pilot.exact_origin)
            if to_review:
                if submit_final:
                    submit_final_once(page, main, pilot.exact_origin, report, checkpoint)
                    report["post_application_capture_status"] = "pending"
                    checkpoint()
                    try:
                        from scripts.post_application_capture import capture_cdpq_submission
                        capture = capture_cdpq_submission(repo_root, report)
                    except Exception as exc:
                        report["failure_category"] = "post_application_capture_failed"
                        checkpoint()
                        raise ControlledFillError("post_application_capture_failed") from exc
                    report["post_application_capture_status"] = "complete"
                    report["post_application_capture_ids"] = capture
                    report["status"] = "PASS"
                    report["next_action"] = "application_submitted_confirmation_visible"
                    checkpoint()
                    print("Candidature envoyée ; confirmation Workday observée. La fenêtre reste ouverte.", flush=True)
                else:
                    report["status"] = "PASS"
                    report["next_action"] = "user_final_review_no_automated_submission"
                    checkpoint()
                    print("Page finale Review atteinte. Aucun Submit cliqué. La fenêtre reste ouverte pour ta vérification.", flush=True)
                wait_for_user_close(page)
            else:
                report["status"] = "PASS"
        except Exception as exc:
            record_failure(report, exc, page)
            if page is not None and not page.is_closed() and main is not None:
                try:
                    report["live_inventory"] = safe_structure(page, main, pilot.exact_origin)
                except Exception:
                    pass
            raise
        finally:
            checkpoint()
            if browser is not None:
                print("Pause de 5 secondes avant fermeture de cette fenêtre.", flush=True)
                time.sleep(5)
                try:
                    browser.close()
                except Exception:
                    report["browser_close_failed"] = True
                checkpoint()
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True)
    parser.add_argument("--authorized-fill", action="store_true")
    parser.add_argument("--through-experience", action="store_true")
    parser.add_argument("--to-review", action="store_true")
    parser.add_argument("--questions-readonly", action="store_true")
    parser.add_argument("--inspect-languages", action="store_true")
    parser.add_argument("--submit-final", action="store_true")
    args = parser.parse_args()
    print(
        "CDPQ : réconciliation en lecture seule, aucune saisie ni Continue."
        if args.questions_readonly else
        "Nouvelle itération CDPQ : Apply Manually, soumission finale autorisée après Review."
        if args.submit_final else
        "Nouvelle itération CDPQ : Apply Manually, retour au début, aucune soumission finale.",
        flush=True,
    )
    try:
        report = run(Path(__file__).resolve().parents[1], args.report, authorized_fill=args.authorized_fill,
                     through_experience=args.through_experience, to_review=args.to_review,
                      questions_readonly=args.questions_readonly, inspect_languages=args.inspect_languages,
                      submit_final=args.submit_final)
    except Exception as exc:
        print(f"Arrêt contrôlé : {type(exc).__name__}. Diagnostic sans valeurs dans le rapport.", flush=True)
        return 1
    print(f"Résultat : {report['status']} ; étape : {report['workflow_stage']} ; contrôles vérifiés : {report['fields_verified']}.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
