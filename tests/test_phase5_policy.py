from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ats_automation.auth import AuthPolicy, UsernamePolicy
from ats_automation.browser import BrowserPolicy, classify_challenge_signals


class UsernamePolicyTests(unittest.TestCase):
    def test_approved_username_sequence_stops_after_three_underscores(self) -> None:
        self.assertEqual(
            UsernamePolicy().candidates(),
            ("yannebrou", "yannebrou_", "yannebrou__", "yannebrou___"),
        )

    def test_more_than_three_fallbacks_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            UsernamePolicy(fallback_attempts=4).candidates()

    def test_auth_policy_exposes_the_same_approved_sequence(self) -> None:
        policy = AuthPolicy(
            credential_alias_prefix="op://Job Applications/",
            service_account_env="OP_SERVICE_ACCOUNT_TOKEN",
            mailbox_account="yann.brou222@outlook.com",
            graph_client_id_env="ATS_GRAPH_CLIENT_ID",
            graph_authority="https://login.microsoftonline.com/consumers",
            graph_scopes=("Mail.Read",),
            verification_lookback_minutes=15,
            verification_ttl_minutes=15,
            action_approval_ttl_minutes=30,
        )
        self.assertEqual(policy.username_policy().candidates()[-1], "yannebrou___")


class ChallengePolicyTests(unittest.TestCase):
    def test_captcha_has_priority_over_login_fields(self) -> None:
        result = classify_challenge_signals(
            captcha_visible=True,
            password_visible=True,
            one_time_code_visible=False,
            page_text="",
        )
        self.assertEqual(result, "captcha")

    def test_french_human_verification_text_is_detected(self) -> None:
        result = classify_challenge_signals(
            captcha_visible=False,
            password_visible=False,
            one_time_code_visible=False,
            page_text="Confirmez que vous êtes humain",
        )
        self.assertEqual(result, "captcha")


class BrowserPolicyTests(unittest.TestCase):
    def test_phase5_seleniumbase_settings_are_loaded(self) -> None:
        payload = {
            "user_data_dir": "runtime/browser-profile",
            "allowed_origins": ["https://boards.greenhouse.io"],
            "allowed_host_suffixes": ["greenhouse.io"],
            "runtime_engine": "seleniumbase_playwright",
            "headed_by_default": True,
            "manual_captcha_timeout_seconds": 1200,
            "captcha_poll_interval_seconds": 2,
            "notify_on_captcha": True,
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "policy.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            policy = BrowserPolicy.from_file(path)
        self.assertEqual(policy.runtime_engine, "seleniumbase_playwright")
        self.assertTrue(policy.headed_by_default)
        self.assertEqual(policy.manual_captcha_timeout_seconds, 1200)


if __name__ == "__main__":
    unittest.main()
