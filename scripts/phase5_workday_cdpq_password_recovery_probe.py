from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import webbrowser
from datetime import UTC, datetime, timedelta
from pathlib import Path

from ats_automation.auth import (
    AccountExistenceStatus,
    AuthPolicy,
    CredentialLookupStatus,
    GraphOutlookPasswordRecoveryProbe,
    MsalKeyringTokenProvider,
    OnePasswordCliInjector,
    PasswordRecoveryProbeRequest,
)
from ats_automation.browser.playwright_runtime import PlaywrightRuntime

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


APPROVAL_PHRASE = "APPROVE CDPQ PASSWORD RECOVERY CHECK"
WAIT_SECONDS = 180
POLL_SECONDS = 10
ALLOWED_SENDER_DOMAINS = ("myworkday.com", "workday.com", "cdpq.com")
SUBJECT_MARKERS = (
    "password",
    "mot de passe",
    "workday",
    "account recovery",
    "récupération",
)


def _open_microsoft_device_authorization(message: str) -> None:
    print("")
    print("------------------------------------------------------------")
    print("MICROSOFT GRAPH AUTHORIZATION REQUIRED")
    print("------------------------------------------------------------")
    print("This is NOT a Workday password-recovery email or code.")
    print("Microsoft will not send this device code to Outlook.")
    print("The Microsoft authorization page is opening in a PRIVATE browser window.")
    print("Enter the code shown below directly on that page.")
    print("Sign in ONLY as yann.brou222@outlook.com.")
    print("If Microsoft displays any other account, close the page and press Ctrl+C.")
    print("Do not copy the code into ChatGPT, a log, or any other message.")
    print("")
    print(message)
    print("------------------------------------------------------------")
    print("")
    _open_private_browser("https://www.microsoft.com/link")


def _open_private_browser(url: str) -> None:
    candidates: list[tuple[str, str]] = []
    for executable, private_flag in (
        ("msedge", "--inprivate"),
        ("chrome", "--incognito"),
    ):
        resolved = shutil.which(executable)
        if resolved:
            candidates.append((resolved, private_flag))

    known_locations = (
        (
            Path(os.environ.get("PROGRAMFILES(X86)", ""))
            / "Microsoft/Edge/Application/msedge.exe",
            "--inprivate",
        ),
        (
            Path(os.environ.get("PROGRAMFILES", ""))
            / "Microsoft/Edge/Application/msedge.exe",
            "--inprivate",
        ),
        (
            Path(os.environ.get("PROGRAMFILES", ""))
            / "Google/Chrome/Application/chrome.exe",
            "--incognito",
        ),
        (
            Path(os.environ.get("PROGRAMFILES(X86)", ""))
            / "Google/Chrome/Application/chrome.exe",
            "--incognito",
        ),
        (
            Path(os.environ.get("LOCALAPPDATA", ""))
            / "Google/Chrome/Application/chrome.exe",
            "--incognito",
        ),
    )
    for path, private_flag in known_locations:
        if str(path) and path.is_file():
            candidates.append((str(path), private_flag))

    if candidates:
        executable, private_flag = candidates[0]
        subprocess.Popen([executable, private_flag, url])
        return
    print("WARNING: A private browser could not be started automatically.")
    print("Open a private/incognito window manually before authorizing Microsoft.")
    webbrowser.open(url, new=2)


def _require(condition: bool, code: str, checks: dict[str, str]) -> None:
    checks[code] = "PASS" if condition else "FAIL"
    if not condition:
        raise RuntimeError(f"password-recovery probe failed: {code}")


def _visible(locator) -> bool:
    try:
        return locator.count() > 0 and locator.first.is_visible()
    except Exception:
        return False


def _click_one(page, candidates: tuple[tuple[str, str], ...], code: str) -> None:
    visible = []
    for role, name in candidates:
        locator = page.get_by_role(role, name=name, exact=True)
        if _visible(locator):
            visible.append(locator.first)
    if len(visible) != 1:
        raise RuntimeError(f"expected exactly one visible control for {code}")
    visible[0].click()


