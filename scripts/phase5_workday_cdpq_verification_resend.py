from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlparse

from ats_automation.auth import (
    AuthPolicy,
    CredentialLookupStatus,
    OnePasswordCliInjector,
)
from ats_automation.browser.playwright_runtime import PlaywrightRuntime
from ats_automation.database import WorkflowDatabase
from ats_automation.enums import AccountState, EventType

try:
    from .phase5_workday_cdpq_acceptance import assert_exact_origin, load_pilot
    from .phase5_workday_cdpq_account_resolution import _open_create_account_page
except ImportError:
    from phase5_workday_cdpq_acceptance import assert_exact_origin, load_pilot
    from phase5_workday_cdpq_account_resolution import _open_create_account_page


APPROVAL_PHRASE = "APPROVE CDPQ VERIFICATION EMAIL RESEND"
JOB_KEY = "workday:cdpq:R04871"
ACCOUNT_KEY = "workday:cdpq"
REPORT_NAME = "phase5_workday_cdpq_verification_resend.json"
WAIT_SECONDS = 45
CHALLENGE_WAIT_SECONDS = 1800

RESEND_LABELS = (
    "Resend Verification Email",
    "Resend Verification",
    "Resend Email",
    "Send Verification Email",
    "Renvoyer l’e-mail de vérification",
    "Renvoyer l'email de vérification",
    "Renvoyer l’e-mail",
    "Renvoyer l'email",
)
EMAIL_SENT_MARKERS = (
    "verification email has been sent",
    "verification email was sent",
    "we sent you a verification email",
    "check your email",
    "e-mail de vérification a été envoyé",
    "email de vérification a été envoyé",
)
VERIFICATION_REQUIRED_MARKERS = (
    "verify your email",
    "verify your email address",
    "email verification",
    "vérifier votre adresse",
    "vérification de l’adresse",
)


class ResendGateError(RuntimeError):
    pass


def classify_sign_in_text(text: str) -> str:
    normalized = " ".join(text.casefold().split())
    if any(marker in normalized for marker in EMAIL_SENT_MARKERS):
        return "verification_email_sent"
    if any(marker in normalized for marker in VERIFICATION_REQUIRED_MARKERS):
        return "verification_required"
    return ""


def _visible(locator) -> bool:
    try:
        return locator.count() > 0 and locator.first.is_visible()
    except Exception:
        return False


def _body_text(page) -> str:
    try:
        return page.locator("body").inner_text(timeout=5000)[:100000]
    except Exception:
        return ""


def _challenge_present(page) -> bool:
    frames = page.locator(
        'iframe[src*="captcha" i], iframe[src*="recaptcha" i], '
        'iframe[src*="hcaptcha" i], iframe[src*="turnstile" i]'
    )
    if frames.count() > 0:
        return True
    normalized = _body_text(page).casefold()
    return any(
        marker in normalized
        for marker in (
            "verify you are human",
            "i am not a robot",
            "je ne suis pas un robot",
            "security challenge",
        )
    )


def _unique_interactive(
    scope,
    labels: tuple[str, ...],
    *,
    missing_category: str = "interactive_control_missing",
    ambiguous_category: str = "interactive_control_ambiguous",
):
    """Return the only visible matching control inside an explicit page region."""
    matches = []
    for role in ("button", "link"):
        for label in labels:
            locator = scope.get_by_role(role, name=label, exact=True)
            try:
                for index in range(locator.count()):
                    candidate = locator.nth(index)
                    if candidate.is_visible():
                        matches.append(candidate)
            except Exception:
                continue
    if len(matches) != 1:
        category = missing_category if not matches else ambiguous_category
        raise ResendGateError(category)
    return matches[0]


class WorkdaySignInSink:
    def __init__(self, page, exact_origin: str) -> None:
        self._page = page
        self._exact_origin = exact_origin

    def enter_credentials(self, username: str, password: str) -> None:
        assert_exact_origin(self._page.url, self._exact_origin)
        email = self._page.get_by_role("textbox", name="Email Address", exact=True)
        password_field = self._page.locator('input[type="password"]:visible')
        if email.count() != 1 or password_field.count() != 1:
            raise ResendGateError("sign_in_form_changed")
        email.fill(username)
        password_field.fill(password)


def _load_resolution(path: Path, exact_origin: str) -> None:
    if not path.is_file():
        raise ResendGateError("account_resolution_report_missing")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if (
        payload.get("status") != "PASS"
        or payload.get("resolution") != "verification_required"
        or payload.get("exact_origin") != exact_origin
        or payload.get("account_created") is not True
        or payload.get("verification_required") is not True
        or payload.get("application_submitted") is not False
    ):
        raise ResendGateError("account_resolution_precondition_failed")


