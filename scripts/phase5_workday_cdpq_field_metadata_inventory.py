from __future__ import annotations

import hashlib
import json
import re
import sys
import time
import unicodedata
from datetime import UTC, datetime
from pathlib import Path

from ats_automation.auth import AuthPolicy, CredentialLookupStatus, OnePasswordCliInjector
from ats_automation.browser.playwright_runtime import PlaywrightRuntime
from ats_automation.database import WorkflowDatabase
from ats_automation.enums import AccountState

try:
    from .phase5_workday_cdpq_acceptance import assert_exact_origin, load_pilot
    from .phase5_workday_cdpq_account_resolution import _open_create_account_page
    from .phase5_workday_cdpq_authenticated_inventory import (
        APPLICATION_PROGRESS_LABELS,
        CHALLENGE_WAIT_SECONDS,
        CONTINUE_LABELS,
        SIGN_IN_FAILURE_MARKERS,
        WAIT_SECONDS,
        _safe_field_inventory,
        _validate_authenticated_progress,
        _visible_count,
    )
    from .phase5_workday_cdpq_verification_resend import (
        WorkdaySignInSink,
        _challenge_present,
        _unique_interactive,
    )
except ImportError:
    from phase5_workday_cdpq_acceptance import assert_exact_origin, load_pilot
    from phase5_workday_cdpq_account_resolution import _open_create_account_page
    from phase5_workday_cdpq_authenticated_inventory import (
        APPLICATION_PROGRESS_LABELS,
        CHALLENGE_WAIT_SECONDS,
        CONTINUE_LABELS,
        SIGN_IN_FAILURE_MARKERS,
        WAIT_SECONDS,
        _safe_field_inventory,
        _validate_authenticated_progress,
        _visible_count,
    )
    from phase5_workday_cdpq_verification_resend import (
        WorkdaySignInSink,
        _challenge_present,
        _unique_interactive,
    )


APPROVAL_PHRASE = "APPROVE CDPQ FIELD METADATA INVENTORY"
ACCOUNT_KEY = "workday:cdpq"
REPORT_NAME = "phase5_workday_cdpq_field_metadata_inventory.json"
SOURCE_REPORT_NAME = "phase5_workday_cdpq_authenticated_inventory.json"
FIELD_SELECTOR = (
    'input:not([type="hidden"]):not([type="submit"]):not([type="button"]), '
    "textarea, select"
)
FORBIDDEN_INPUT_TYPES = {"password"}


class FieldMetadataInventoryGateError(RuntimeError):
    pass


def _require(condition: bool, category: str, checks: dict[str, str]) -> None:
    checks[category] = "PASS" if condition else "FAIL"
    if not condition:
        raise FieldMetadataInventoryGateError(category)


def _load_inventory_precondition(
    path: Path,
    *,
    exact_origin: str,
    job_requisition_id: str,
) -> dict[str, object]:
    if not path.is_file():
        raise FieldMetadataInventoryGateError("authenticated_inventory_report_missing")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise FieldMetadataInventoryGateError(
            "authenticated_inventory_report_unreadable"
        ) from exc
    if (
        payload.get("status") != "PASS"
        or payload.get("exact_origin") != exact_origin
        or payload.get("job_requisition_id") != job_requisition_id
        or payload.get("workflow_stage") != "my_information"
        or payload.get("personal_data_entered") is not False
        or payload.get("resume_uploaded") is not False
        or payload.get("application_submitted") is not False
        or not isinstance(payload.get("field_inventory"), dict)
    ):
        raise FieldMetadataInventoryGateError(
            "authenticated_inventory_precondition_failed"
        )
    return payload


def _normalized_key(label: str) -> str:
    ascii_label = unicodedata.normalize("NFKD", label).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", ascii_label.casefold()).strip("_")


def _normalize_field_metadata(
    raw_fields: object,
    *,
    exact_origin: str,
) -> list[dict[str, object]]:
    if not isinstance(raw_fields, list):
        raise FieldMetadataInventoryGateError("field_metadata_invalid")
    result: list[dict[str, object]] = []
    for index, raw in enumerate(raw_fields, start=1):
        if not isinstance(raw, dict):
            raise FieldMetadataInventoryGateError("field_metadata_invalid")
        input_type = str(raw.get("input_type", "")).strip().casefold()[:40]
        if input_type in FORBIDDEN_INPUT_TYPES:
            raise FieldMetadataInventoryGateError("secret_bearing_field_unexpected")
        label = " ".join(str(raw.get("label", "")).split())[:240]
        autocomplete = " ".join(str(raw.get("autocomplete", "")).split())[:80]
        normalized_label = _normalized_key(label)
        field_context = str(raw.get("field_context", ""))
        if not re.fullmatch(r"formField-[A-Za-z0-9_-]{1,100}", field_context):
            field_context = ""
        semantic_scope = "preferred_name" if field_context.startswith("formField-preferredName--") else ""
        if semantic_scope:
            normalized_label = "preferred_" + normalized_label
        if not normalized_label:
            normalized_label = f"unlabeled_{input_type or 'control'}_{index}"
            label = f"Unlabeled {input_type or 'control'} {index}"
            mapping_status = "manual_mapping_required"
        else:
            mapping_status = "classification_pending"
        fingerprint = hashlib.sha256(
            f"{exact_origin}\n{normalized_label}\n{input_type}".encode()
        ).hexdigest()[:16]
        result.append(
            {
                "field_index": index,
                "field_fingerprint": fingerprint,
                "label": label,
                "normalized_label": normalized_label,
                "input_type": input_type,
                "required": bool(raw.get("required", False)),
                "autocomplete": autocomplete,
                "mapping_status": mapping_status,
                "answer_key": "",
                "field_context": field_context,
                "semantic_scope": semantic_scope,
                "group_required": bool(raw.get("group_required", False)),
            }
        )
    return result


