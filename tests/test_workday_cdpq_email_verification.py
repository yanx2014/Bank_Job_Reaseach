from __future__ import annotations

import json
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path

try:
    from scripts.phase5_workday_cdpq_email_verification import (
        VerificationGateError,
        WorkdayVerificationMessageReader,
        _verification_search_start,
    )
except ImportError:
    from phase5_workday_cdpq_email_verification import (
        VerificationGateError,
        WorkdayVerificationMessageReader,
        _verification_search_start,
    )


ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"


class FakeTokenProvider:
    def __init__(self) -> None:
        self.calls = 0

    def acquire_token(self) -> str:
        self.calls += 1
        return "test-only-access-token"


class FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return None

    def read(self) -> bytes:
        return json.dumps(self._payload).encode()


def message(
    message_id: str = "verification-1",
    *,
    sender: str = "no-reply@myworkday.com",
    subject: str = "Verify your Workday email address",
    auth: str = "dmarc=pass",
):
    return {
        "id": message_id,
        "subject": subject,
        "receivedDateTime": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "from": {"emailAddress": {"address": sender}},
        "internetMessageHeaders": [
            {"name": "Authentication-Results", "value": auth}
        ],
    }


class WorkdayVerificationMessageReaderTests(unittest.TestCase):
    def reader(self, messages, body):
        token_provider = FakeTokenProvider()

        def opener(request, **kwargs):
            del kwargs
            url = request.full_url
            if "/me/messages?" in url:
                return FakeResponse({"value": messages})
            return FakeResponse({"id": "verification-1", "body": {"content": body}})

        return WorkdayVerificationMessageReader(token_provider, opener=opener), token_provider

    def test_selects_one_authenticated_message_and_one_allowlisted_link(self):
        secret_link = ORIGIN + "/verify?token=test-only-secret"
        reader, token_provider = self.reader(
            [message()], f"Use <a href='{secret_link}'>Verify</a>"
        )
        link, evidence_hash, sender_domain = reader.find_link(
            requested_after=datetime.now(UTC) - timedelta(minutes=2),
            exact_origin=ORIGIN,
        )
        self.assertEqual(link, secret_link)
        self.assertEqual(sender_domain, "myworkday.com")
        self.assertEqual(len(evidence_hash), 64)
        self.assertNotIn("test-only-secret", evidence_hash)
        self.assertEqual(token_provider.calls, 1)

    def test_explicit_authorization_is_reused_by_all_graph_requests(self):
        secret_link = ORIGIN + "/verify?token=test-only-secret"
        reader, token_provider = self.reader(
            [message()], f"Use <a href='{secret_link}'>Verify</a>"
        )
        reader.authorize()
        reader.find_link(
            requested_after=datetime.now(UTC) - timedelta(minutes=2),
            exact_origin=ORIGIN,
        )
        self.assertEqual(token_provider.calls, 1)

    def test_scans_all_mailbox_folders_and_reports_only_safe_counts(self):
        seen_urls = []
        token_provider = FakeTokenProvider()

        def opener(request, **kwargs):
            del kwargs
            seen_urls.append(request.full_url)
            if "/me/messages?" in request.full_url:
                return FakeResponse(
                    {
                        "value": [
                            message(),
                            message(
                                "wrong-sender",
                                sender="someone@example.com",
                                subject="Unrelated",
                            ),
                        ]
                    }
                )
            return FakeResponse(
                {
                    "id": "verification-1",
                    "body": {
                        "content": ORIGIN + "/verify?token=test-only-secret"
                    },
                }
            )

        reader = WorkdayVerificationMessageReader(token_provider, opener=opener)
        reader.find_link(
            requested_after=datetime.now(UTC) - timedelta(minutes=2),
            exact_origin=ORIGIN,
        )

        self.assertTrue(any("/me/messages?" in url for url in seen_urls))
        self.assertFalse(any("/mailFolders/inbox/" in url for url in seen_urls))
        self.assertEqual(
            reader.safe_scan_summary(),
            {
                "messages_checked": 2,
                "allowed_sender": 1,
                "authenticated_sender": 1,
                "within_time_window": 1,
                "subject_match": 1,
            },
        )

    def test_successful_resend_report_narrows_the_message_window(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            observed = datetime.now(UTC).replace(microsecond=0)
            runtime = root / "runtime"
            runtime.mkdir()
            (runtime / "phase5_workday_cdpq_verification_resend.json").write_text(
                json.dumps(
                    {
                        "status": "PASS",
                        "resolution": "verification_email_resent",
                        "request_observed_at_utc": observed.isoformat(),
                    }
                ),
                encoding="utf-8",
            )
            selected, used = _verification_search_start(
                root, observed - timedelta(days=1)
            )
            self.assertTrue(used)
            self.assertEqual(selected, observed - timedelta(minutes=2))

    def test_rejects_unauthenticated_message(self):
        reader, _ = self.reader(
            [message(auth="dmarc=fail; spf=pass; dkim=fail")],
            ORIGIN + "/verify?token=test",
        )
        with self.assertRaisesRegex(VerificationGateError, "pending"):
            reader.find_link(
                requested_after=datetime.now(UTC) - timedelta(minutes=2),
                exact_origin=ORIGIN,
            )

    def test_rejects_wrong_sender_domain(self):
        reader, _ = self.reader(
            [message(sender="no-reply@evil.example")],
            ORIGIN + "/verify?token=test",
        )
        with self.assertRaisesRegex(VerificationGateError, "pending"):
            reader.find_link(
                requested_after=datetime.now(UTC) - timedelta(minutes=2),
                exact_origin=ORIGIN,
            )

    def test_rejects_multiple_matching_messages(self):
        reader, _ = self.reader(
            [message("verification-1"), message("verification-2")],
            ORIGIN + "/verify?token=test",
        )
        with self.assertRaisesRegex(VerificationGateError, "ambiguous"):
            reader.find_link(
                requested_after=datetime.now(UTC) - timedelta(minutes=2),
                exact_origin=ORIGIN,
            )

    def test_rejects_non_workday_verification_link(self):
        reader, _ = self.reader(
            [message()],
            "https://evil.example/verify?token=test-only-secret",
        )
        with self.assertRaisesRegex(VerificationGateError, "missing"):
            reader.find_link(
                requested_after=datetime.now(UTC) - timedelta(minutes=2),
                exact_origin=ORIGIN,
            )

    def test_link_allowlist_accepts_workday_hosts_only(self):
        self.assertTrue(
            WorkdayVerificationMessageReader._link_allowed(
                "https://wd5.myworkday.com/verify?token=x", ORIGIN
            )
        )
        self.assertFalse(
            WorkdayVerificationMessageReader._link_allowed(
                "https://myworkday.com.evil.example/verify?token=x", ORIGIN
            )
        )


if __name__ == "__main__":
    unittest.main()
