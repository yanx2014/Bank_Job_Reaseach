from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ats_automation.auth import AuthPolicy


class AuthPolicyTests(unittest.TestCase):
    def test_phase5_identity_fields_are_loaded_from_policy_file(self) -> None:
        payload = {
            "credential_alias_prefix": "op://Job Applications/",
            "service_account_env": "OP_SERVICE_ACCOUNT_TOKEN",
            "mailbox_account": "mailbox@example.com",
            "candidate_email": "candidate@example.com",
            "username_base": "candidate_name",
            "username_fallback_suffix": "_",
            "username_fallback_attempts": 3,
            "password_generator": "1password",
            "graph_client_id_env": "ATS_GRAPH_CLIENT_ID",
            "graph_authority": "https://login.microsoftonline.com/consumers",
            "graph_scopes": ["Mail.Read"],
            "verification_lookback_minutes": 15,
            "verification_ttl_minutes": 15,
            "action_approval_ttl_minutes": 30,
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "auth_policy.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            policy = AuthPolicy.from_file(path)

        self.assertEqual(policy.candidate_email, "candidate@example.com")
        self.assertEqual(policy.username_base, "candidate_name")
        self.assertEqual(policy.username_fallback_suffix, "_")
        self.assertEqual(policy.username_fallback_attempts, 3)
        self.assertEqual(policy.password_generator, "1password")
        self.assertEqual(
            policy.username_policy().candidates(),
            (
                "candidate_name",
                "candidate_name_",
                "candidate_name__",
                "candidate_name___",
            ),
        )


if __name__ == "__main__":
    unittest.main()
