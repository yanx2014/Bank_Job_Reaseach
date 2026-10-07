from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.phase5_workday_cdpq_authenticated_inventory import (
    AuthenticatedInventoryGateError,
    _load_verified_precondition,
    _safe_field_inventory,
    _validate_authenticated_progress,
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


class _FakeMain:
    def __init__(self) -> None:
        self._selectors = {
            (
                'input:not([type="hidden"]):not([type="file"]):'
                'not([type="checkbox"]):not([type="radio"]):'
                'not([type="submit"]):not([type="button"])'
            ): [True, False, True],
            "textarea": [True],
            "select": [False],
            'input[type="file"]': [True],
        }
        self._roles = {
            "combobox": [True],
            "checkbox": [True, True],
            "radio": [],
        }

    def locator(self, selector: str) -> _FakeLocator:
        return _FakeLocator(self._selectors.get(selector, []))

    def get_by_role(self, role: str) -> _FakeLocator:
        return _FakeLocator(self._roles.get(role, []))


class WorkdayCdpqAuthenticatedInventoryTests(unittest.TestCase):
    def test_authenticated_progress_accepts_hidden_completed_account_stage(self):
        checks: dict[str, str] = {}

        layout = _validate_authenticated_progress(
            "My Information My Experience Application Questions Review",
            checks,
        )

        self.assertEqual(layout, "application_only")
        self.assertEqual(checks["authenticated_progress_layout"], "PASS")
        self.assertNotIn("progress_create_account_sign_in", checks)

    def test_authenticated_progress_still_requires_every_application_stage(self):
        with self.assertRaisesRegex(
            AuthenticatedInventoryGateError,
            "progress_application_questions",
        ):
            _validate_authenticated_progress(
                "My Information My Experience Review",
                {},
            )

    def test_requires_exact_reconciled_authenticated_report(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "resend.json"
            path.write_text(
                json.dumps(
                    {
                        "status": "PASS",
                        "resolution": "already_verified",
                        "exact_origin": ORIGIN,
                        "job_requisition_id": "R04871",
                        "account_state_reconciled": True,
                        "account_state": "authenticated",
                        "resend_attempted": False,
                        "application_submitted": False,
                    }
                ),
                encoding="utf-8",
            )

            payload = _load_verified_precondition(
                path,
                exact_origin=ORIGIN,
                job_requisition_id="R04871",
            )
            self.assertEqual(payload["account_state"], "authenticated")

            payload["account_state"] = "secure_handoff"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(
                AuthenticatedInventoryGateError,
                "verified_reconciliation_precondition_failed",
            ):
                _load_verified_precondition(
                    path,
                    exact_origin=ORIGIN,
                    job_requisition_id="R04871",
                )

    def test_inventory_returns_counts_only_and_ignores_hidden_controls(self):
        inventory = _safe_field_inventory(_FakeMain())

        self.assertEqual(
            inventory,
            {
                "text_inputs": 2,
                "textareas": 1,
                "native_selects": 0,
                "comboboxes": 1,
                "checkboxes": 2,
                "radio_buttons": 0,
                "file_uploads": 1,
            },
        )
        self.assertNotIn("value", json.dumps(inventory).casefold())
        self.assertNotIn("password", json.dumps(inventory).casefold())


if __name__ == "__main__":
    unittest.main()
