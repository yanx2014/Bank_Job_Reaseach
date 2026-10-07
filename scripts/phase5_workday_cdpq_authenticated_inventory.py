from __future__ import annotations

import json
import re
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from ats_automation.auth import (
    AuthPolicy,
    CredentialLookupStatus,
    OnePasswordCliInjector,
)
from ats_automation.browser.playwright_runtime import PlaywrightRuntime
from ats_automation.database import WorkflowDatabase
from ats_automation.enums import AccountState

try:
    from .phase5_workday_cdpq_acceptance import assert_exact_origin, load_pilot
    from .phase5_workday_cdpq_account_resolution import _open_create_account_page
    from .phase5_workday_cdpq_verification_resend import (
        WorkdaySignInSink,
        _challenge_present,
        _unique_interactive,
    )
except ImportError:
    from phase5_workday_cdpq_acceptance import assert_exact_origin, load_pilot
    from phase5_workday_cdpq_account_resolution import _open_create_account_page
    from phase5_workday_cdpq_verification_resend import (
        WorkdaySignInSink,
        _challenge_present,
        _unique_interactive,
    )


APPROVAL_PHRASE = "APPROVE CDPQ AUTHENTICATED INVENTORY"
ACCOUNT_KEY = "workday:cdpq"
REPORT_NAME = "phase5_workday_cdpq_authenticated_inventory.json"
WAIT_SECONDS = 45
CHALLENGE_WAIT_SECONDS = 1800

ACCOUNT_PROGRESS_LABELS = (
    "Create Account/Sign In",
)
APPLICATION_PROGRESS_LABELS = (
    "My Information",
    "My Experience",
    "Application Questions",
    "Review",
)
CONTINUE_LABELS = (
    "Save and Continue",
    "Next",
    "Enregistrer et continuer",
    "Suivant",
)
SIGN_IN_FAILURE_MARKERS = (
    "invalid email address or password",
    "incorrect email address or password",
    "unable to sign in",
    "adresse e-mail ou mot de passe incorrect",
    "impossible de se connecter",
)


class AuthenticatedInventoryGateError(RuntimeError):
    pass


def _require(condition: bool, category: str, checks: dict[str, str]) -> None:
    checks[category] = "PASS" if condition else "FAIL"
    if not condition:
        raise AuthenticatedInventoryGateError(category)


def _load_verified_precondition(
    path: Path,
    *,
    exact_origin: str,
    job_requisition_id: str,
) -> dict[str, object]:
    if not path.is_file():
        raise AuthenticatedInventoryGateError("verified_reconciliation_report_missing")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise AuthenticatedInventoryGateError(
            "verified_reconciliation_report_unreadable"
        ) from exc
    if (
        payload.get("status") != "PASS"
        or payload.get("resolution") != "already_verified"
        or payload.get("exact_origin") != exact_origin
        or payload.get("job_requisition_id") != job_requisition_id
        or payload.get("account_state_reconciled") is not True
        or payload.get("account_state") != AccountState.AUTHENTICATED.value
        or payload.get("resend_attempted") is not False
        or payload.get("application_submitted") is not False
    ):
        raise AuthenticatedInventoryGateError(
            "verified_reconciliation_precondition_failed"
        )
    return payload


def _visible_count(locator) -> int:
    visible = 0
    try:
        for index in range(locator.count()):
            if locator.nth(index).is_visible():
                visible += 1
    except Exception:
        return 0
    return visible


def _safe_field_inventory(main) -> dict[str, int]:
    return {
        "text_inputs": _visible_count(
            main.locator(
                'input:not([type="hidden"]):not([type="file"]):not([type="checkbox"]):'
                'not([type="radio"]):not([type="submit"]):not([type="button"])'
            )
        ),
        "textareas": _visible_count(main.locator("textarea")),
        "native_selects": _visible_count(main.locator("select")),
        "comboboxes": _visible_count(main.get_by_role("combobox")),
        "checkboxes": _visible_count(main.get_by_role("checkbox")),
        "radio_buttons": _visible_count(main.get_by_role("radio")),
        "file_uploads": _visible_count(main.locator('input[type="file"]')),
    }