def _assert_no_previous_attempt(path: Path) -> None:
    if not path.is_file():
        return
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise ResendGateError("previous_resend_report_unreadable") from exc
    if payload.get("resend_attempted") is True:
        raise ResendGateError("resend_already_attempted")
    if payload.get("status") == "PASS":
        raise ResendGateError("resend_already_completed")


def _write_report(path: Path, report: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _load_completed_already_verified(
    path: Path,
    *,
    exact_origin: str,
    job_requisition_id: str,
) -> dict[str, object] | None:
    if not path.is_file():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise ResendGateError("previous_resend_report_unreadable") from exc
    if payload.get("status") != "PASS" or payload.get("resolution") != "already_verified":
        return None
    if (
        payload.get("exact_origin") != exact_origin
        or payload.get("job_requisition_id") != job_requisition_id
        or payload.get("resend_attempted") is not False
        or payload.get("application_submitted") is not False
    ):
        raise ResendGateError("completed_resend_report_invalid")
    return payload


def _reconcile_already_verified(
    database: WorkflowDatabase,
    report: dict[str, object],
) -> dict[str, object]:
    account = database.get_account(ACCOUNT_KEY)
    if account is None:
        raise ResendGateError("account_metadata_missing")
    if account.exact_origin != report["exact_origin"]:
        raise ResendGateError("account_origin_changed")
    if account.state not in {AccountState.SECURE_HANDOFF, AccountState.AUTHENTICATED}:
        raise ResendGateError("account_state_not_reconcilable")

    evidence_hash = hashlib.sha256(
        (
            f"{report['exact_origin']}\n"
            f"{report['job_requisition_id']}\n"
            "successful_exact_origin_sign_in"
        ).encode()
    ).hexdigest()
    if account.state is AccountState.SECURE_HANDOFF:
        database.update_account_state(ACCOUNT_KEY, AccountState.AUTHENTICATED)
        database.record_job_event(
            JOB_KEY,
            EventType.VERIFICATION_COMPLETED,
            {
                "account_key": ACCOUNT_KEY,
                "method": "successful_exact_origin_sign_in",
                "evidence_hash": evidence_hash,
            },
        )

    reconciled = dict(report)
    reconciled["checked_at_utc"] = datetime.now(UTC).isoformat()
    reconciled["account_state_reconciled"] = True
    reconciled["account_state"] = AccountState.AUTHENTICATED.value
    reconciled["reconciliation_evidence_hash"] = evidence_hash
    return reconciled


def run_resend(repo_root: Path) -> dict[str, object]:
    pilot = load_pilot(repo_root / "config" / "workday_pilots.json")
    policy = AuthPolicy.from_file(repo_root / "config" / "auth_policy.json")
    report_path = repo_root / "runtime" / REPORT_NAME
    _load_resolution(
        repo_root / "runtime" / "phase5_workday_cdpq_account_resolution.json",
        pilot.exact_origin,
    )
    completed_report = _load_completed_already_verified(
        report_path,
        exact_origin=pilot.exact_origin,
        job_requisition_id=pilot.job_requisition_id,
    )

    database = WorkflowDatabase(repo_root / "runtime" / "ats_automation.db")
    database.initialize()
    account = database.get_account(ACCOUNT_KEY)
    if account is None:
        raise ResendGateError("account_metadata_missing")
    if account.exact_origin != pilot.exact_origin:
        raise ResendGateError("account_origin_changed")

    if completed_report is not None:
        print(
            "Existing successful exact-origin sign-in detected; "
            "reconciling the local account state only."
        )
        reconciled = _reconcile_already_verified(database, completed_report)
        _write_report(report_path, reconciled)
        return reconciled

    _assert_no_previous_attempt(report_path)
    if account.state is not AccountState.SECURE_HANDOFF:
        raise ResendGateError("account_state_not_awaiting_verification")

    injector = OnePasswordCliInjector(
        allowed_alias_prefix=policy.credential_alias_prefix,
        service_account_env=policy.service_account_env,
    )
    lookup = injector.find_login_for_origin(pilot.exact_origin)
    if lookup.status is not CredentialLookupStatus.FOUND:
        raise ResendGateError("exact_origin_credential_not_found")

    report: dict[str, object] = {
        "schema_version": "1.0.0",
        "checked_at_utc": datetime.now(UTC).isoformat(),
        "status": "FAIL",
        "platform": "Workday",
        "exact_origin": pilot.exact_origin,
        "job_requisition_id": pilot.job_requisition_id,
        "resolution": "not_run",
        "resend_attempted": False,
        "resend_confirmed": False,
        "automatic_verification_request_detected": False,
        "credential_secret_returned": False,
        "verification_material_returned": False,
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
        checks: dict[str, str] = {}
        _open_create_account_page(page, pilot, checks)
        application_main = page.get_by_role("main")
        if application_main.count() != 1 or not application_main.is_visible():
            raise ResendGateError("application_main_missing")

        sign_in = _unique_interactive(
            application_main,
            ("Sign In", "Se connecter"),
            missing_category="create_account_sign_in_control_missing",
            ambiguous_category="create_account_sign_in_control_ambiguous",
        )
        sign_in.click()
        application_main.get_by_role(
            "heading", name="Sign In", exact=True
        ).wait_for(state="visible")
        assert_exact_origin(page.url, pilot.exact_origin)

        injector.inject(lookup.credential_alias, WorkdaySignInSink(page, pilot.exact_origin))
        submit = _unique_interactive(
            application_main,
            ("Sign In", "Se connecter"),
            missing_category="sign_in_submit_control_missing",
            ambiguous_category="sign_in_submit_control_ambiguous",
        )
        submit.click()

        deadline = time.monotonic() + WAIT_SECONDS
        challenge_deadline: float | None = None
        resend_control = None
        while time.monotonic() < deadline or challenge_deadline is not None:
            assert_exact_origin(page.url, pilot.exact_origin)
            if _challenge_present(page):
                if challenge_deadline is None:
                    challenge_deadline = time.monotonic() + CHALLENGE_WAIT_SECONDS
                    print("HIGH PRIORITY: CAPTCHA detected. Solve it in the visible browser.")
                if time.monotonic() >= challenge_deadline:
                    raise ResendGateError("manual_captcha_timeout")
                time.sleep(1)
                continue
            if challenge_deadline is not None:
                challenge_deadline = None
                deadline = time.monotonic() + WAIT_SECONDS
                print("CAPTCHA cleared. Resuming the resend Gate.")

            if _visible(page.get_by_role("heading", name="My Information", exact=True)):
                report["status"] = "PASS"
                report["resolution"] = "already_verified"
                return report

            state = classify_sign_in_text(_body_text(page))
            visible_resend = []
            for label in RESEND_LABELS:
                for role in ("button", "link"):
                    locator = page.get_by_role(role, name=label, exact=True)
                    if _visible(locator):
                        visible_resend.append(locator)
            if len(visible_resend) > 1:
                raise ResendGateError("resend_control_ambiguous")
            if len(visible_resend) == 1:
                resend_control = visible_resend[0]
                break
            if state == "verification_email_sent":
                report["status"] = "PASS"
                report["resolution"] = "automatic_verification_request_detected"
                report["automatic_verification_request_detected"] = True
                report["request_observed_at_utc"] = datetime.now(UTC).isoformat()
                return report
            time.sleep(1)

        if resend_control is None:
            raise ResendGateError("resend_control_not_found")

        report["resolution"] = "resend_pending"
        report["resend_attempted"] = True
        report["request_observed_at_utc"] = datetime.now(UTC).isoformat()
        _write_report(report_path, report)
        resend_control.click()

        confirmation_deadline = time.monotonic() + 30
        while time.monotonic() < confirmation_deadline:
            if classify_sign_in_text(_body_text(page)) == "verification_email_sent":
                report["status"] = "PASS"
                report["resolution"] = "verification_email_resent"
                report["resend_confirmed"] = True
                return report
            time.sleep(1)
        raise ResendGateError("resend_confirmation_not_observed")
    except Exception as exc:
        report["failure_category"] = str(exc) if isinstance(exc, ResendGateError) else type(exc).__name__
        raise
    finally:
        runtime.close()
        report["checked_at_utc"] = datetime.now(UTC).isoformat()
        _write_report(report_path, report)


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    print("============================================================")
    print("Phase 5 Workday CDPQ verification-email resend")
    print("============================================================")
    print("This Gate signs in with the exact-origin 1Password Login.")
    print("It requests at most one verification-email resend.")
    print("It never prints credentials or verification material.")
    print("It never submits a job application.")
    print("")
    approval = input(f"Type {APPROVAL_PHRASE} to continue: ").strip()
    if approval != APPROVAL_PHRASE:
        print("CANCELLED: The exact resend approval was not provided.")
        print("No Workday action occurred.")
        return 2
    try:
        report = run_resend(repo_root)
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__}")
        if isinstance(exc, ResendGateError):
            print(f"Failure category: {exc}")
        print("No application was submitted. Do not retry automatically.")
        return 1

    print("")
    print("SUCCESS: CDPQ Workday verification-email Gate completed.")
    print(f"Resolution: {report['resolution']}")
    if report.get("account_state_reconciled") is True:
        print("Local account state: authenticated")
    print(f"Resend attempted: {'yes' if report['resend_attempted'] else 'no'}")
    print(f"Resend confirmed: {'yes' if report['resend_confirmed'] else 'no'}")
    print("Credential secret returned: no")
    print("Verification material returned: no")
    print("Application submitted: no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
