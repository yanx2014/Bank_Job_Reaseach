from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from ats_automation.auth import AuthPolicy, CredentialLookupStatus, OnePasswordCliInjector
from ats_automation.browser.playwright_runtime import PlaywrightRuntime

from phase5_workday_cdpq_acceptance import (
    EXPECTED_ENTRY_MODES,
    assert_exact_origin,
    load_pilot,
    wait_for_public_job_identity,
)


def _require(condition: bool, code: str, checks: dict[str, str]) -> None:
    checks[code] = "PASS" if condition else "FAIL"
    if not condition:
        raise RuntimeError(f"account discovery check failed: {code}")


def _visible(locator) -> bool:
    try:
        return locator.count() > 0 and locator.first.is_visible()
    except Exception:
        return False


def run_discovery(repo_root: Path) -> dict[str, object]:
    pilot = load_pilot(repo_root / "config" / "workday_pilots.json")
    policy = AuthPolicy.from_file(repo_root / "config" / "auth_policy.json")
    profile = repo_root / "runtime" / "workday-cdpq-account-discovery-profile"
    report_path = repo_root / "runtime" / "phase5_workday_cdpq_account_discovery.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    checks: dict[str, str] = {}
    lookup_status = "not_run"
    status = "FAIL"
    failure = ""

    injector = OnePasswordCliInjector(
        allowed_alias_prefix=policy.credential_alias_prefix,
        service_account_env=policy.service_account_env,
    )
    lookup = injector.find_login_for_origin(pilot.exact_origin)
    lookup_status = lookup.status.value
    _require(
        lookup.status is not CredentialLookupStatus.PROVIDER_UNAVAILABLE,
        "onepassword_provider_available",
        checks,
    )
    _require(
        lookup.status is not CredentialLookupStatus.AMBIGUOUS,
        "onepassword_origin_lookup_unambiguous",
        checks,
    )
    checks["onepassword_exact_origin_lookup"] = "PASS"

    runtime = PlaywrightRuntime.launch(
        user_data_dir=profile,
        headless=False,
        timeout_ms=30000,
    )
    try:
        page = runtime.active_native_page()
        page.goto(pilot.url, wait_until="domcontentloaded")
        assert_exact_origin(page.url, pilot.exact_origin)
        checks["exact_cdpq_origin"] = "PASS"

        title_ok, _, _, _ = wait_for_public_job_identity(page)
        _require(title_ok, "job_title", checks)

        decline = page.get_by_role("button", name="Decline", exact=True)
        if _visible(decline):
            decline.click()

        apply_button = page.get_by_role("button", name="Apply", exact=True)
        _require(apply_button.count() == 1, "single_apply_entry", checks)
        apply_button.click()
        dialog = page.get_by_role("dialog", name="Start Your Application")
        dialog.wait_for(state="visible")
        for label in EXPECTED_ENTRY_MODES:
            _require(
                dialog.get_by_role("button", name=label, exact=True).count() == 1,
                f"entry_mode_{label.casefold().replace(' ', '_')}",
                checks,
            )
        dialog.get_by_role("button", name=pilot.approved_entry_mode, exact=True).click()
        page.get_by_role("heading", name="Create Account", exact=True).wait_for(
            state="visible"
        )
        assert_exact_origin(page.url, pilot.exact_origin)
        checks["account_page_stayed_on_origin"] = "PASS"

        body_text = page.locator("body").inner_text()
        _require("Sign In" in body_text, "sign_in_path_present", checks)
        email = page.get_by_role("textbox", name="Email Address", exact=True)
        passwords = page.locator('input[type="password"]')
        consent = page.get_by_role(
            "checkbox",
            name="Yes, I have read and consent to the terms and conditions",
            exact=True,
        )
        _require(email.count() == 1, "email_field_present", checks)
        _require(passwords.count() == 2, "password_fields_present", checks)
        _require(consent.count() == 1, "consent_control_present", checks)
        _require(email.input_value() == "", "email_field_untouched", checks)
        _require(
            all(passwords.nth(index).input_value() == "" for index in range(2)),
            "password_fields_untouched",
            checks,
        )
        _require(not consent.is_checked(), "consent_untouched", checks)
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
            "credential_lookup_status": lookup_status,
            "checks": checks,
            "failure": failure,
            "credential_secret_read": False,
            "reset_requested": False,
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
    print("Phase 5 Workday CDPQ real account discovery")
    print("============================================================")
    print("This gate reads non-secret 1Password item metadata only.")
    print("It does not read a username or password and does not request a reset.")
    print("It does not create an account or submit an application.")
    print("")
    try:
        report = run_discovery(repo_root)
    except Exception as exc:
        print(f"FAILED: {exc}")
        print("The browser was closed safely.")
        return 1
    print("SUCCESS: Workday CDPQ account discovery passed.")
    print(f"Credential lookup status: {report['credential_lookup_status']}")
    print(f"Checks passed: {len(report['checks'])}")
    print("Credential secret read: no")
    print("Password reset requested: no")
    print("Account created: no")
    print("Application submitted: no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
