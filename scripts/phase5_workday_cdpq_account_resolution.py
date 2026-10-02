from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from ats_automation.auth import (
    AccountAlreadyExistsError,
    AccountLifecycleCoordinator,
    AccountLifecycleStatus,
    AuthPolicy,
    CredentialLookupStatus,
    OnePasswordCliInjector,
    SecureAuthService,
)
from ats_automation.browser.playwright_runtime import PlaywrightRuntime
from ats_automation.browser.preparation import OriginPolicy
from ats_automation.database import WorkflowDatabase
from ats_automation.enums import AccountState, ApplicationState, AuthAction
from ats_automation.models import AccountMetadata, JobOffer

try:
    from .phase5_workday_cdpq_acceptance import (
        assert_exact_origin,
        load_pilot,
        wait_for_public_job_identity,
    )
except ImportError:  # Direct script execution from the repository root.
    from phase5_workday_cdpq_acceptance import (
        assert_exact_origin,
        load_pilot,
        wait_for_public_job_identity,
    )


APPROVAL_PHRASE = "APPROVE CDPQ ACCOUNT RESOLUTION"
JOB_KEY = "workday:cdpq:R04871"
ACCOUNT_KEY = "workday:cdpq"
CREDENTIAL_ALIAS = "op://Job Applications/CDPQ Workday"
RESULT_WAIT_SECONDS = 45
CHALLENGE_WAIT_SECONDS = 1800
POLL_SECONDS = 1

_EXISTING_ACCOUNT_MARKERS = (
    "an account with this email address already exists",
    "an account with this email already exists",
    "email address is already registered",
    "email is already registered",
    "already associated with an account",
    "email address is already in use",
)
_VERIFICATION_MARKERS = (
    "verify your email",
    "verify your email address",
    "verification code",
    "check your email",
    "email verification",
)


def classify_account_result_text(text: str) -> str:
    normalized = " ".join(text.casefold().split())
    if any(marker in normalized for marker in _EXISTING_ACCOUNT_MARKERS):
        return "existing_account"
    if any(marker in normalized for marker in _VERIFICATION_MARKERS):
        return "verification_required"
    return ""


def _visible(locator) -> bool:
    try:
        return locator.count() > 0 and locator.first.is_visible()
    except Exception:
        return False


def _safe_evidence(page_url: str, outcome: str) -> str:
    digest = hashlib.sha256(f"{page_url}\n{outcome}".encode()).hexdigest()
    return f"workday-account:sha256:{digest}"


def _open_create_account_page(page, pilot, checks: dict[str, str]) -> None:
    page.goto(pilot.url, wait_until="domcontentloaded")
    assert_exact_origin(page.url, pilot.exact_origin)
    checks["exact_cdpq_origin"] = "PASS"
    title_ok, _, _, _ = wait_for_public_job_identity(page)
    if not title_ok:
        raise RuntimeError("the approved CDPQ requisition identity was not observed")
    checks["job_identity"] = "PASS"

    decline = page.get_by_role("button", name="Decline", exact=True)
    if _visible(decline):
        decline.click()

    apply_button = page.get_by_role("button", name="Apply", exact=True)
    if apply_button.count() != 1 or not apply_button.is_visible():
        raise RuntimeError("expected one visible Apply button")
    apply_button.click()

    dialog = page.get_by_role("dialog", name="Start Your Application")
    dialog.wait_for(state="visible")
    manual = dialog.get_by_role("button", name=pilot.approved_entry_mode, exact=True)
    if manual.count() != 1 or not manual.is_visible():
        raise RuntimeError("the approved Workday entry mode is unavailable")
    manual.click()

    page.get_by_role("heading", name="Create Account", exact=True).wait_for(
        state="visible"
    )
    assert_exact_origin(page.url, pilot.exact_origin)
    checks["create_account_page_origin"] = "PASS"

    email = page.get_by_role("textbox", name="Email Address", exact=True)
    passwords = page.locator('input[type="password"]:visible')
    consent = page.get_by_role(
        "checkbox",
        name="Yes, I have read and consent to the terms and conditions",
        exact=True,
    )
    if email.count() != 1 or passwords.count() != 2 or consent.count() != 1:
        raise RuntimeError("the observed Workday account form changed")
    if email.input_value() or any(
        passwords.nth(index).input_value() for index in range(passwords.count())
    ):
        raise RuntimeError("the Workday account form was not initially empty")
    checks["account_form_exact"] = "PASS"


