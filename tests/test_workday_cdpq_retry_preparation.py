from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ats_automation.database import WorkflowDatabase
from ats_automation.enums import AccountState, ApplicationState, AuthAction, EventType
from ats_automation.models import AccountMetadata, JobOffer
from scripts.phase5_workday_cdpq_retry_preparation import (
    ACCOUNT_KEY,
    CREDENTIAL_ALIAS,
    EXACT_ORIGIN,
    JOB_KEY,
    load_safe_report_chain,
    prepare_retry_state,
)


class WorkdayCdpqRetryPreparationTests(unittest.TestCase):
    def _database(self, directory: str) -> WorkflowDatabase:
        database = WorkflowDatabase(Path(directory) / "workflow.db")
        database.initialize()
        database.insert_job(
            JOB_KEY,
            JobOffer(
                source="LinkedIn",
                source_job_id="R04871",
                source_url=f"{EXACT_ORIGIN}/job/R04871",
                employer="La Caisse",
                title="Analyste",
                country="France",
                application_url=f"{EXACT_ORIGIN}/job/R04871",
                ats_platform="Workday",
                language="French",
            ),
            initial_state=ApplicationState.AUTH_PENDING,
        )
        database.upsert_account(
            ACCOUNT_KEY,
            AccountMetadata(
                ats_platform="Workday",
                exact_origin=EXACT_ORIGIN,
                employer="La Caisse",
                account_identifier_hint="candidate@example.test",
                credential_alias=CREDENTIAL_ALIAS,
                state=AccountState.LOOKUP,
            ),
        )
        approval_id = database.create_auth_action_approval(
            job_key=JOB_KEY,
            account_key=ACCOUNT_KEY,
            exact_origin=EXACT_ORIGIN,
            action=AuthAction.CREATE_ACCOUNT,
            expires_at="2999-01-01T00:00:00Z",
        )
        database.approve_auth_action(approval_id)
        database.consume_auth_action(
            approval_id=approval_id,
            job_key=JOB_KEY,
            account_key=ACCOUNT_KEY,
            exact_origin=EXACT_ORIGIN,
            action=AuthAction.CREATE_ACCOUNT,
        )
        database.update_account_state(ACCOUNT_KEY, AccountState.LOCKED_OR_MFA_REQUIRED)
        database.record_job_event(
            JOB_KEY,
            EventType.ACCOUNT_ACTION_AMBIGUOUS,
            {
                "account_key": ACCOUNT_KEY,
                "result": "manual_reconciliation_required",
                "error_category": "OnePasswordError",
            },
        )
        return database

    def test_unlocks_only_the_reviewed_onepassword_failure(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database = self._database(directory)
            prepare_retry_state(database)
            self.assertEqual(database.get_account(ACCOUNT_KEY).state, AccountState.LOOKUP)
            event = database.events_for(JOB_KEY)[-1]
            self.assertEqual(event["event_type"], EventType.ACCOUNT_METADATA_UPDATED.value)
            self.assertFalse(event["payload"]["previous_approval_reused"])
            self.assertTrue(event["payload"]["fresh_approval_required"])

    def test_rejects_an_unreviewed_error_category_without_unlocking(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database = self._database(directory)
            database.record_job_event(
                JOB_KEY,
                EventType.ACCOUNT_ACTION_AMBIGUOUS,
                {
                    "account_key": ACCOUNT_KEY,
                    "result": "manual_reconciliation_required",
                    "error_category": "RuntimeError",
                },
            )
            with self.assertRaisesRegex(RuntimeError, "reviewed 1Password failure"):
                prepare_retry_state(database)
            self.assertEqual(
                database.get_account(ACCOUNT_KEY).state,
                AccountState.LOCKED_OR_MFA_REQUIRED,
            )

    def test_report_chain_requires_successful_write_preflight(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            runtime = root / "runtime"
            runtime.mkdir()
            (runtime / "phase5_workday_cdpq_account_resolution.json").write_text(
                json.dumps(
                    {
                        "status": "FAIL",
                        "resolution": "ambiguous",
                        "exact_origin": EXACT_ORIGIN,
                        "account_created": False,
                        "application_submitted": False,
                        "credential_secret_returned": False,
                        "checked_at_utc": "2026-09-30T09:48:52+00:00",
                        "checks": {"ambiguous_result_locked": "PASS"},
                    }
                ),
                encoding="utf-8",
            )
            (runtime / "phase5_workday_cdpq_account_reconciliation.json").write_text(
                json.dumps(
                    {
                        "status": "PASS",
                        "exact_origin": EXACT_ORIGIN,
                        "outcome": "no_email_evidence_and_no_provisional_credential",
                        "provisional_login_count": 0,
                        "exact_origin_credential_status": "not_found",
                        "authenticated_email_status": "not_proven",
                        "credential_secret_read": False,
                        "mail_body_read": False,
                        "workday_mutation": False,
                        "onepassword_mutation": False,
                        "account_creation_retried": False,
                        "application_submitted": False,
                        "checked_at_utc": "2026-09-30T10:00:00+00:00",
                    }
                ),
                encoding="utf-8",
            )
            (runtime / "phase5_onepassword_write_preflight.json").write_text(
                json.dumps(
                    {
                        "status": "FAIL",
                        "result": "create_failed",
                        "vault": "Job Applications",
                        "credential_secret_read": False,
                        "generated_output_returned": False,
                        "workday_accessed": False,
                        "application_submitted": False,
                        "checked_at_utc": "2026-09-30T10:30:00+00:00",
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(RuntimeError, "did not pass safely"):
                load_safe_report_chain(root)


if __name__ == "__main__":
    unittest.main()
