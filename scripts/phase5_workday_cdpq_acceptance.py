from __future__ import annotations

import json
import os
import re
import sys
import time
import unicodedata
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from ats_automation.browser.playwright_runtime import PlaywrightRuntime


EXPECTED_ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"
EXPECTED_REQUISITION = "R04871"
EXPECTED_TITLE = "Analyste, Infrastructures - Private Equity"
APPROVED_PUBLIC_TITLE_ALIASES = (
    EXPECTED_TITLE,
    "Analyst, Private Equity Infrastructure",
    "Analyste, Infrastructures - Private Equity- FR",
)
EXPECTED_ENTRY_MODES = (
    "Autofill with Resume",
    "Apply Manually",
    "Use My Last Application",
)
EXPECTED_STAGES = (
    "Create Account/Sign In",
    "My Information",
    "My Experience",
    "Application Questions",
    "Review",
)


@dataclass(frozen=True, slots=True)
class Pilot:
    employer: str
    exact_origin: str
    job_path: str
    job_requisition_id: str
    job_title: str
    approved_entry_mode: str
    workflow_stages: tuple[str, ...]

    @property
    def url(self) -> str:
        return f"{self.exact_origin}{self.job_path}?source=LinkedIn"


def load_pilot(path: str | Path) -> Pilot:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    pilots = payload.get("pilots", [])
    matches = [
        item
        for item in pilots
        if item.get("job_requisition_id") == EXPECTED_REQUISITION
        and item.get("exact_origin") == EXPECTED_ORIGIN
    ]
    if len(matches) != 1:
        raise ValueError("the CDPQ R04871 pilot configuration must be unique")
    item = matches[0]
    pilot = Pilot(
        employer=str(item["employer"]),
        exact_origin=str(item["exact_origin"]),
        job_path=str(item["job_path"]),
        job_requisition_id=str(item["job_requisition_id"]),
        job_title=str(item["job_title"]),
        approved_entry_mode=str(item["approved_entry_mode"]),
        workflow_stages=tuple(str(stage) for stage in item["workflow_stages"]),
    )
    if pilot.employer != "La Caisse":
        raise ValueError("the CDPQ pilot employer does not match the approved offer")
    if pilot.job_title != EXPECTED_TITLE:
        raise ValueError("the CDPQ pilot title does not match the approved offer")
    if pilot.approved_entry_mode != "Apply Manually":
        raise ValueError("the CDPQ pilot must use Apply Manually")
    if pilot.workflow_stages != (
        "account",
        "my_information",
        "my_experience",
        "application_questions",
        "review",
    ):
        raise ValueError("the CDPQ pilot must declare the observed five-stage flow")
    assert_exact_origin(pilot.url, pilot.exact_origin)
    return pilot


def assert_exact_origin(url: str, expected_origin: str) -> None:
    parsed = urlsplit(url)
    actual_origin = f"{parsed.scheme}://{parsed.netloc}"
    if actual_origin != expected_origin:
        raise ValueError("the live browser left the approved CDPQ origin")