class WorkdayAccountCreationPage:
    def __init__(self, page, exact_origin: str) -> None:
        self._page = page
        self._exact_origin = exact_origin

    @property
    def url(self) -> str:
        return str(self._page.url)

    def challenge_category(self) -> str | None:
        body = self._body_text().casefold()
        challenge_frames = self._page.locator(
            'iframe[src*="captcha" i], iframe[src*="recaptcha" i], '
            'iframe[src*="hcaptcha" i], iframe[src*="turnstile" i]'
        )
        if challenge_frames.count() > 0 or any(
            marker in body
            for marker in (
                "verify you are human",
                "i am not a robot",
                "je ne suis pas un robot",
                "security challenge",
            )
        ):
            return "captcha"
        return None

    def username_required(self) -> bool:
        return False

    def username_available(self, candidate: str) -> bool:
        del candidate
        return False

    def enter_account_username(self, username: str) -> None:
        del username
        raise RuntimeError("CDPQ Workday does not use a separate username field")

    def enter_generated_credentials(
        self,
        login_identifier: str,
        password: str,
        *,
        identifier_required: bool,
    ) -> None:
        if not identifier_required:
            raise RuntimeError("CDPQ Workday account creation requires an identifier")
        assert_exact_origin(self.url, self._exact_origin)
        email = self._page.get_by_role(
            "textbox", name="Email Address", exact=True
        )
        passwords = self._page.locator('input[type="password"]:visible')
        if email.count() != 1 or passwords.count() != 2:
            raise RuntimeError("the exact Workday credential controls changed")
        email.fill(login_identifier)
        for index in range(2):
            passwords.nth(index).fill(password)

    def submit_account_action(self, action: AuthAction) -> str | None:
        if action is not AuthAction.CREATE_ACCOUNT:
            raise RuntimeError("this page accepts only account creation")
        assert_exact_origin(self.url, self._exact_origin)

        consent = self._page.get_by_role(
            "checkbox",
            name="Yes, I have read and consent to the terms and conditions",
            exact=True,
        )
        create = self._page.get_by_role("button", name="Create Account", exact=True)
        if consent.count() != 1 or create.count() != 1:
            raise RuntimeError("the Workday account action is ambiguous")
        if not consent.is_checked():
            consent.check()
        create.click()

        deadline = time.monotonic() + RESULT_WAIT_SECONDS
        challenge_deadline: float | None = None
        challenge_announced = False
        while time.monotonic() < deadline or challenge_deadline is not None:
            assert_exact_origin(self.url, self._exact_origin)
            challenge = self.challenge_category()
            if challenge:
                if challenge_deadline is None:
                    challenge_deadline = time.monotonic() + CHALLENGE_WAIT_SECONDS
                if not challenge_announced:
                    print("")
                    print("HIGH PRIORITY: CAPTCHA detected for CDPQ Workday R04871.")
                    print("Solve it in the visible browser. The current session is preserved.")
                    print("The Gate will resume automatically when the challenge disappears.")
                    challenge_announced = True
                if time.monotonic() >= challenge_deadline:
                    raise RuntimeError("manual CAPTCHA resolution timed out")
                time.sleep(POLL_SECONDS)
                continue
            if challenge_deadline is not None:
                challenge_deadline = None
                deadline = time.monotonic() + RESULT_WAIT_SECONDS
                print("CAPTCHA cleared. Resuming account-result verification.")

            body = self._body_text()
            classification = classify_account_result_text(body)
            if classification == "existing_account":
                raise AccountAlreadyExistsError(
                    _safe_evidence(self.url, classification)
                )
            if classification == "verification_required":
                return _safe_evidence(self.url, classification)
            if _visible(
                self._page.get_by_role("heading", name="My Information", exact=True)
            ):
                return _safe_evidence(self.url, "account_created")
            time.sleep(POLL_SECONDS)
        return None

    def _body_text(self) -> str:
        try:
            return self._page.locator("body").inner_text(timeout=5000)[:100000]
        except Exception:
            return ""