def _safe_field_metadata(main, *, exact_origin: str) -> list[dict[str, object]]:
    raw_fields = main.locator(FIELD_SELECTOR).evaluate_all(
        r"""
        elements => elements
          .filter(el => {
            const style = window.getComputedStyle(el);
            const rect = el.getBoundingClientRect();
            return style.visibility !== 'hidden' && style.display !== 'none' &&
              rect.width > 0 && rect.height > 0;
          })
          .map((el, index) => {
            const labelledBy = (el.getAttribute('aria-labelledby') || '')
              .split(/\s+/)
              .filter(Boolean)
              .map(id => document.getElementById(id))
              .filter(Boolean)
              .map(node => node.innerText || node.textContent || '')
              .join(' ');
            const explicit = el.id
              ? Array.from(document.querySelectorAll('label[for]'))
                  .find(label => label.htmlFor === el.id)
              : null;
            const wrapping = el.closest('label');
            const label = el.getAttribute('aria-label') || labelledBy ||
              (explicit ? explicit.innerText || explicit.textContent : '') ||
              (wrapping ? wrapping.innerText || wrapping.textContent : '') ||
              el.getAttribute('placeholder') || '';
            const inputType = el.tagName.toLowerCase() === 'input'
              ? (el.getAttribute('type') || 'text').toLowerCase()
              : el.tagName.toLowerCase();
            return {
              label,
              field_context: el.closest('[data-automation-id^="formField-"]')?.getAttribute('data-automation-id') || '',
              group_required: !!el.closest('[data-automation-id^="formField-"]')?.querySelector('label, legend')?.textContent.includes('*'),
              input_type: inputType,
              required: el.required || el.getAttribute('aria-required') === 'true',
              autocomplete: el.getAttribute('autocomplete') || ''
            };
          })
        """
    )
    return _normalize_field_metadata(raw_fields, exact_origin=exact_origin)


def _safe_one_field_metadata(locator, *, exact_origin: str) -> dict[str, object]:
    """Identify one already-bound input without rescanning the whole form.

    This deliberately returns only label/type/requirement/autocomplete, never
    the input's value or surrounding page text.
    """
    raw = locator.evaluate(
        r"""el => {
          const labelledBy = (el.getAttribute('aria-labelledby') || '')
            .split(/\s+/).filter(Boolean)
            .map(id => document.getElementById(id)).filter(Boolean)
            .map(node => node.innerText || node.textContent || '').join(' ');
          const explicit = el.id
            ? Array.from(document.querySelectorAll('label[for]'))
                .find(label => label.htmlFor === el.id)
            : null;
          const wrapping = el.closest('label');
          const label = el.getAttribute('aria-label') || labelledBy ||
            (explicit ? explicit.innerText || explicit.textContent : '') ||
            (wrapping ? wrapping.innerText || wrapping.textContent : '') ||
            el.getAttribute('placeholder') || '';
          return {
            label,
            field_context: el.closest('[data-automation-id^="formField-"]')?.getAttribute('data-automation-id') || '',
            group_required: !!el.closest('[data-automation-id^="formField-"]')?.querySelector('label, legend')?.textContent.includes('*'),
            input_type: el.tagName.toLowerCase() === 'input'
              ? (el.getAttribute('type') || 'text').toLowerCase()
              : el.tagName.toLowerCase(),
            required: el.required || el.getAttribute('aria-required') === 'true',
            autocomplete: el.getAttribute('autocomplete') || ''
          };
        }""",
        timeout=1500,
    )
    return _normalize_field_metadata([raw], exact_origin=exact_origin)[0]


