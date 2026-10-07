"""Controlled, readback-verified CDPQ My Information pilot (no Continue)."""

from __future__ import annotations

import json
import re
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from ats_automation.auth import AuthPolicy, CredentialLookupStatus, OnePasswordCliInjector
from ats_automation.browser.playwright_runtime import PlaywrightRuntime
from ats_automation.database import WorkflowDatabase
from ats_automation.enums import AccountState

try:
    from .phase5_cdpq_controlled_fill_core import (
        ControlledFillError, apply_plan, build_plan, match_live_metadata, metadata_difference,
    )
    from .phase5_workday_cdpq_acceptance import assert_exact_origin, load_pilot
    from .phase5_workday_cdpq_account_resolution import _open_create_account_page
    from .phase5_workday_cdpq_authenticated_inventory import (
        CHALLENGE_WAIT_SECONDS, CONTINUE_LABELS, SIGN_IN_FAILURE_MARKERS,
        WAIT_SECONDS, _validate_authenticated_progress, _visible_count,
    )
    from .phase5_workday_cdpq_field_metadata_inventory import FIELD_SELECTOR, _safe_field_metadata
    from .phase5_workday_cdpq_verification_resend import WorkdaySignInSink, _challenge_present, _unique_interactive
except ImportError:
    from phase5_cdpq_controlled_fill_core import (
        ControlledFillError, apply_plan, build_plan, match_live_metadata, metadata_difference,
    )
    from phase5_workday_cdpq_acceptance import assert_exact_origin, load_pilot
    from phase5_workday_cdpq_account_resolution import _open_create_account_page
    from phase5_workday_cdpq_authenticated_inventory import (
        CHALLENGE_WAIT_SECONDS, CONTINUE_LABELS, SIGN_IN_FAILURE_MARKERS,
        WAIT_SECONDS, _validate_authenticated_progress, _visible_count,
    )
    from phase5_workday_cdpq_field_metadata_inventory import FIELD_SELECTOR, _safe_field_metadata
    from phase5_workday_cdpq_verification_resend import WorkdaySignInSink, _challenge_present, _unique_interactive


APPROVAL_PHRASE = "APPROVE CDPQ CONTROLLED FILL"
REPORT_NAME = "phase5_workday_cdpq_controlled_fill.json"
ORCHESTRATOR_NAME = "phase5_cdpq_pilot_status.json"
METADATA_NAME = "phase5_workday_cdpq_field_metadata_inventory.json"
DRIFT_REPORT_NAME = "phase5_workday_cdpq_field_drift_diagnostic.json"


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
    def __init__(self, handle, input_type: str):
        self.handle = handle
        self.input_type = input_type

    def read(self) -> str | bool:
        if self.input_type == "checkbox":
            return bool(self.handle.is_checked())
        return str(self.handle.input_value())

    def fill(self, value: str | bool) -> None:
        if self.input_type == "checkbox":
            if value is True:
                self.handle.check()
            elif value is False:
                self.handle.uncheck()
            else:
                raise ControlledFillError("profile_answer_type_invalid")
        else:
            if not isinstance(value, str):
                raise ControlledFillError("profile_answer_type_invalid")
            self.handle.fill(value)


def _visible_field_handles(main) -> list[object]:
    controls = main.locator(FIELD_SELECTOR)
    result = []
    for index in range(controls.count()):
        handle = controls.nth(index).element_handle()
        if handle is None:
            raise ControlledFillError("live_field_detached")
        visible = handle.evaluate(
            "el => { const s=window.getComputedStyle(el), r=el.getBoundingClientRect(); "
            "return s.visibility !== 'hidden' && s.display !== 'none' && r.width > 0 && r.height > 0; }"
        )
        if visible:
            result.append(handle)
    return result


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


