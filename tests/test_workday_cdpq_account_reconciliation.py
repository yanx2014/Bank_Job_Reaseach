from __future__ import annotations

import json
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path

from ats_automation.auth import AccountExistenceStatus, CredentialLookupStatus
from scripts.phase5_workday_cdpq_account_reconciliation import (
    classify_reconciliation,
    load_ambiguous_attempt,
)


ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"


class WorkdayCdpqAccountReconciliationTests(unittest.TestCase):
    def test_loads_only_a_locked_ambiguous_safe_report(self) -> None:
        payload = {
            "status": "FAIL",
            "resolution": "ambiguous",
            "exact_origin": ORIGIN,
            "account_created": False,
            "application_submitted": False,
            "credential_secret_returned": False,
            "checked_at_utc": "2026-09-30T09:48:52+00:00",
            "checks": {"ambiguous_result_locked": "PASS"},
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            loaded, checked_at = load_ambiguous_attempt(path, ORIGIN)

        self.assertEqual(loaded["resolution"], "ambiguous")
        self.assertEqual(checked_at.tzinfo, UTC)

    def test_rejects_a_report_that_did_not_lock_the_account(self) -> None:
        payload = {
            "status": "FAIL",
            "resolution": "ambiguous",
            "exact_origin": ORIGIN,
            "account_created": False,
            "application_submitted": False,
            "credential_secret_returned": False,
            "checked_at_utc": datetime.now(UTC).isoformat(),
            "checks": {},
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "not locked"):
                load_ambiguous_attempt(path, ORIGIN)

    def test_authenticated_email_and_one_provisional_item_are_reconcilable(self) -> None:
        self.assertEqual(
            classify_reconciliation(
                provisional_count=1,
                exact_origin_status=CredentialLookupStatus.NOT_FOUND,
                email_status=AccountExistenceStatus.EXISTING_ACCOUNT,
            ),
            "account_created_with_provisional_credential",
        )

    def test_absent_email_evidence_keeps_the_attempt_unresolved(self) -> None:
        self.assertEqual(
            classify_reconciliation(
                provisional_count=1,
                exact_origin_status=CredentialLookupStatus.NOT_FOUND,
                email_status=AccountExistenceStatus.NOT_PROVEN,
            ),
            "no_email_evidence_with_provisional_credential",
        )

    def test_duplicate_metadata_fails_closed(self) -> None:
        self.assertEqual(
            classify_reconciliation(
                provisional_count=2,
                exact_origin_status=CredentialLookupStatus.NOT_FOUND,
                email_status=AccountExistenceStatus.EXISTING_ACCOUNT,
            ),
            "credential_metadata_ambiguous",
        )


if __name__ == "__main__":
    unittest.main()
