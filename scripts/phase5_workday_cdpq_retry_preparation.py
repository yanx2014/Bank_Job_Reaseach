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


APPROVAL_PHRASE = "APPROVE CDPQ SAFE RETRY"
JOB_KEY = "workday:cdpq:R04871"
ACCOUNT_KEY = "workday:cdpq"
CREDENTIAL_ALIAS = "op://Job Applications/CDPQ Workday"
EXACT_ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"
REPORT_NAME = "phase5_workday_cdpq_retry_preparation.json"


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


def _read_json(path: Path, label: str) -> dict[str, object]:
    if not path.is_file():
        raise RuntimeError(f"the {label} report is missing")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"the {label} report is invalid") from exc
    if not isinstance(payload, dict):
        raise RuntimeError(f"the {label} report must be an object")
    return payload


def load_safe_report_chain(repo_root: Path) -> dict[str, datetime]:
    runtime = repo_root / "runtime"
    resolution = _read_json(
        runtime / "phase5_workday_cdpq_account_resolution.json",
        "account-resolution",
    )
    resolution_checks = resolution.get("checks")
    if (
        resolution.get("status") != "FAIL"
        or resolution.get("resolution") != "ambiguous"
        or resolution.get("exact_origin") != EXACT_ORIGIN
        or resolution.get("account_created") is not False
        or resolution.get("application_submitted") is not False
        or resolution.get("credential_secret_returned") is not False
        or not isinstance(resolution_checks, dict)
        or resolution_checks.get("ambiguous_result_locked") != "PASS"
    ):
        raise RuntimeError("the account-resolution report is not the expected safe ambiguity")

    reconciliation = _read_json(
        runtime / "phase5_workday_cdpq_account_reconciliation.json",
        "read-only reconciliation",
    )
    if (
        reconciliation.get("status") != "PASS"
        or reconciliation.get("exact_origin") != EXACT_ORIGIN
        or reconciliation.get("outcome")
        != "no_email_evidence_and_no_provisional_credential"
        or reconciliation.get("provisional_login_count") != 0
        or reconciliation.get("exact_origin_credential_status") != "not_found"
        or reconciliation.get("authenticated_email_status") != "not_proven"
        or reconciliation.get("credential_secret_read") is not False
        or reconciliation.get("mail_body_read") is not False
        or reconciliation.get("workday_mutation") is not False
        or reconciliation.get("onepassword_mutation") is not False
        or reconciliation.get("account_creation_retried") is not False
        or reconciliation.get("application_submitted") is not False
    ):
        raise RuntimeError("the read-only reconciliation did not prove a safe retry state")

    preflight = _read_json(
        runtime / "phase5_onepassword_write_preflight.json",
        "1Password write preflight",
    )
    if (
        preflight.get("status") != "PASS"
        or preflight.get("result") != "passed"
        or preflight.get("vault") != "Job Applications"
        or preflight.get("credential_secret_read") is not False
        or preflight.get("generated_output_returned") is not False
        or preflight.get("workday_accessed") is not False
        or preflight.get("application_submitted") is not False
    ):
        raise RuntimeError("the 1Password write preflight did not pass safely")

    timestamps = {
        "resolution": _timestamp(resolution, "account-resolution"),
        "reconciliation": _timestamp(reconciliation, "read-only reconciliation"),
        "preflight": _timestamp(preflight, "1Password write preflight"),
    }
    if not (
        timestamps["resolution"] <= timestamps["reconciliation"]
        <= timestamps["preflight"]
    ):
        raise RuntimeError("the safe reports are not in the required chronological order")
    return timestamps