def run_gate(repo_root: Path, *, inspect_only: bool = False) -> dict[str, object]:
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
        plan = build_plan(status, metadata, answers, exact_origin=pilot.exact_origin,
                          job_requisition_id=pilot.job_requisition_id)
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
        "workflow_stage": "not_observed", "field_count": len(metadata["field_metadata"]),
        "fields_changed": 0, "fields_verified": 0,
        "optional_fields_omitted": 0 if plan is None else sum(x.omit for x in plan),
        "personal_data_entered": False, "credential_secret_returned": False,
        "resume_uploaded": False, "continue_clicked": False, "application_submitted": False,
        "new_field_metadata": [], "field_drift": {},
        "next_action": "manual_review", "failure_category": "",
    }
    runtime = PlaywrightRuntime.launch(
        user_data_dir=repo_root / "runtime" / "workday-cdpq-account-discovery-profile",
        headless=False, timeout_ms=30000,
    )
    try:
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
        positions = match_live_metadata(expected, observed)
        handles = _visible_field_handles(main)
        observed_again = _safe_field_metadata(main, exact_origin=pilot.exact_origin)
        if [f["field_fingerprint"] for f in observed_again] != [f["field_fingerprint"] for f in observed]:
            raise ControlledFillError("live_field_metadata_changed_during_binding")
        if len(handles) != len(observed):
            raise ControlledFillError("live_field_count_changed")
        controls = [_LiveControl(handles[index], field.input_type)
                    for index, field in zip(positions, plan, strict=True)]
        # Set conservatively before mutation: if the browser fails midway, the
        # report cannot falsely claim that no personal information was entered.
        report["personal_data_entered"] = True
        changed, verified = apply_plan(plan, controls)
        report["fields_changed"] = changed
        report["fields_verified"] = verified
        _require_stage(page, main, pilot.exact_origin)
        if _challenge_present(page):
            print("HIGH PRIORITY: CAPTCHA detected after field entry. Manual review required.")
            raise ControlledFillError("manual_challenge_required")
        after = _safe_field_metadata(main, exact_origin=pilot.exact_origin)
        try:
            match_live_metadata(expected, after)
        except ControlledFillError:
            known = {field["field_fingerprint"] for field in expected}
            new_fields = [field for field in after if field["field_fingerprint"] not in known]
            report["new_field_metadata"] = new_fields
            report["field_drift"] = metadata_difference(expected, after)
            report["status"] = "NEEDS_RECLASSIFICATION"
            report["next_action"] = "classify_new_fields"
        else:
            report["status"] = "PASS"
            report["next_action"] = "prepare_my_experience_gate"
        return report
    except Exception as exc:
        if report["personal_data_entered"]:
            report["fields_changed"] = "unknown_after_failure"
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
        report["failure_category"] = str(exc) if isinstance(exc, ControlledFillError) else type(exc).__name__
        raise
    finally:
        runtime.close()
        report["checked_at_utc"] = datetime.now(UTC).isoformat()
        report_path = repo_root / "runtime" / (DRIFT_REPORT_NAME if inspect_only else REPORT_NAME)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    inspect_only = len(sys.argv) == 2 and sys.argv[1] == "--inspect-fields"
    if len(sys.argv) > 1 and not inspect_only:
        print("FAILED: unsupported mode")
        return 2
    print("=" * 60)
    print("Phase 5 Workday CDPQ field drift diagnostic" if inspect_only
          else "Phase 5 Workday CDPQ controlled My Information fill")
    print("=" * 60)
    if inspect_only:
        print("This diagnostic signs in and compares field definitions only.")
        print("It never reads form values or fills fields.")
    else:
        print("This Gate fills only verified profile fields and checks browser readback.")
        print("It does not click Continue, upload a CV, or submit an application.")
        if input(f"Type {APPROVAL_PHRASE} to continue: ").strip() != APPROVAL_PHRASE:
            print("CANCELLED: no Workday action occurred.")
            return 2
    try:
        report = run_gate(Path(__file__).resolve().parents[1], inspect_only=inspect_only)
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__}")
        if isinstance(exc, ControlledFillError):
            print(f"Failure category: {exc}")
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
    print(f"New fields requiring classification: {len(report['new_field_metadata'])}")
    print(f"Next action: {report['next_action']}")
    print("Continue clicked: no; CV uploaded: no; application submitted: no.")
    print("Field changes on this page may not survive closing this browser session.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