def _normalize_public_title(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", value)
    normalized = normalized.translate(
        str.maketrans({"–": "-", "—": "-", "‑": "-", "−": "-"})
    )
    normalized = re.sub(r"\s*-\s*", " - ", normalized)
    return re.sub(r"\s+", " ", normalized).strip().casefold()


def approved_public_job_title_present(
    headings: list[str], page_title: str, body_text: str
) -> bool:
    approved = {
        _normalize_public_title(title) for title in APPROVED_PUBLIC_TITLE_ALIASES
    }
    observed_headings = {
        _normalize_public_title(heading) for heading in headings if heading.strip()
    }
    if approved.intersection(observed_headings):
        return True
    searchable_text = _normalize_public_title(f"{page_title}\n{body_text}")
    return any(title in searchable_text for title in approved)


def wait_for_public_job_identity(
    page: Any, *, timeout_ms: int = 20000
) -> tuple[bool, list[str], str, str]:
    deadline = time.monotonic() + (timeout_ms / 1000)
    headings: list[str] = []
    page_title = ""
    body_text = ""
    while True:
        page_title = page.title()
        headings = page.get_by_role("heading").all_inner_texts()
        body_text = page.locator("body").inner_text()
        if approved_public_job_title_present(headings, page_title, body_text):
            return True, headings, page_title, body_text
        remaining_ms = int((deadline - time.monotonic()) * 1000)
        if remaining_ms <= 0:
            return False, headings, page_title, body_text
        page.wait_for_timeout(min(500, remaining_ms))


def _safe_public_heading_summary(headings: list[str]) -> list[str]:
    return [re.sub(r"\s+", " ", heading).strip()[:160] for heading in headings[:8]]


def _visible(locator: Any) -> bool:
    try:
        return locator.count() > 0 and locator.first.is_visible()
    except Exception:
        return False


def _require(condition: bool, code: str, checks: dict[str, str]) -> None:
    checks[code] = "PASS" if condition else "FAIL"
    if not condition:
        raise RuntimeError(f"acceptance check failed: {code}")


def run_acceptance(repo_root: Path) -> dict[str, object]:
    pilot = load_pilot(repo_root / "config" / "workday_pilots.json")
    profile = repo_root / "runtime" / "workday-cdpq-acceptance-profile"
    report_path = repo_root / "runtime" / "phase5_workday_cdpq_acceptance.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    checks: dict[str, str] = {}
    runtime = PlaywrightRuntime.launch(
        user_data_dir=profile,
        headless=False,
        timeout_ms=30000,
    )
    status = "FAIL"
    failure = ""
    try:
        page = runtime.active_native_page()
        page.goto(pilot.url, wait_until="domcontentloaded")
        assert_exact_origin(page.url, pilot.exact_origin)
        checks["exact_cdpq_origin"] = "PASS"

        title_ok, headings, page_title, body_text = wait_for_public_job_identity(page)
        checks["job_title"] = "PASS" if title_ok else "FAIL"
        if not title_ok:
            safe_headings = _safe_public_heading_summary(headings)
            has_requisition = pilot.job_requisition_id in body_text
            raise RuntimeError(
                "acceptance check failed: job_title; "
                f"public_page_title={page_title[:160]!r}; "
                f"public_headings={safe_headings!r}; "
                f"body_has_requisition={has_requisition}"
            )
        _require(
            pilot.job_requisition_id in body_text,
            "job_requisition_id",
            checks,
        )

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

        dialog.get_by_role(
            "button", name=pilot.approved_entry_mode, exact=True
        ).click()
        page.get_by_role("heading", name="Create Account", exact=True).wait_for(
            state="visible"
        )
        assert_exact_origin(page.url, pilot.exact_origin)
        checks["manual_entry_stayed_on_origin"] = "PASS"

        body_text = page.locator("body").inner_text()
        for label in EXPECTED_STAGES:
            _require(label in body_text, f"stage_{label.casefold().replace(' ', '_')}", checks)

        _require(
            page.get_by_role("textbox", name="Email Address", exact=True).count() == 1,
            "email_field_present",
            checks,
        )
        _require(
            page.locator('input[type="password"]').count() == 2,
            "password_fields_present",
            checks,
        )
        _require(
            page.get_by_role(
                "checkbox",
                name="Yes, I have read and consent to the terms and conditions",
                exact=True,
            ).count()
            == 1,
            "consent_control_present",
            checks,
        )
        _require(
            page.get_by_role("button", name="Create Account", exact=True).count() >= 1,
            "create_account_control_present",
            checks,
        )
        _require(
            all(
                page.locator('input[type="password"]').nth(index).input_value() == ""
                for index in range(page.locator('input[type="password"]').count())
            ),
            "password_fields_untouched",
            checks,
        )
        _require(
            page.get_by_role("textbox", name="Email Address", exact=True).input_value()
            == "",
            "email_field_untouched",
            checks,
        )
        _require(
            not page.get_by_role(
                "checkbox",
                name="Yes, I have read and consent to the terms and conditions",
                exact=True,
            ).is_checked(),
            "consent_untouched",
            checks,
        )

        status = "PASS"
        hold_seconds = max(0, min(int(os.environ.get("ATS_ACCEPTANCE_HOLD_SECONDS", "5")), 30))
        time.sleep(hold_seconds)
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
            "checks": checks,
            "failure": failure,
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
    print("Phase 5 Workday CDPQ controlled acceptance")
    print("============================================================")
    print("No account will be created and no application will be submitted.")
    print("")
    try:
        report = run_acceptance(repo_root)
    except Exception as exc:
        print(f"FAILED: {exc}")
        print("The browser was closed safely.")
        return 1
    print("SUCCESS: Workday CDPQ public flow passed the controlled checks.")
    print(f"Checks passed: {len(report['checks'])}")
    print("Account created: no")
    print("Application submitted: no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