def _account_email_field(page):
    candidates = (
        page.get_by_role("textbox", name="Email Address", exact=True),
        page.get_by_role("textbox", name="Email", exact=True),
        page.locator('input[type="email"]'),
    )
    visible = [candidate.first for candidate in candidates if _visible(candidate)]
    if len(visible) != 1:
        raise RuntimeError("expected exactly one visible password-recovery email field")
    return visible[0]


def _click_workday_forgot_password(page) -> None:
    main = page.get_by_role("main")
    control = main.get_by_role(
        "button",
        name="Forgot your password?",
        exact=True,
    )
    if control.count() != 1 or not control.is_visible():
        raise RuntimeError(
            "expected one visible CDPQ Workday Forgot your password? button"
        )
    control.click()


def _open_recovery_form(page, pilot, checks: dict[str, str]) -> None:
    page.goto(pilot.url, wait_until="domcontentloaded")
    assert_exact_origin(page.url, pilot.exact_origin)
    checks["exact_cdpq_origin"] = "PASS"
    title_ok, _, _, _ = wait_for_public_job_identity(page)
    _require(title_ok, "job_title", checks)

    decline = page.get_by_role("button", name="Decline", exact=True)
    if _visible(decline):
        decline.click()

    _click_one(page, (("button", "Apply"),), "apply")
    dialog = page.get_by_role("dialog", name="Start Your Application")
    dialog.wait_for(state="visible")
    manual = dialog.get_by_role("button", name=pilot.approved_entry_mode, exact=True)
    _require(manual.count() == 1, "single_manual_entry", checks)
    manual.click()
    page.get_by_role("heading", name="Create Account", exact=True).wait_for(
        state="visible"
    )
    assert_exact_origin(page.url, pilot.exact_origin)
    checks["create_account_page_origin"] = "PASS"

    _click_workday_forgot_password(page)
    assert_exact_origin(page.url, pilot.exact_origin)
    page.get_by_role("heading", name="Forgot Password", exact=True).wait_for(
        state="visible"
    )
    checks["forgot_password_path"] = "PASS"
    checks["recovery_page_origin"] = "PASS"


def _poll_for_recovery_message(
    probe: GraphOutlookPasswordRecoveryProbe,
    request: PasswordRecoveryProbeRequest,
):
    deadline = time.monotonic() + WAIT_SECONDS
    observation = probe.observe(request)
    while (
        observation.status is AccountExistenceStatus.NOT_PROVEN
        and time.monotonic() < deadline
    ):
        time.sleep(POLL_SECONDS)
        observation = probe.observe(request)
    return observation