def _load_recovery_precondition(repo_root: Path, exact_origin: str) -> dict[str, object]:
    path = repo_root / "runtime" / "phase5_workday_cdpq_recovery_probe.json"
    if not path.is_file():
        raise RuntimeError("the successful CDPQ recovery-probe report is missing")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if (
        payload.get("status") != "PASS"
        or payload.get("exact_origin") != exact_origin
        or payload.get("credential_lookup_status") != "not_found"
        or payload.get("account_existence_resolution") != "not_proven"
        or payload.get("reset_requested") is not True
        or payload.get("account_created") is not False
        or payload.get("application_submitted") is not False
    ):
        raise RuntimeError("the CDPQ recovery-probe report is not an approved precondition")
    return payload


def _ensure_metadata(
    database: WorkflowDatabase,
    *,
    pilot,
    candidate_email: str,
) -> None:
    database.initialize()
    existing_job = database.get_job(JOB_KEY)
    if existing_job is None:
        database.insert_job(
            JOB_KEY,
            JobOffer(
                source="LinkedIn",
                source_job_id=pilot.job_requisition_id,
                source_url=pilot.url,
                employer=pilot.employer,
                title=pilot.job_title,
                country="France",
                application_url=pilot.url,
                ats_platform="Workday",
                language="French",
            ),
            initial_state=ApplicationState.AUTH_PENDING,
        )
    else:
        if (
            existing_job.offer.application_url != pilot.url
            or existing_job.offer.source_job_id != pilot.job_requisition_id
        ):
            raise RuntimeError("stored CDPQ pilot metadata does not match R04871")

    existing_account = database.get_account(ACCOUNT_KEY)
    if existing_account is None:
        database.upsert_account(
            ACCOUNT_KEY,
            AccountMetadata(
                ats_platform="Workday",
                exact_origin=pilot.exact_origin,
                employer=pilot.employer,
                account_identifier_hint=candidate_email,
                credential_alias=CREDENTIAL_ALIAS,
                state=AccountState.LOOKUP,
            ),
        )
    else:
        if (
            existing_account.exact_origin != pilot.exact_origin
            or existing_account.account_identifier_hint.casefold()
            != candidate_email.casefold()
            or existing_account.credential_alias != CREDENTIAL_ALIAS
        ):
            raise RuntimeError("stored CDPQ account metadata is inconsistent")
        if existing_account.state in {
            AccountState.ACCOUNT_CREATION_PENDING,
            AccountState.RESET_REQUESTED,
            AccountState.SECURE_HANDOFF,
            AccountState.LOCKED_OR_MFA_REQUIRED,
        }:
            raise RuntimeError(
                "the CDPQ account already has a terminal or unreconciled state"
            )


