from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

from ats_automation.auth import (
    AccountExistenceStatus,
    AuthPolicy,
    CredentialLookupStatus,
    GraphOutlookPasswordRecoveryProbe,
    MsalKeyringTokenProvider,
    OnePasswordCliInjector,
    PasswordRecoveryProbeRequest,
)
from ats_automation.database import WorkflowDatabase
from ats_automation.enums import AccountState

try:
    from .phase5_workday_cdpq_acceptance import load_pilot
    from .phase5_workday_cdpq_account_resolution import ACCOUNT_KEY, CREDENTIAL_ALIAS
    from .phase5_workday_cdpq_password_recovery_probe import (
        ALLOWED_SENDER_DOMAINS,
        _open_microsoft_device_authorization,
    )
except ImportError:  # Direct execution from repository root.
    from phase5_workday_cdpq_acceptance import load_pilot
    from phase5_workday_cdpq_account_resolution import ACCOUNT_KEY, CREDENTIAL_ALIAS
    from phase5_workday_cdpq_password_recovery_probe import (
        ALLOWED_SENDER_DOMAINS,
        _open_microsoft_device_authorization,
    )


SUBJECT_MARKERS = (
    "verify",
    "verification",
    "vérification",
    "activate",
    "activation",
    "workday",
    "account",
    "compte",
)
REPORT_NAME = "phase5_workday_cdpq_account_reconciliation.json"


