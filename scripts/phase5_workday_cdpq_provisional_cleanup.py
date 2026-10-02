from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from ats_automation.auth import AuthPolicy, CredentialLookupStatus, OnePasswordCliInjector
from ats_automation.database import WorkflowDatabase, utc_now
from ats_automation.enums import AccountState, ApprovalStatus, AuthAction, EventType
from ats_automation.security import assert_no_secrets


APPROVAL_PHRASE = "APPROVE CDPQ PROVISIONAL CLEANUP"
JOB_KEY = "workday:cdpq:R04871"
ACCOUNT_KEY = "workday:cdpq"
CREDENTIAL_ALIAS = "op://Job Applications/CDPQ Workday"
EXACT_ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"
REPORT_NAME = "phase5_workday_cdpq_provisional_cleanup.json"


def _read_report(path: Path, label: str) -> dict[str, object]:
    if not path.is_file():
        raise RuntimeError(f"the {label} report is missing")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"the {label} report is invalid") from exc
    if not isinstance(payload, dict):
        raise RuntimeError(f"the {label} report must be an object")
    return payload


def _timestamp(payload: dict[str, object], label: str) -> datetime:
    try:
        value = datetime.fromisoformat(
            str(payload["checked_at_utc"]).replace("Z", "+00:00")
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise RuntimeError(f"the {label} timestamp is invalid") from exc
    if value.tzinfo is None:
        raise RuntimeError(f"the {label} timestamp lacks a timezone")
    return value.astimezone(UTC)


def load_cleanup_precondition(repo_root: Path) -> None:
    runtime = repo_root / "runtime"
    resolution = _read_report(
        runtime / "phase5_workday_cdpq_account_resolution.json",
        "account-resolution",
    )
    checks = resolution.get("checks")
    if (
        resolution.get("status") != "FAIL"
        or resolution.get("resolution") != "ambiguous"
        or resolution.get("exact_origin") != EXACT_ORIGIN
        or resolution.get("account_created") is not False
        or resolution.get("application_submitted") is not False
        or resolution.get("credential_secret_returned") is not False
        or not isinstance(checks, dict)
        or checks.get("ambiguous_result_locked") != "PASS"
    ):
        raise RuntimeError("the latest account-resolution report is not safely ambiguous")

    reconciliation = _read_report(
        runtime / "phase5_workday_cdpq_account_reconciliation.json",
        "read-only reconciliation",
    )
    if (
        reconciliation.get("status") != "PASS"
        or reconciliation.get("exact_origin") != EXACT_ORIGIN
        or reconciliation.get("outcome")
        != "no_email_evidence_with_provisional_credential"
        or reconciliation.get("provisional_login_count") != 1
        or reconciliation.get("exact_origin_credential_status") != "not_found"
        or reconciliation.get("authenticated_email_status") != "not_proven"
        or reconciliation.get("credential_secret_read") is not False
        or reconciliation.get("mail_body_read") is not False
        or reconciliation.get("workday_mutation") is not False
        or reconciliation.get("onepassword_mutation") is not False
        or reconciliation.get("account_creation_retried") is not False
        or reconciliation.get("application_submitted") is not False
    ):
        raise RuntimeError("the reconciliation does not authorize provisional cleanup")
    if _timestamp(reconciliation, "reconciliation") < _timestamp(
        resolution, "account-resolution"
    ):
        raise RuntimeError("the reconciliation predates the failed account attempt")


def archive_one_provisional_credential(injector) -> None:
    ready, _ = injector.readiness()
    if not ready:
        raise RuntimeError("1Password is unavailable")
    if injector.count_login_items_by_alias(CREDENTIAL_ALIAS) != 1:
        raise RuntimeError("exactly one provisional CDPQ Login is required")
    lookup = injector.find_login_for_origin(EXACT_ORIGIN)
    if lookup.status is not CredentialLookupStatus.NOT_FOUND:
        raise RuntimeError("the provisional Login unexpectedly has an exact-origin binding")

    injector.discard_created_credential(credential_alias=CREDENTIAL_ALIAS)

    if injector.count_login_items_by_alias(CREDENTIAL_ALIAS) != 0:
        raise RuntimeError("the provisional CDPQ Login was not archived")
    after_lookup = injector.find_login_for_origin(EXACT_ORIGIN)
    if after_lookup.status is not CredentialLookupStatus.NOT_FOUND:
        raise RuntimeError("an exact-origin credential appeared during cleanup")


def prepare_retry_after_cleanup(database: WorkflowDatabase) -> None:
    database.initialize()
    now = utc_now()
    payload = {
        "account_key": ACCOUNT_KEY,
        "previous_account_state": AccountState.LOCKED_OR_MFA_REQUIRED.value,
        "new_account_state": AccountState.LOOKUP.value,
        "reason": "provisional_credential_archived_after_secure_input_failure",
        "prior_error_category": "SecureInputError",
        "previous_approval_reused": False,
        "fresh_approval_required": True,
    }
    assert_no_secrets(payload)

    with database.connection() as connection:
        account = connection.execute(
            "SELECT state, exact_origin FROM ats_accounts WHERE account_key = ?",
            (ACCOUNT_KEY,),
        ).fetchone()
        if account is None:
            raise RuntimeError("the CDPQ account metadata is missing")
        if account["state"] != AccountState.LOCKED_OR_MFA_REQUIRED.value:
            raise RuntimeError("the CDPQ account is not in the reviewed locked state")
        if account["exact_origin"] != EXACT_ORIGIN:
            raise RuntimeError("the locked account origin is not the approved CDPQ origin")

        ambiguous = connection.execute(
            """
            SELECT payload_json FROM application_events
            WHERE job_key = ? AND event_type = ?
            ORDER BY created_at DESC, rowid DESC LIMIT 1
            """,
            (JOB_KEY, EventType.ACCOUNT_ACTION_AMBIGUOUS.value),
        ).fetchone()
        if ambiguous is None:
            raise RuntimeError("the latest ambiguous account event is missing")
        try:
            event = json.loads(ambiguous["payload_json"])
        except json.JSONDecodeError as exc:
            raise RuntimeError("the latest ambiguous account event is invalid") from exc
        if (
            event.get("account_key") != ACCOUNT_KEY
            or event.get("result") != "manual_reconciliation_required"
            or event.get("error_category") != "SecureInputError"
        ):
            raise RuntimeError("the latest failure is not the reviewed secure-input failure")

        latest_approval = connection.execute(
            """
            SELECT action, status FROM auth_action_approvals
            WHERE job_key = ? AND account_key = ?
            ORDER BY created_at DESC, rowid DESC LIMIT 1
            """,
            (JOB_KEY, ACCOUNT_KEY),
        ).fetchone()
        if (
            latest_approval is None
            or latest_approval["action"] != AuthAction.CREATE_ACCOUNT.value
            or latest_approval["status"] != ApprovalStatus.CONSUMED.value
        ):
            raise RuntimeError("the failed attempt approval is not safely consumed")
        active = connection.execute(
            """
            SELECT COUNT(*) AS count FROM auth_action_approvals
            WHERE job_key = ? AND account_key = ? AND status IN (?, ?)
            """,
            (
                JOB_KEY,
                ACCOUNT_KEY,
                ApprovalStatus.PENDING.value,
                ApprovalStatus.APPROVED.value,
            ),
        ).fetchone()["count"]
        if active != 0:
            raise RuntimeError("an active account approval already exists")

        job = connection.execute(
            "SELECT state FROM jobs WHERE job_key = ?", (JOB_KEY,)
        ).fetchone()
        if job is None:
            raise RuntimeError("the CDPQ job metadata is missing")
        cursor = connection.execute(
            """
            UPDATE ats_accounts SET state = ?, updated_at = ?
            WHERE account_key = ? AND exact_origin = ? AND state = ?
            """,
            (
                AccountState.LOOKUP.value,
                now,
                ACCOUNT_KEY,
                EXACT_ORIGIN,
                AccountState.LOCKED_OR_MFA_REQUIRED.value,
            ),
        )
        if cursor.rowcount != 1:
            raise RuntimeError("the account state changed concurrently")
        connection.execute(
            """
            INSERT INTO application_events(
                event_id, job_key, event_type, from_state, to_state,
                payload_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(uuid4()),
                JOB_KEY,
                EventType.ACCOUNT_METADATA_UPDATED.value,
                job["state"],
                job["state"],
                json.dumps(payload, ensure_ascii=False, sort_keys=True),
                now,
            ),
        )


def run_cleanup(repo_root: Path) -> dict[str, object]:
    load_cleanup_precondition(repo_root)
    policy = AuthPolicy.from_file(repo_root / "config" / "auth_policy.json")
    injector = OnePasswordCliInjector(
        allowed_alias_prefix=policy.credential_alias_prefix,
        service_account_env=policy.service_account_env,
    )
    archive_one_provisional_credential(injector)

    database = WorkflowDatabase(repo_root / "runtime" / "ats_automation.db")
    prepare_retry_after_cleanup(database)
    report = {
        "schema_version": "1.0.0",
        "checked_at_utc": datetime.now(UTC).isoformat(),
        "status": "PASS",
        "exact_origin": EXACT_ORIGIN,
        "job_requisition_id": "R04871",
        "provisional_login_count_before": 1,
        "provisional_login_count_after": 0,
        "provisional_login_archived": True,
        "previous_account_state": AccountState.LOCKED_OR_MFA_REQUIRED.value,
        "new_account_state": AccountState.LOOKUP.value,
        "previous_approval_reused": False,
        "fresh_approval_required": True,
        "credential_secret_read": False,
        "outlook_accessed": False,
        "workday_accessed": False,
        "account_created": False,
        "application_submitted": False,
    }
    (repo_root / "runtime" / REPORT_NAME).write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    print("============================================================")
    print("Phase 5 Workday CDPQ provisional credential cleanup")
    print("============================================================")
    print("This Gate archives exactly one reviewed provisional 1Password Login")
    print("and reopens only the corresponding local CDPQ account state.")
    print("It does not read the password, access Workday, or submit an application.")
    print("")
    approval = input(f"Type {APPROVAL_PHRASE} to continue: ").strip()
    if approval != APPROVAL_PHRASE:
        print("CANCELLED: The exact cleanup approval was not provided.")
        return 2
    try:
        report = run_cleanup(repo_root)
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__}")
        print("Do not retry Workday until the cleanup state is reviewed.")
        return 1

    print("SUCCESS: The provisional CDPQ Login was archived safely.")
    print("Provisional Login count before: 1")
    print("Provisional Login count after: 0")
    print(f"New local account state: {report['new_account_state']}")
    print("Previous approval reused: no")
    print("Fresh one-use approval required: yes")
    print("Credential secret read: no")
    print("Workday accessed: no")
    print("Account created: no")
    print("Application submitted: no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