def prepare_retry_state(
    database: WorkflowDatabase,
    *,
    job_key: str = JOB_KEY,
    account_key: str = ACCOUNT_KEY,
    exact_origin: str = EXACT_ORIGIN,
) -> None:
    """Atomically reopen only the reviewed OnePassword failure for one fresh attempt."""
    database.initialize()
    now = utc_now()
    event_payload = {
        "account_key": account_key,
        "previous_account_state": AccountState.LOCKED_OR_MFA_REQUIRED.value,
        "new_account_state": AccountState.LOOKUP.value,
        "reason": "onepassword_write_permission_restored_after_safe_reconciliation",
        "prior_error_category": "OnePasswordError",
        "previous_approval_reused": False,
        "fresh_approval_required": True,
    }
    assert_no_secrets(event_payload)

    with database.connection() as connection:
        account = connection.execute(
            "SELECT state, exact_origin FROM ats_accounts WHERE account_key = ?",
            (account_key,),
        ).fetchone()
        if account is None:
            raise RuntimeError("the CDPQ account metadata is missing")
        if account["state"] != AccountState.LOCKED_OR_MFA_REQUIRED.value:
            raise RuntimeError("the CDPQ account is not in the reviewed locked state")
        if account["exact_origin"] != exact_origin:
            raise RuntimeError("the locked account origin is not the approved CDPQ origin")

        ambiguous = connection.execute(
            """
            SELECT payload_json FROM application_events
            WHERE job_key = ? AND event_type = ?
            ORDER BY created_at DESC, rowid DESC LIMIT 1
            """,
            (job_key, EventType.ACCOUNT_ACTION_AMBIGUOUS.value),
        ).fetchone()
        if ambiguous is None:
            raise RuntimeError("the reviewed ambiguous account event is missing")
        try:
            ambiguous_payload = json.loads(ambiguous["payload_json"])
        except json.JSONDecodeError as exc:
            raise RuntimeError("the ambiguous account event is invalid") from exc
        if (
            ambiguous_payload.get("account_key") != account_key
            or ambiguous_payload.get("result") != "manual_reconciliation_required"
            or ambiguous_payload.get("error_category") != "OnePasswordError"
        ):
            raise RuntimeError("the locked event is not the reviewed 1Password failure")

        latest_approval = connection.execute(
            """
            SELECT action, status FROM auth_action_approvals
            WHERE job_key = ? AND account_key = ?
            ORDER BY created_at DESC, rowid DESC LIMIT 1
            """,
            (job_key, account_key),
        ).fetchone()
        if (
            latest_approval is None
            or latest_approval["action"] != AuthAction.CREATE_ACCOUNT.value
            or latest_approval["status"] != ApprovalStatus.CONSUMED.value
        ):
            raise RuntimeError("the previous one-use approval is not safely consumed")
        active = connection.execute(
            """
            SELECT COUNT(*) AS count FROM auth_action_approvals
            WHERE job_key = ? AND account_key = ?
              AND status IN (?, ?)
            """,
            (
                job_key,
                account_key,
                ApprovalStatus.PENDING.value,
                ApprovalStatus.APPROVED.value,
            ),
        ).fetchone()["count"]
        if active != 0:
            raise RuntimeError("an active account approval already exists")

        job = connection.execute(
            "SELECT state FROM jobs WHERE job_key = ?", (job_key,)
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
                account_key,
                exact_origin,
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
                job_key,
                EventType.ACCOUNT_METADATA_UPDATED.value,
                job["state"],
                job["state"],
                json.dumps(event_payload, ensure_ascii=False, sort_keys=True),
                now,
            ),
        )


def run_retry_preparation(repo_root: Path) -> dict[str, object]:
    load_safe_report_chain(repo_root)
    policy = AuthPolicy.from_file(repo_root / "config" / "auth_policy.json")
    injector = OnePasswordCliInjector(
        allowed_alias_prefix=policy.credential_alias_prefix,
        service_account_env=policy.service_account_env,
    )
    ready, _ = injector.readiness()
    if not ready:
        raise RuntimeError("1Password is unavailable")
    if injector.count_login_items_by_alias(CREDENTIAL_ALIAS) != 0:
        raise RuntimeError("a provisional CDPQ credential now requires reconciliation")
    lookup = injector.find_login_for_origin(EXACT_ORIGIN)
    if lookup.status is not CredentialLookupStatus.NOT_FOUND:
        raise RuntimeError("the exact-origin credential state changed after reconciliation")

    database = WorkflowDatabase(repo_root / "runtime" / "ats_automation.db")
    prepare_retry_state(database)
    report = {
        "schema_version": "1.0.0",
        "checked_at_utc": datetime.now(UTC).isoformat(),
        "status": "PASS",
        "exact_origin": EXACT_ORIGIN,
        "job_requisition_id": "R04871",
        "previous_account_state": AccountState.LOCKED_OR_MFA_REQUIRED.value,
        "new_account_state": AccountState.LOOKUP.value,
        "previous_approval_reused": False,
        "fresh_approval_required": True,
        "credential_secret_read": False,
        "onepassword_mutation": False,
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
    print("Phase 5 Workday CDPQ safe retry preparation")
    print("============================================================")
    print("This Gate validates the prior reconciliation and 1Password preflight.")
    print("It reopens only the reviewed local CDPQ account state.")
    print("It does not access Workday or Outlook, create an account, or submit.")
    print("")
    approval = input(f"Type {APPROVAL_PHRASE} to continue: ").strip()
    if approval != APPROVAL_PHRASE:
        print("CANCELLED: The exact retry-preparation approval was not provided.")
        return 2
    try:
        report = run_retry_preparation(repo_root)
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__}")
        print("The account remains locked and Workday was not accessed.")
        return 1

    print("SUCCESS: CDPQ local retry state prepared.")
    print(f"Previous state: {report['previous_account_state']}")
    print(f"New state: {report['new_account_state']}")
    print("Previous approval reused: no")
    print("Fresh one-use approval required: yes")
    print("Credential secret read: no")
    print("Workday accessed: no")
    print("Account created: no")
    print("Application submitted: no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