def run_inventory(repo_root: Path) -> dict[str, object]:
    pilot = load_pilot(repo_root / "config" / "workday_pilots.json")
    policy = AuthPolicy.from_file(repo_root / "config" / "auth_policy.json")
    source_report = _load_inventory_precondition(
        repo_root / "runtime" / SOURCE_REPORT_NAME,
        exact_origin=pilot.exact_origin,
        job_requisition_id=pilot.job_requisition_id,
    )

    database = WorkflowDatabase(repo_root / "runtime" / "ats_automation.db")
    database.initialize()
    account = database.get_account(ACCOUNT_KEY)
    if account is None:
        raise FieldMetadataInventoryGateError("account_metadata_missing")
    if account.exact_origin != pilot.exact_origin:
        raise FieldMetadataInventoryGateError("account_origin_changed")
    if account.state is not AccountState.AUTHENTICATED:
        raise FieldMetadataInventoryGateError("account_not_authenticated")

    injector = OnePasswordCliInjector(
        allowed_alias_prefix=policy.credential_alias_prefix,
        service_account_env=policy.service_account_env,
    )
    lookup = injector.find_login_for_origin(pilot.exact_origin)
    if lookup.status is not CredentialLookupStatus.FOUND:
        raise FieldMetadataInventoryGateError("exact_origin_credential_not_found")

    checks: dict[str, str] = {
        "authenticated_inventory_precondition": "PASS",
        "database_account_authenticated": "PASS",
        "onepassword_exact_origin_found": "PASS",
    }
    report_path = repo_root / "runtime" / REPORT_NAME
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
        "field_metadata": [],
        "field_values_read": False,
        "credential_secret_read_locally": False,
        "credential_secret_returned": False,
        "personal_data_entered": False,
        "resume_uploaded": False,
        "application_submitted": False,
        "checks": checks,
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
        while True:
            assert_exact_origin(page.url, pilot.exact_origin)
            if _challenge_present(page):
                if challenge_deadline is None:
                    challenge_deadline = time.monotonic() + CHALLENGE_WAIT_SECONDS
                    print("HIGH PRIORITY: CAPTCHA detected. Solve it in the visible browser.")
                if time.monotonic() >= challenge_deadline:
                    raise FieldMetadataInventoryGateError("manual_captcha_timeout")
                time.sleep(1)
                continue
            if challenge_deadline is not None:
                challenge_deadline = None
                deadline = time.monotonic() + WAIT_SECONDS
                print("CAPTCHA cleared. Resuming field metadata inventory.")

            heading = application_main.get_by_role("heading", name="My Information", exact=True)
            if heading.count() == 1 and heading.is_visible():
                break
            body = application_main.inner_text(timeout=5000).casefold()
            if any(marker in body for marker in SIGN_IN_FAILURE_MARKERS):
                raise FieldMetadataInventoryGateError("sign_in_rejected")
            if time.monotonic() >= deadline:
                raise FieldMetadataInventoryGateError("my_information_stage_not_observed")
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
        _require(len(continue_controls) == 1, "single_intermediate_continue_control", checks)
        _require(
            _visible_count(
                application_main.get_by_role(
                    "button", name=re.compile(r"^(Submit|Soumettre)$", re.IGNORECASE)
                )
            )
            == 0,
            "no_final_submit_on_my_information",
            checks,
        )

        inventory = _safe_field_inventory(application_main)
        metadata = _safe_field_metadata(application_main, exact_origin=pilot.exact_origin)
        previous_total = sum(int(value) for value in source_report["field_inventory"].values())
        _require(sum(inventory.values()) == previous_total, "field_count_stable", checks)
        _require(len(metadata) == previous_total, "metadata_covers_every_field", checks)

        report["workflow_stage"] = "my_information"
        report["field_inventory"] = inventory
        report["field_metadata"] = metadata
        report["status"] = "PASS"
        return report
    except Exception as exc:
        report["failure_category"] = (
            str(exc)
            if isinstance(exc, FieldMetadataInventoryGateError)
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
    print("Phase 5 Workday CDPQ safe field metadata inventory")
    print("============================================================")
    print("This Gate reads field labels, types and required flags only.")
    print("It never reads field values, enters personal data, uploads a resume, or submits.")
    print("")
    approval = input(f"Type {APPROVAL_PHRASE} to continue: ").strip()
    if approval != APPROVAL_PHRASE:
        print("CANCELLED: The exact field-metadata approval was not provided.")
        print("No Workday sign-in or application action occurred.")
        return 2
    try:
        report = run_inventory(repo_root)
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__}")
        if isinstance(exc, FieldMetadataInventoryGateError):
            print(f"Failure category: {exc}")
        print("No field value was read and no application was submitted.")
        return 1

    print("")
    print("SUCCESS: CDPQ Workday field metadata inventory completed.")
    print(f"Workflow stage: {report['workflow_stage']}")
    print(f"Safe field definitions inventoried: {len(report['field_metadata'])}")
    print("Field values read: no")
    print("Personal data entered: no")
    print("Resume uploaded: no")
    print("Application submitted: no")
    print(f"Safe report: {repo_root / 'runtime' / REPORT_NAME}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