def _validate_authenticated_progress(
    body_text: str,
    checks: dict[str, str],
) -> str:
    """Validate the application stages shown after a successful sign-in.

    Workday may hide the completed account stage once the candidate reaches
    My Information. The four application stages remain mandatory.
    """
    normalized = body_text.casefold()
    for label in APPLICATION_PROGRESS_LABELS:
        _require(
            label.casefold() in normalized,
            f"progress_{label.casefold().replace(' ', '_').replace('/', '_')}",
            checks,
        )

    account_stage_visible = any(
        label.casefold() in normalized for label in ACCOUNT_PROGRESS_LABELS
    )
    checks["authenticated_progress_layout"] = "PASS"
    return "full_with_account" if account_stage_visible else "application_only"


def run_inventory(repo_root: Path) -> dict[str, object]:
    pilot = load_pilot(repo_root / "config" / "workday_pilots.json")
    policy = AuthPolicy.from_file(repo_root / "config" / "auth_policy.json")
    _load_verified_precondition(
        repo_root / "runtime" / "phase5_workday_cdpq_verification_resend.json",
        exact_origin=pilot.exact_origin,
        job_requisition_id=pilot.job_requisition_id,
    )

    database = WorkflowDatabase(repo_root / "runtime" / "ats_automation.db")
    database.initialize()
    account = database.get_account(ACCOUNT_KEY)
    if account is None:
        raise AuthenticatedInventoryGateError("account_metadata_missing")
    if account.exact_origin != pilot.exact_origin:
        raise AuthenticatedInventoryGateError("account_origin_changed")
    if account.state is not AccountState.AUTHENTICATED:
        raise AuthenticatedInventoryGateError("account_not_authenticated")

    injector = OnePasswordCliInjector(
        allowed_alias_prefix=policy.credential_alias_prefix,
        service_account_env=policy.service_account_env,
    )
    lookup = injector.find_login_for_origin(pilot.exact_origin)
    if lookup.status is not CredentialLookupStatus.FOUND:
        raise AuthenticatedInventoryGateError("exact_origin_credential_not_found")

    report_path = repo_root / "runtime" / REPORT_NAME
    checks: dict[str, str] = {
        "verified_reconciliation": "PASS",
        "database_account_authenticated": "PASS",
        "onepassword_exact_origin_found": "PASS",
    }
    report: dict[str, object] = {
        "schema_version": "1.0.0",
        "checked_at_utc": datetime.now(UTC).isoformat(),
        "status": "FAIL",
        "platform": "Workday",
        "exact_origin": pilot.exact_origin,
        "job_requisition_id": pilot.job_requisition_id,
        "workflow_stage": "not_observed",
        "progress_layout": "not_observed",
        "field_inventory": {},
        "checks": checks,
        "credential_secret_read_locally": False,
        "credential_secret_returned": False,
        "personal_data_entered": False,
        "resume_uploaded": False,
        "application_submitted": False,
        "failure_category": "",
    }

    profile = repo_root / "runtime" / "workday-cdpq-account-discovery-profile"
    runtime = PlaywrightRuntime.launch(
        user_data_dir=profile,
        headless=False,
        timeout_ms=30000,
    )
    try:
        page = runtime.active_native_page()
        opening_checks: dict[str, str] = {}
        _open_create_account_page(page, pilot, opening_checks)
        checks.update({f"entry_{key}": value for key, value in opening_checks.items()})

        application_main = page.get_by_role("main")
        _require(
            application_main.count() == 1 and application_main.is_visible(),
            "application_main_unique",
            checks,
        )
        sign_in = _unique_interactive(
            application_main,
            ("Sign In", "Se connecter"),
            missing_category="create_account_sign_in_control_missing",
            ambiguous_category="create_account_sign_in_control_ambiguous",
        )
        sign_in.click()
        application_main.get_by_role(
            "heading", name=re.compile(r"^(Sign In|Se connecter)$", re.IGNORECASE)
        ).wait_for(state="visible")
        assert_exact_origin(page.url, pilot.exact_origin)
        checks["sign_in_page_exact_origin"] = "PASS"

        report["credential_secret_read_locally"] = True
        injector.inject(
            lookup.credential_alias,
            WorkdaySignInSink(page, pilot.exact_origin),
        )
        submit = _unique_interactive(
            application_main,
            ("Sign In", "Se connecter"),
            missing_category="sign_in_submit_control_missing",
            ambiguous_category="sign_in_submit_control_ambiguous",
        )
        submit.click()

        deadline = time.monotonic() + WAIT_SECONDS
        challenge_deadline: float | None = None
        while True:
            assert_exact_origin(page.url, pilot.exact_origin)
            if _challenge_present(page):
                if challenge_deadline is None:
                    challenge_deadline = time.monotonic() + CHALLENGE_WAIT_SECONDS
                    print("HIGH PRIORITY: CAPTCHA detected. Solve it in the visible browser.")
                if time.monotonic() >= challenge_deadline:
                    raise AuthenticatedInventoryGateError("manual_captcha_timeout")
                time.sleep(1)
                continue
            if challenge_deadline is not None:
                challenge_deadline = None
                deadline = time.monotonic() + WAIT_SECONDS
                print("CAPTCHA cleared. Resuming authenticated inventory.")

            heading = application_main.get_by_role(
                "heading", name="My Information", exact=True
            )
            if heading.count() == 1 and heading.is_visible():
                break

            body = application_main.inner_text(timeout=5000).casefold()
            if any(marker in body for marker in SIGN_IN_FAILURE_MARKERS):
                raise AuthenticatedInventoryGateError("sign_in_rejected")
            if time.monotonic() >= deadline:
                raise AuthenticatedInventoryGateError(
                    "my_information_stage_not_observed"
                )
            time.sleep(1)

        checks["my_information_heading"] = "PASS"
        body_text = application_main.inner_text(timeout=5000)
        report["progress_layout"] = _validate_authenticated_progress(body_text, checks)

        continue_controls = []
        for label in CONTINUE_LABELS:
            locator = application_main.get_by_role("button", name=label, exact=True)
            for index in range(locator.count()):
                candidate = locator.nth(index)
                if candidate.is_visible():
                    continue_controls.append(candidate)
        _require(
            len(continue_controls) == 1,
            "single_intermediate_continue_control",
            checks,
        )

        final_submit = application_main.get_by_role(
            "button",
            name=re.compile(r"^(Submit|Soumettre)$", re.IGNORECASE),
        )
        _require(
            _visible_count(final_submit) == 0,
            "no_final_submit_on_my_information",
            checks,
        )

        report["workflow_stage"] = "my_information"
        report["field_inventory"] = _safe_field_inventory(application_main)
        report["status"] = "PASS"
        return report
    except Exception as exc:
        report["failure_category"] = (
            str(exc)
            if isinstance(exc, AuthenticatedInventoryGateError)
            else type(exc).__name__
        )
        raise
    finally:
        runtime.close()
        report["checked_at_utc"] = datetime.now(UTC).isoformat()
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    print("============================================================")
    print("Phase 5 Workday CDPQ authenticated field inventory")
    print("============================================================")
    print("This Gate signs in with the exact-origin 1Password Login.")
    print("It confirms the My Information stage and inventories controls only.")
    print("It enters no personal data, uploads no CV, and never submits.")
    print("")
    approval = input(f"Type {APPROVAL_PHRASE} to continue: ").strip()
    if approval != APPROVAL_PHRASE:
        print("CANCELLED: The exact authenticated-inventory approval was not provided.")
        print("No Workday sign-in or application action occurred.")
        return 2
    try:
        report = run_inventory(repo_root)
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__}")
        if isinstance(exc, AuthenticatedInventoryGateError):
            print(f"Failure category: {exc}")
        print("No personal data was entered and no application was submitted.")
        return 1

    print("")
    print("SUCCESS: CDPQ Workday authenticated inventory completed.")
    print(f"Workflow stage: {report['workflow_stage']}")
    print(f"Visible controls inventoried: {sum(report['field_inventory'].values())}")
    print("Credential secret returned: no")
    print("Personal data entered: no")
    print("Resume uploaded: no")
    print("Application submitted: no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
