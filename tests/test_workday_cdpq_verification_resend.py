from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.phase5_workday_cdpq_verification_resend import (
    ResendGateError,
    _assert_no_previous_attempt,
    _load_resolution,
    classify_sign_in_text,
)


ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"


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
