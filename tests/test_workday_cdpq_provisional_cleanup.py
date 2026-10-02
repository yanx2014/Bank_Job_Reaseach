from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from ats_automation.auth import CredentialLookupStatus
from ats_automation.database import WorkflowDatabase
from ats_automation.enums import AccountState, ApplicationState, AuthAction, EventType
from ats_automation.models import AccountMetadata, JobOffer
from scripts.phase5_workday_cdpq_provisional_cleanup import (
    ACCOUNT_KEY,
    CREDENTIAL_ALIAS,
    EXACT_ORIGIN,
    JOB_KEY,
    archive_one_provisional_credential,
    load_cleanup_precondition,
    prepare_retry_after_cleanup,
)


class FakeInjector:
    def __init__(self) -> None:
        self.counts = [1, 0]
        self.archived = False

    def readiness(self):
        return True, "ready"

    def count_login_items_by_alias(self, alias: str) -> int:
        if alias != CREDENTIAL_ALIAS:
            raise AssertionError(alias)
        return self.counts.pop(0)

    def find_login_for_origin(self, origin: str):
        if origin != EXACT_ORIGIN:
            raise AssertionError(origin)
        return SimpleNamespace(status=CredentialLookupStatus.NOT_FOUND)

    def discard_created_credential(self, *, credential_alias: str) -> None:
        if credential_alias != CREDENTIAL_ALIAS:
            raise AssertionError(credential_alias)
        self.archived = True


class WorkdayCdpqProvisionalCleanupTests(unittest.TestCase):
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
                "error_category": "SecureInputError",
            },
        )
        return database

    def test_archives_exactly_one_provisional_without_reading_it(self) -> None:
        injector = FakeInjector()
        archive_one_provisional_credential(injector)
        self.assertTrue(injector.archived)
        self.assertEqual(injector.counts, [])

    def test_reopens_only_the_reviewed_secure_input_failure(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database = self._database(directory)
            prepare_retry_after_cleanup(database)
            self.assertEqual(database.get_account(ACCOUNT_KEY).state, AccountState.LOOKUP)
            event = database.events_for(JOB_KEY)[-1]
            self.assertEqual(event["event_type"], EventType.ACCOUNT_METADATA_UPDATED.value)
            self.assertEqual(event["payload"]["prior_error_category"], "SecureInputError")
            self.assertFalse(event["payload"]["previous_approval_reused"])

    def test_precondition_requires_one_provisional_and_no_email_evidence(self) -> None:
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
                        "checked_at_utc": "2026-10-02T08:25:30+00:00",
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
                        "checked_at_utc": "2026-10-02T08:40:00+00:00",
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(RuntimeError, "does not authorize"):
                load_cleanup_precondition(root)


if __name__ == "__main__":
    unittest.main()