def load_ambiguous_attempt(path: Path, exact_origin: str) -> tuple[dict[str, object], datetime]:
    if not path.is_file():
        raise RuntimeError("the account-resolution safe report is missing")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if (
        payload.get("status") != "FAIL"
        or payload.get("resolution") != "ambiguous"
        or payload.get("exact_origin") != exact_origin
        or payload.get("account_created") is not False
        or payload.get("application_submitted") is not False
        or payload.get("credential_secret_returned") is not False
    ):
        raise RuntimeError("the prior account-resolution report is not an ambiguous safe state")
    checks = payload.get("checks")
    if not isinstance(checks, dict) or checks.get("ambiguous_result_locked") != "PASS":
        raise RuntimeError("the prior account action was not locked for reconciliation")
    try:
        checked_at = datetime.fromisoformat(
            str(payload["checked_at_utc"]).replace("Z", "+00:00")
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise RuntimeError("the prior account-resolution timestamp is invalid") from exc
    if checked_at.tzinfo is None:
        raise RuntimeError("the prior account-resolution timestamp lacks a timezone")
    return payload, checked_at.astimezone(UTC)


def classify_reconciliation(
    *,
    provisional_count: int,
    exact_origin_status: CredentialLookupStatus,
    email_status: AccountExistenceStatus,
) -> str:
    if exact_origin_status is CredentialLookupStatus.AMBIGUOUS or provisional_count > 1:
        return "credential_metadata_ambiguous"
    if exact_origin_status is CredentialLookupStatus.FOUND:
        return "credential_already_finalized"
    if email_status is AccountExistenceStatus.AMBIGUOUS:
        return "mailbox_evidence_ambiguous"
    if email_status is AccountExistenceStatus.EXISTING_ACCOUNT:
        return (
            "account_created_with_provisional_credential"
            if provisional_count == 1
            else "account_created_without_provisional_credential"
        )
    if email_status is AccountExistenceStatus.NOT_PROVEN:
        return (
            "no_email_evidence_with_provisional_credential"
            if provisional_count == 1
            else "no_email_evidence_and_no_provisional_credential"
        )
    return "reconciliation_blocked"


def run_reconciliation(repo_root: Path) -> dict[str, object]:
    pilot = load_pilot(repo_root / "config" / "workday_pilots.json")
    policy = AuthPolicy.from_file(repo_root / "config" / "auth_policy.json")
    _, checked_at = load_ambiguous_attempt(
        repo_root / "runtime" / "phase5_workday_cdpq_account_resolution.json",
        pilot.exact_origin,
    )

    database = WorkflowDatabase(repo_root / "runtime" / "ats_automation.db")
    database.initialize()
    account = database.get_account(ACCOUNT_KEY)
    if account is None or account.state is not AccountState.LOCKED_OR_MFA_REQUIRED:
        raise RuntimeError("the CDPQ account is not in the required locked state")
    if account.exact_origin != pilot.exact_origin:
        raise RuntimeError("the locked account origin does not match CDPQ Workday")

    checks: dict[str, str] = {
        "ambiguous_report_valid": "PASS",
        "database_state_locked": "PASS",
    }
    injector = OnePasswordCliInjector(
        allowed_alias_prefix=policy.credential_alias_prefix,
        service_account_env=policy.service_account_env,
    )
    ready, _ = injector.readiness()
    if not ready:
        raise RuntimeError("1Password is unavailable")
    provisional_count = injector.count_login_items_by_alias(CREDENTIAL_ALIAS)
    exact_lookup = injector.find_login_for_origin(pilot.exact_origin)
    if exact_lookup.status is CredentialLookupStatus.PROVIDER_UNAVAILABLE:
        raise RuntimeError("1Password became unavailable during reconciliation")
    checks["onepassword_metadata_only"] = "PASS"

    graph_client_id = os.environ.get(policy.graph_client_id_env, "").strip()
    if not graph_client_id:
        raise RuntimeError("Microsoft Graph client ID is unavailable")
    token_provider = MsalKeyringTokenProvider(
        client_id=graph_client_id,
        mailbox_account=policy.mailbox_account,
        authority=policy.graph_authority,
        scopes=policy.graph_scopes,
        device_prompt=_open_microsoft_device_authorization,
    )
    probe = GraphOutlookPasswordRecoveryProbe(token_provider)
    requested_after = checked_at - timedelta(minutes=3)
    expires_at = datetime.now(UTC) + timedelta(minutes=1)
    observation = probe.observe(
        PasswordRecoveryProbeRequest(
            mailbox_account=policy.mailbox_account,
            exact_origin=pilot.exact_origin,
            sender_domains=ALLOWED_SENDER_DOMAINS,
            subject_markers=SUBJECT_MARKERS,
            requested_after=requested_after.isoformat().replace("+00:00", "Z"),
            expires_at=expires_at.isoformat().replace("+00:00", "Z"),
        )
    )
    checks["outlook_authenticated_metadata_only"] = "PASS"
    outcome = classify_reconciliation(
        provisional_count=provisional_count,
        exact_origin_status=exact_lookup.status,
        email_status=observation.status,
    )

    report = {
        "schema_version": "1.0.0",
        "checked_at_utc": datetime.now(UTC).isoformat(),
        "status": "PASS",
        "platform": "Workday",
        "exact_origin": pilot.exact_origin,
        "job_requisition_id": pilot.job_requisition_id,
        "outcome": outcome,
        "provisional_login_count": provisional_count,
        "exact_origin_credential_status": exact_lookup.status.value,
        "authenticated_email_status": observation.status.value,
        "checks": checks,
        "credential_secret_read": False,
        "mail_body_read": False,
        "workday_mutation": False,
        "onepassword_mutation": False,
        "password_reset": False,
        "account_creation_retried": False,
        "application_submitted": False,
    }
    report_path = repo_root / "runtime" / REPORT_NAME
    report_path.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    print("============================================================")
    print("Phase 5 Workday CDPQ read-only account reconciliation")
    print("============================================================")
    print("This Gate reads only safe SQLite, 1Password item-list, and")
    print("authenticated Outlook message metadata.")
    print("It does not read passwords or email bodies.")
    print("It does not retry account creation, reset a password, or submit an application.")
    print("")
    try:
        report = run_reconciliation(repo_root)
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__}")
        print("The account remains locked. No automatic retry is allowed.")
        return 1

    print("SUCCESS: Read-only reconciliation completed.")
    print(f"Outcome: {report['outcome']}")
    print(f"Provisional 1Password Login count: {report['provisional_login_count']}")
    print(f"Authenticated Workday email: {report['authenticated_email_status']}")
    print("Credential secret read: no")
    print("Outlook message body read: no")
    print("Workday mutation: no")
    print("1Password mutation: no")
    print("Application submitted: no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