def run_probe(repo_root: Path) -> dict[str, object]:
    pilot = load_pilot(repo_root / "config" / "workday_pilots.json")
    policy = AuthPolicy.from_file(repo_root / "config" / "auth_policy.json")
    profile = repo_root / "runtime" / "workday-cdpq-account-discovery-profile"
    report_path = repo_root / "runtime" / "phase5_workday_cdpq_recovery_probe.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    checks: dict[str, str] = {}
    status = "FAIL"
    resolution = "not_run"
    failure = ""
    reset_requested = False

    injector = OnePasswordCliInjector(
        allowed_alias_prefix=policy.credential_alias_prefix,
        service_account_env=policy.service_account_env,
    )
    lookup = injector.find_login_for_origin(pilot.exact_origin)
    _require(
        lookup.status is CredentialLookupStatus.NOT_FOUND,
        "onepassword_lookup_remains_not_found",
        checks,
    )

    graph_client_id = os.environ.get(policy.graph_client_id_env, "").strip()
    _require(bool(graph_client_id), "graph_client_id_available", checks)
    token_provider = MsalKeyringTokenProvider(
        client_id=graph_client_id,
        mailbox_account=policy.mailbox_account,
        authority=policy.graph_authority,
        scopes=policy.graph_scopes,
        device_prompt=_open_microsoft_device_authorization,
    )
    print("Checking the saved Microsoft Graph authorization...")
    token_provider.acquire_token()
    print("Microsoft Graph authorization: PASS")
    print("No Workday password-recovery request has been sent yet.")
    checks["outlook_provider_available"] = "PASS"
    probe = GraphOutlookPasswordRecoveryProbe(token_provider)

    runtime = PlaywrightRuntime.launch(
        user_data_dir=profile,
        headless=False,
        timeout_ms=30000,
    )
    try:
        page = runtime.active_native_page()
        _open_recovery_form(page, pilot, checks)
        email = _account_email_field(page)
        _require(email.input_value() == "", "recovery_email_initially_empty", checks)
        email.fill(policy.candidate_email)
        _require(
            email.input_value().casefold() == policy.candidate_email.casefold(),
            "approved_email_entered",
            checks,
        )
        assert_exact_origin(page.url, pilot.exact_origin)

        requested_after = datetime.now(UTC).replace(microsecond=0)
        _click_one(
            page,
            (("button", "Submit"), ("button", "Reset Password")),
            "single_recovery_submit",
        )
        reset_requested = True
        print("Workday password-recovery request: SENT ONCE")
        print("Waiting for authenticated Outlook message metadata...")
        checks["single_recovery_request_sent"] = "PASS"
        assert_exact_origin(page.url, pilot.exact_origin)
        checks["post_request_origin"] = "PASS"

        expires_at = requested_after + timedelta(seconds=WAIT_SECONDS)
        request = PasswordRecoveryProbeRequest(
            mailbox_account=policy.mailbox_account,
            exact_origin=pilot.exact_origin,
            sender_domains=ALLOWED_SENDER_DOMAINS,
            subject_markers=SUBJECT_MARKERS,
            requested_after=requested_after.isoformat().replace("+00:00", "Z"),
            expires_at=expires_at.isoformat().replace("+00:00", "Z"),
        )
        observation = _poll_for_recovery_message(probe, request)
        resolution = observation.status.value
        _require(
            observation.status is not AccountExistenceStatus.BLOCKED,
            "mailbox_observation_not_blocked",
            checks,
        )
        if observation.status is AccountExistenceStatus.EXISTING_ACCOUNT:
            checks["existing_account_proven_by_authenticated_email"] = "PASS"
        elif observation.status is AccountExistenceStatus.NOT_PROVEN:
            checks["absence_not_misclassified_as_missing_account"] = "PASS"
        elif observation.status is AccountExistenceStatus.AMBIGUOUS:
            checks["ambiguous_mailbox_state_stopped"] = "PASS"
        status = "PASS"
    except Exception as exc:
        failure = str(exc)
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
            "credential_lookup_status": lookup.status.value,
            "account_existence_resolution": resolution,
            "checks": checks,
            "failure": failure,
            "credential_secret_read": False,
            "mail_body_read": False,
            "reset_requested": reset_requested,
            "password_changed": False,
            "account_created": False,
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
    print("Phase 5 Workday CDPQ password-recovery existence probe")
    print("============================================================")
    print("This Gate may send exactly one password-recovery email.")
    print("It reads authenticated Outlook message metadata only.")
    print("It does not read email bodies, reset a password, create an account,")
    print("or submit an application.")
    print("")
    approval = input(f"Type {APPROVAL_PHRASE} to continue: ").strip()
    if approval != APPROVAL_PHRASE:
        print("CANCELLED: The exact one-time recovery approval was not provided.")
        print("No password-recovery request was sent.")
        return 2
    try:
        report = run_probe(repo_root)
    except Exception as exc:
        print(f"FAILED: {exc}")
        print("No account was created and no application was submitted.")
        return 1
    print("")
    print("SUCCESS: CDPQ Workday password-recovery probe completed.")
    print(f"Account existence resolution: {report['account_existence_resolution']}")
    print(f"Checks passed: {len(report['checks'])}")
    print("Password-recovery request sent: yes")
    print("Credential secret read: no")
    print("Outlook message body read: no")
    print("Password changed: no")
    print("Account created: no")
    print("Application submitted: no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
