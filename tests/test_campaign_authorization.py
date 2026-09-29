from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ats_automation.authorization import (
    CampaignAuthorizationError,
    CampaignAuthorizationService,
)
from ats_automation.database import WorkflowDatabase
from ats_automation.enums import (
    AccountState,
    ApplicationState,
    ApprovalStatus,
    AuthAction,
    CampaignAction,
    CampaignAuthorizationStatus,
)
from ats_automation.models import AccountMetadata, JobOffer
from ats_automation.mcp_facade import SafeMcpFacade


ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"
EMAIL = "yann.brou222@outlook.com"


class CampaignAuthorizationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.database = WorkflowDatabase(Path(self.directory.name) / "workflow.db")
        self.database.initialize()
        self.job_key = "linkedin:cdpq-r04871"
        self.account_key = "workday:cdpq"
        self.database.insert_job(
            self.job_key,
            JobOffer(
                source="LinkedIn",
                source_job_id="R04871",
                employer="CDPQ",
                title="Analyste, Infrastructures - Private Equity",
                country="France",
                application_url=ORIGIN + "/en-US/CDPQ/job/Paris/R04871",
                ats_platform="Workday",
            ),
            initial_state=ApplicationState.AUTH_PENDING,
        )
        self.database.upsert_account(
            self.account_key,
            AccountMetadata(
                ats_platform="Workday",
                exact_origin=ORIGIN,
                employer="CDPQ",
                account_identifier_hint=EMAIL,
                credential_alias="op://Job Applications/CDPQ Workday",
                state=AccountState.UNKNOWN,
            ),
        )
        self.service = CampaignAuthorizationService(self.database)

    def tearDown(self) -> None:
        self.directory.cleanup()

    def _request(self, *, actions: tuple[CampaignAction, ...] | None = None) -> str:
        return self.service.request(
            label="Validated autonomous job-application campaign",
            actions=actions
            or (
                CampaignAction.CREATE_ACCOUNT,
                CampaignAction.RESET_PASSWORD,
                CampaignAction.SUBMIT_APPLICATION,
            ),
            countries=("France", "UK", "USA", "Luxembourg", "Switzerland"),
            platforms=("Workday", "Greenhouse", "SAP SuccessFactors"),
            ttl_days=30,
        )

    def test_pending_campaign_cannot_authorize_an_action(self) -> None:
        authorization_id = self._request()
        with self.assertRaisesRegex(CampaignAuthorizationError, "not active"):
            self.service.authorize_auth_action(
                authorization_id=authorization_id,
                job_key=self.job_key,
                account_key=self.account_key,
                action=AuthAction.CREATE_ACCOUNT,
            )
        with self.database.connection() as connection:
            count = connection.execute(
                "SELECT COUNT(*) FROM auth_action_approvals"
            ).fetchone()[0]
        self.assertEqual(count, 0)

    def test_one_explicit_campaign_approval_derives_one_use_auth_approvals(self) -> None:
        authorization_id = self._request()
        self.service.approve(authorization_id)

        first = self.service.authorize_auth_action(
            authorization_id=authorization_id,
            job_key=self.job_key,
            account_key=self.account_key,
            action=AuthAction.CREATE_ACCOUNT,
        )
        second = self.service.authorize_auth_action(
            authorization_id=authorization_id,
            job_key=self.job_key,
            account_key=self.account_key,
            action=AuthAction.RESET_PASSWORD,
        )

        self.assertNotEqual(first, second)
        self.assertEqual(
            self.database.get_auth_action_approval(first).status,
            ApprovalStatus.APPROVED.value,
        )
        self.assertEqual(
            self.database.delegated_approval_authorization(first),
            authorization_id,
        )
        self.assertEqual(
            self.database.delegated_approval_authorization(second),
            authorization_id,
        )

    def test_scope_rejection_happens_before_account_state_change(self) -> None:
        authorization_id = self._request(actions=(CampaignAction.RESET_PASSWORD,))
        self.service.approve(authorization_id)
        before = self.database.get_account(self.account_key).state
        with self.assertRaisesRegex(CampaignAuthorizationError, "outside"):
            self.service.authorize_auth_action(
                authorization_id=authorization_id,
                job_key=self.job_key,
                account_key=self.account_key,
                action=AuthAction.CREATE_ACCOUNT,
            )
        self.assertEqual(self.database.get_account(self.account_key).state, before)

    def test_campaign_can_derive_one_use_submission_approval_for_prepared_job(self) -> None:
        prepared_job = "linkedin:cdpq-r04871-prepared"
        self.database.insert_job(
            prepared_job,
            JobOffer(
                source="LinkedIn",
                source_job_id="R04871-prepared",
                employer="CDPQ",
                title="Analyste, Infrastructures - Private Equity",
                country="France",
                application_url=ORIGIN + "/en-US/CDPQ/job/Paris/R04871",
                ats_platform="Workday",
            ),
            initial_state=ApplicationState.PREPARED,
        )
        authorization_id = self._request()
        self.service.approve(authorization_id)

        approval_id = self.service.authorize_submission(
            authorization_id=authorization_id,
            job_key=prepared_job,
        )

        approval = self.database.get_submission_approval(approval_id)
        self.assertEqual(approval.status, ApprovalStatus.APPROVED)
        self.assertEqual(
            self.database.delegated_approval_authorization(approval_id),
            authorization_id,
        )
        self.assertEqual(
            self.database.get_job(prepared_job).state,
            ApplicationState.APPROVAL_PENDING,
        )

    def test_revoked_campaign_fails_closed(self) -> None:
        authorization_id = self._request()
        self.service.approve(authorization_id)
        self.service.revoke(authorization_id)
        self.assertEqual(
            self.database.get_campaign_authorization(authorization_id).status,
            CampaignAuthorizationStatus.REVOKED,
        )
        with self.assertRaisesRegex(CampaignAuthorizationError, "not active"):
            self.service.authorize_auth_action(
                authorization_id=authorization_id,
                job_key=self.job_key,
                account_key=self.account_key,
                action=AuthAction.CREATE_ACCOUNT,
            )

    def test_mcp_campaign_flow_returns_only_safe_metadata(self) -> None:
        facade = SafeMcpFacade(self.database)
        requested = facade.request_campaign_authorization(
            label="Phase 5 acceptance",
            actions=["create_account", "reset_password"],
            countries=["France"],
            platforms=["Workday"],
            ttl_days=7,
        ).as_dict()
        authorization_id = requested["safe_details"]["authorization_id"]
        activated = facade.approve_campaign_authorization(authorization_id).as_dict()
        delegated = facade.authorize_auth_action(
            authorization_id=authorization_id,
            job_key=self.job_key,
            account_key=self.account_key,
            action="create_account",
        ).as_dict()
        serialized = json.dumps([requested, activated, delegated])
        self.assertFalse(activated["requires_user_action"])
        self.assertFalse(delegated["requires_user_action"])
        self.assertNotIn("op://", serialized)
        self.assertNotIn("password", serialized.casefold().replace("reset_password", ""))


if __name__ == "__main__":
    unittest.main()
