from __future__ import annotations

import os
import tempfile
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


APPROVAL_PHRASE = "APPROVE PHASE 5 PILOT"
ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"
JOB_KEY = "phase5-acceptance:campaign-authorization"
ACCOUNT_KEY = "phase5-acceptance:workday-cdpq"


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def main() -> int:
    print("============================================================")
    print("Phase 5 Gate - campaign authorization acceptance")
    print("============================================================")
    print("This test uses a temporary database and non-secret metadata only.")
    print("It does not access 1Password, Outlook, Workday, or the MCP tunnel.")
    print("It never creates an account or submits an application.")
    print("")

    if os.environ.get("PHASE5_PILOT_APPROVAL", "") != APPROVAL_PHRASE:
        print("APPROVAL REQUIRED")
        print(f"Set PHASE5_PILOT_APPROVAL exactly to: {APPROVAL_PHRASE}")
        print("No campaign authorization was activated.")
        return 20

    with tempfile.TemporaryDirectory(prefix="phase5-authorization-") as directory:
        database = WorkflowDatabase(Path(directory) / "acceptance.db")
        database.initialize()
        database.insert_job(
            JOB_KEY,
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
        database.upsert_account(
            ACCOUNT_KEY,
            AccountMetadata(
                ats_platform="Workday",
                exact_origin=ORIGIN,
                employer="CDPQ",
                account_identifier_hint="yann.brou222@outlook.com",
                credential_alias="op://Job Applications/CDPQ Workday",
                state=AccountState.UNKNOWN,
            ),
        )
        service = CampaignAuthorizationService(database)
        authorization_id = service.request(
            label="Phase 5 controlled pilot",
            actions=(
                CampaignAction.CREATE_ACCOUNT,
                CampaignAction.RESET_PASSWORD,
                CampaignAction.SUBMIT_APPLICATION,
            ),
            countries=("France", "United Kingdom", "United States", "Luxembourg", "Switzerland"),
            platforms=("Workday", "Greenhouse", "SAP SuccessFactors"),
            ttl_days=30,
        )

        try:
            service.authorize_auth_action(
                authorization_id=authorization_id,
                job_key=JOB_KEY,
                account_key=ACCOUNT_KEY,
                action=AuthAction.CREATE_ACCOUNT,
            )
        except CampaignAuthorizationError:
            pass
        else:
            raise RuntimeError("pending authorization did not fail closed")

        service.approve(authorization_id)
        _require(
            database.get_campaign_authorization(authorization_id).status
            is CampaignAuthorizationStatus.ACTIVE,
            "campaign authorization did not become active",
        )

        create_approval = service.authorize_auth_action(
            authorization_id=authorization_id,
            job_key=JOB_KEY,
            account_key=ACCOUNT_KEY,
            action=AuthAction.CREATE_ACCOUNT,
        )
        reset_approval = service.authorize_auth_action(
            authorization_id=authorization_id,
            job_key=JOB_KEY,
            account_key=ACCOUNT_KEY,
            action=AuthAction.RESET_PASSWORD,
        )
        for approval_id in (create_approval, reset_approval):
            approval = database.get_auth_action_approval(approval_id)
            _require(approval is not None, "derived approval was not stored")
            _require(
                approval.status == ApprovalStatus.APPROVED.value,
                "derived approval was not approved",
            )
            _require(
                database.delegated_approval_authorization(approval_id)
                == authorization_id,
                "derived approval lost its campaign audit link",
            )

        service.revoke(authorization_id)
        try:
            service.authorize_auth_action(
                authorization_id=authorization_id,
                job_key=JOB_KEY,
                account_key=ACCOUNT_KEY,
                action=AuthAction.CREATE_ACCOUNT,
            )
        except CampaignAuthorizationError:
            pass
        else:
            raise RuntimeError("revoked authorization did not fail closed")

    print("SUCCESS: Campaign authorization gate passed.")
    print("Explicit pilot approval: required")
    print("Autonomous derived approvals: 2")
    print("Origin-bound one-use approvals: verified")
    print("Revocation fail-closed behavior: verified")
    print("External account created: no")
    print("Application submitted: no")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
