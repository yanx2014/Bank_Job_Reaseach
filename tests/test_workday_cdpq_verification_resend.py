from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ats_automation.database import WorkflowDatabase
from ats_automation.enums import AccountState, ApplicationState
from ats_automation.models import AccountMetadata, JobOffer
from scripts.phase5_workday_cdpq_verification_resend import (
    ACCOUNT_KEY,
    JOB_KEY,
    ResendGateError,
    _assert_no_previous_attempt,
    _load_completed_already_verified,
    _load_resolution,
    _reconcile_already_verified,
    _unique_interactive,
    classify_sign_in_text,
)


ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"


class _FakeCandidate:
    def __init__(self, visible: bool) -> None:
        self._visible = visible

    def is_visible(self) -> bool:
        return self._visible


class _FakeLocator:
    def __init__(self, visibility: list[bool]) -> None:
        self._candidates = [_FakeCandidate(value) for value in visibility]

    def count(self) -> int:
        return len(self._candidates)

    def nth(self, index: int) -> _FakeCandidate:
        return self._candidates[index]


class _FakeScope:
    def __init__(self, controls: dict[tuple[str, str], list[bool]]) -> None:
        self._controls = controls

    def get_by_role(self, role: str, *, name: str, exact: bool):
        assert exact is True
        return _FakeLocator(self._controls.get((role, name), []))


class WorkdayCdpqVerificationResendTests(unittest.TestCase):
    def test_classifies_confirmed_email_send_without_reading_verification_material(self):
        self.assertEqual(
            classify_sign_in_text("A verification email has been sent. Check your email."),
            "verification_email_sent",
        )
        self.assertEqual(
            classify_sign_in_text("Verify your email address to continue."),
            "verification_required",
        )
        self.assertEqual(classify_sign_in_text("My Information"), "")

    def test_resolution_precondition_requires_exact_successful_account_creation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "resolution.json"
            path.write_text(
                json.dumps(
                    {
                        "status": "PASS",
                        "resolution": "verification_required",
                        "exact_origin": ORIGIN,
                        "account_created": True,
                        "verification_required": True,
                        "application_submitted": False,
                    }
                ),
                encoding="utf-8",
            )
            _load_resolution(path, ORIGIN)

            payload = json.loads(path.read_text(encoding="utf-8"))
            payload["exact_origin"] = "https://evil.example"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(
                ResendGateError, "account_resolution_precondition_failed"
            ):
                _load_resolution(path, ORIGIN)

    def test_unique_interactive_ignores_hidden_duplicate_controls(self):
        application_main = _FakeScope(
            {
                ("button", "Sign In"): [False, True],
            }
        )

        selected = _unique_interactive(
            application_main,
            ("Sign In", "Se connecter"),
            missing_category="form_sign_in_missing",
            ambiguous_category="form_sign_in_ambiguous",
        )

        self.assertTrue(selected.is_visible())

    def test_unique_interactive_rejects_two_visible_controls_in_same_scope(self):
        application_main = _FakeScope(
            {
                ("button", "Sign In"): [True, True],
            }
        )

        with self.assertRaisesRegex(ResendGateError, "form_sign_in_ambiguous"):
            _unique_interactive(
                application_main,
                ("Sign In", "Se connecter"),
                missing_category="form_sign_in_missing",
                ambiguous_category="form_sign_in_ambiguous",
            )

    def test_already_verified_report_reconciles_secure_handoff_once(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report_path = root / "resend.json"
            report_path.write_text(
                json.dumps(
                    {
                        "status": "PASS",
                        "resolution": "already_verified",
                        "exact_origin": ORIGIN,
                        "job_requisition_id": "R04871",
                        "resend_attempted": False,
                        "application_submitted": False,
                    }
                ),
                encoding="utf-8",
            )
            report = _load_completed_already_verified(
                report_path,
                exact_origin=ORIGIN,
                job_requisition_id="R04871",
            )
            self.assertIsNotNone(report)

            database = WorkflowDatabase(root / "workflow.db")
            database.initialize()
            database.insert_job(
                JOB_KEY,
                JobOffer(
                    source="LinkedIn",
                    source_job_id="R04871",
                    employer="CDPQ",
                    title="Analyst",
                    country="France",
                    application_url=ORIGIN + "/job/R04871",
                    ats_platform="Workday",
                ),
                initial_state=ApplicationState.AUTH_PENDING,
            )
            database.upsert_account(
                ACCOUNT_KEY,
                AccountMetadata(
                    ats_platform="Workday",
                    exact_origin=ORIGIN,
                    employer="CDPQ",
                    account_identifier_hint="approved-outlook-account",
                    credential_alias="op://Job Applications/CDPQ Workday",
                    state=AccountState.SECURE_HANDOFF,
                ),
            )

            reconciled = _reconcile_already_verified(database, report)
            self.assertTrue(reconciled["account_state_reconciled"])
            self.assertEqual(reconciled["account_state"], "authenticated")
            self.assertEqual(
                database.get_account(ACCOUNT_KEY).state,
                AccountState.AUTHENTICATED,
            )
            event_count = len(
                [
                    event
                    for event in database.events_for(JOB_KEY)
                    if event["event_type"] == "verification_completed"
                ]
            )
            self.assertEqual(event_count, 1)

            _reconcile_already_verified(database, reconciled)
            repeated_event_count = len(
                [
                    event
                    for event in database.events_for(JOB_KEY)
                    if event["event_type"] == "verification_completed"
                ]
            )
            self.assertEqual(repeated_event_count, 1)

    def test_already_verified_report_must_match_exact_origin(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "resend.json"
            path.write_text(
                json.dumps(
                    {
                        "status": "PASS",
                        "resolution": "already_verified",
                        "exact_origin": "https://different.example",
                        "job_requisition_id": "R04871",
                        "resend_attempted": False,
                        "application_submitted": False,
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(
                ResendGateError, "completed_resend_report_invalid"
            ):
                _load_completed_already_verified(
                    path,
                    exact_origin=ORIGIN,
                    job_requisition_id="R04871",
                )

    def test_previous_attempt_blocks_every_automatic_retry(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "resend.json"
            _assert_no_previous_attempt(path)
            path.write_text(
                json.dumps(
                    {
                        "status": "FAIL",
                        "resend_attempted": True,
                        "failure_category": "resend_confirmation_not_observed",
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ResendGateError, "resend_already_attempted"):
                _assert_no_previous_attempt(path)


if __name__ == "__main__":
    unittest.main()
