from __future__ import annotations

import unittest

from ats_automation.security import SecretDetectedError, assert_no_secrets, redact


class SecurityTests(unittest.TestCase):
    def test_password_field_is_rejected_recursively(self) -> None:
        with self.assertRaises(SecretDetectedError):
            assert_no_secrets({"account": {"password": "not-stored"}})

    def test_verification_status_is_allowed(self) -> None:
        assert_no_secrets(
            {"verification_status": "completed", "credential_alias": "op://vault/item"}
        )

    def test_bearer_value_is_rejected(self) -> None:
        with self.assertRaises(SecretDetectedError):
            assert_no_secrets({"notes": "Bearer " + ("x" * 26)})

    def test_redaction_preserves_safe_metadata(self) -> None:
        self.assertEqual(
            redact({"employer": "Example", "otp": "123456"}),
            {"employer": "Example", "otp": "[REDACTED]"},
        )


if __name__ == "__main__":
    unittest.main()
