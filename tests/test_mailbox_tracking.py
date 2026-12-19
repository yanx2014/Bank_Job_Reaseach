import copy
import unittest
from pathlib import Path

from scripts.mailbox_tracking import digest, identifier, process
from scripts.mailbox_tracking import load_json, POLICY, ROOT


NOW = "2026-12-19T12:00:00Z"


class MailboxTrackingTests(unittest.TestCase):
    def setUp(self):
        self.policy = load_json(ROOT / POLICY)
        self.record = {
            "tracking_id": identifier("Example", "Junior AI Engineer"),
            "company": "Example", "role": "Junior AI Engineer", "status": "awaiting_response",
            "events": [], "thread_hashes": [], "interview_keys": [],
            "submitted_at": "2026-11-01T12:00:00Z", "last_event_at": "2026-11-01T12:00:00Z"
        }
        self.ledger = {"records": [self.record], "review_queue": [], "processed": [], "cursors": {}}

    def event(self, kind, message="1", **changes):
        return dict({"provider": "outlook", "message_sha256": digest("outlook:" + message),
                     "at": "2026-12-18T12:00:00Z", "type": kind, "verified_sender": True,
                     "classification": "confirmed", "company": "Example", "role": "Junior AI Engineer"}, **changes)

    def run_events(self, *events, scans=None):
        return process(self.ledger, {"observed_at": NOW, "observations": list(events), "scans": scans or []}, self.policy)

    def test_exact_rejection_and_replay(self):
        event = self.event("rejection")
        self.assertEqual(self.run_events(event)["changes"][0]["to"], "rejected")
        self.assertEqual(self.run_events(event)["duplicates"], 1)
        self.assertEqual(len(self.record["events"]), 1)

    def test_role_unspecified_never_rejects(self):
        result = self.run_events(self.event("rejection", role=""))
        self.assertEqual(result["review"][0]["reason"], "role_unspecified")
        self.assertEqual(self.record["status"], "awaiting_response")

    def test_confirmed_new_email_application_creates_provisional_identity(self):
        self.run_events(self.event("submission_acknowledgment", role="Software Engineer"))
        self.assertEqual(len(self.ledger["records"]), 2)
        self.assertEqual(self.ledger["records"][1]["status"], "awaiting_response")
        self.assertEqual(self.ledger["records"][1]["canonical_intake_status"], "needs_verified_public_vacancy_url")

    def test_terminal_conflict_requires_review(self):
        self.run_events(self.event("rejection"))
        result = self.run_events(self.event("interview", message="2"))
        self.assertEqual(result["review"][0]["reason"], "terminal_conflict")
        self.assertEqual(self.record["status"], "rejected")

    def test_closed_position_is_separate_from_rejection(self):
        self.run_events(self.event("position_closed"))
        self.assertEqual(self.record["status"], "position_closed_without_review")

    def test_incomplete_mail_scan_does_not_mark_no_response(self):
        scan = {"provider": "outlook", "from_utc": "2026-12-16T12:00:00Z", "to_utc": NOW, "complete": True}
        self.run_events(scans=[scan, dict(scan, provider="gmail", complete=False)])
        self.assertEqual(self.record["status"], "awaiting_response")
        self.run_events(scans=[dict(scan, provider="gmail")])
        self.assertEqual(self.record["status"], "no_response")
        self.run_events(self.event("assessment", message="new"))
        self.assertEqual(self.record["status"], "assessment")

    def test_repeat_interview_date_does_not_increment_count(self):
        self.run_events(self.event("interview", interview_at="2026-12-22T14:00:00Z"),
                        self.event("interview", message="2", interview_at="2026-12-22T14:00:00Z"))
        self.assertEqual(self.record["interview_count"], 1)

    def test_reject_raw_message_content(self):
        with self.assertRaisesRegex(ValueError, "unsupported_observation_fields"):
            self.run_events(self.event("rejection", body="message body"))


if __name__ == "__main__":
    unittest.main()
