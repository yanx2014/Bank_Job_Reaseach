from __future__ import annotations

import unittest

from scripts.phase5_workday_cdpq_account_resolution import (
    classify_account_result_text,
)


class WorkdayCdpqAccountResolutionTests(unittest.TestCase):
    def test_existing_account_requires_explicit_server_message(self) -> None:
        self.assertEqual(
            classify_account_result_text(
                "An account with this email address already exists. Sign in instead."
            ),
            "existing_account",
        )
        self.assertEqual(
            classify_account_result_text(
                "Already have an account? Sign In"
            ),
            "",
        )

    def test_verification_screen_is_classified_after_creation(self) -> None:
        self.assertEqual(
            classify_account_result_text(
                "Check your email to continue. Enter the verification code."
            ),
            "verification_required",
        )

    def test_unrelated_or_unknown_text_fails_closed(self) -> None:
        self.assertEqual(
            classify_account_result_text("Create Account Email Address Password"),
            "",
        )
        self.assertEqual(classify_account_result_text("Unexpected server response"), "")


if __name__ == "__main__":
    unittest.main()