def run_resolution(repo_root: Path) -> dict[str, object]:
    pilot = load_pilot(repo_root / "config" / "workday_pilots.json")
    policy = AuthPolicy.from_file(repo_root / "config" / "auth_policy.json")
    _load_recovery_precondition(repo_root, pilot.exact_origin)

    report_path = repo_root / "runtime" / "phase5_workday_cdpq_account_resolution.json"
    profile = repo_root / "runtime" / "workday-cdpq-account-discovery-profile"
    database = WorkflowDatabase(repo_root / "runtime" / "ats_automation.db")
    _ensure_metadata(database, pilot=pilot, candidate_email=policy.candidate_email)

    checks: dict[str, str] = {
        "recovery_probe_precondition": "PASS",
        "persistent_metadata_exact": "PASS",
    }
    status = "FAIL"
    resolution = "not_run"
    account_created = False
    existing_account_detected = False
    verification_required = False
    failure_category = ""

    injector = OnePasswordCliInjector(
        allowed_alias_prefix=policy.credential_alias_prefix,
        service_account_env=policy.service_account_env,
    )
    lookup = injector.find_login_for_origin(pilot.exact_origin)
    if lookup.status is not CredentialLookupStatus.NOT_FOUND:
        raise RuntimeError(
            f"exact-origin credential lookup must be not_found, got {lookup.status.value}"
        )
    ready, _ = injector.readiness()
    if not ready:
        raise RuntimeError("1Password is unavailable")
    checks["onepassword_exact_origin_absent"] = "PASS"
    checks["onepassword_provider_available"] = "PASS"

    runtime = PlaywrightRuntime.launch(
        user_data_dir=profile,
        headless=False,
        timeout_ms=30000,
    )
    try:
        page = runtime.active_native_page()
        _open_create_account_page(page, pilot, checks)
        action_page = WorkdayAccountCreationPage(page, pilot.exact_origin)

        auth = SecureAuthService(database)
        approval_id = auth.request_action(
            job_key=JOB_KEY,
            account_key=ACCOUNT_KEY,
            action=AuthAction.CREATE_ACCOUNT,
            ttl_minutes=30,
        )
        auth.approve_action(approval_id)
        checks["origin_bound_one_use_approval"] = "PASS"

        coordinator = AccountLifecycleCoordinator(
            database,
            username_policy=policy.username_policy(),
            approved_login_identifier=policy.candidate_email,
        )
        result = coordinator.create_account(
            job_key=JOB_KEY,
            account_key=ACCOUNT_KEY,
            approval_id=approval_id,
            login_identifier=policy.candidate_email,
            provisioner=injector,
            page=action_page,
        )

        if result.status is AccountLifecycleStatus.USER_ACTION_REQUIRED:
            if action_page.challenge_category() != "captcha":
                raise RuntimeError("account creation requires unsupported user action")
            print("Solve the CAPTCHA in the visible browser, then press Enter here.")
            input()
            result = coordinator.create_account(
                job_key=JOB_KEY,
                account_key=ACCOUNT_KEY,
                approval_id=approval_id,
                login_identifier=policy.candidate_email,
                provisioner=injector,
                page=action_page,
            )

        resolution = result.status.value
        if result.status is AccountLifecycleStatus.VERIFICATION_REQUIRED:
            account_created = True
            verification_required = True
            checks["new_account_confirmed"] = "PASS"
            checks["credential_origin_finalized"] = "PASS"
            status = "PASS"
        elif result.status is AccountLifecycleStatus.EXISTING_ACCOUNT:
            existing_account_detected = True
            checks["existing_account_confirmed"] = "PASS"
            checks["provisional_credential_archived"] = "PASS"
            status = "PASS"
        elif result.status is AccountLifecycleStatus.AMBIGUOUS:
            checks["ambiguous_result_locked"] = "PASS"
            raise RuntimeError("account result is ambiguous and automatic retry is forbidden")
        else:
            raise RuntimeError(f"unsupported account-resolution result: {result.status.value}")
    except Exception as exc:
        failure_category = type(exc).__name__
        raise
    finally:
        runtime.close()
        report = {
            "schema_version": "1.0.0",
            "checked_at_utc": datetime.now(UTC).isoformat(),
            "status": status,
            "platform": "Workday",
            "exact_origin": pilot.exact_origin,
            "job_requisition_id": pilot.job_requisition_id,
            "resolution": resolution,
            "checks": checks,
            "failure_category": failure_category,
            "credential_secret_returned": False,
            "credential_origin_finalized": account_created,
            "provisional_credential_archived": existing_account_detected,
            "existing_account_detected": existing_account_detected,
            "account_created": account_created,
            "verification_required": verification_required,
            "password_reset": False,
            "application_submitted": False,
        }
        report_path.write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    return report


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    print("============================================================")
    print("Phase 5 Workday CDPQ controlled account resolution")
    print("============================================================")
    print("This Gate may create one CDPQ Workday account with the approved Outlook address.")
    print("It may create a provisional 1Password Login with a generated strong password.")
    print("If Workday proves the account already exists, that provisional Login is archived.")
    print("It never submits a job application.")
    print("")
    approval = input(f"Type {APPROVAL_PHRASE} to continue: ").strip()
    if approval != APPROVAL_PHRASE:
        print("CANCELLED: The exact account-resolution approval was not provided.")
        print("No Workday or 1Password mutation occurred.")
        return 2
    try:
        report = run_resolution(repo_root)
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__}")
        print("Automatic retry is prohibited until ChatGPT reviews the safe report.")
        print("No application was submitted.")
        return 1

    print("")
    print("SUCCESS: CDPQ Workday account resolution completed.")
    print(f"Resolution: {report['resolution']}")
    print(f"Account created: {'yes' if report['account_created'] else 'no'}")
    print(
        "Existing account detected: "
        + ("yes" if report["existing_account_detected"] else "no")
    )
    print(
        "Verification required: "
        + ("yes" if report["verification_required"] else "no")
    )
    print("Credential secret returned: no")
    print("Password reset: no")
    print("Application submitted: no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
