from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from ats_automation.auth import AuthPolicy, OnePasswordCliInjector

try:
    from .phase5_workday_cdpq_account_resolution import CREDENTIAL_ALIAS
except ImportError:
    from phase5_workday_cdpq_account_resolution import CREDENTIAL_ALIAS


APPROVAL_PHRASE = "APPROVE 1PASSWORD WRITE PREFLIGHT"


def run_preflight(repo_root: Path) -> dict[str, object]:
    policy = AuthPolicy.from_file(repo_root / "config" / "auth_policy.json")
    injector = OnePasswordCliInjector(
        allowed_alias_prefix=policy.credential_alias_prefix,
        service_account_env=policy.service_account_env,
    )
    ready, _ = injector.readiness()
    if not ready:
        raise RuntimeError("1Password is unavailable")
    if injector.count_login_items_by_alias(CREDENTIAL_ALIAS) != 0:
        raise RuntimeError("CDPQ Workday credential metadata requires reconciliation")

    result = injector.probe_write_and_archive()
    report = {
        "schema_version": "1.0.0",
        "checked_at_utc": datetime.now(UTC).isoformat(),
        "status": "PASS" if result == "passed" else "FAIL",
        "result": result,
        "vault": "Job Applications",
        "credential_secret_read": False,
        "generated_output_returned": False,
        "workday_accessed": False,
        "outlook_accessed": False,
        "application_submitted": False,
    }
    report_path = repo_root / "runtime" / "phase5_onepassword_write_preflight.json"
    report_path.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    print("============================================================")
    print("Phase 5 1Password write-and-archive preflight")
    print("============================================================")
    print("This test creates one uniquely named temporary Login in the")
    print("dedicated Job Applications vault, then immediately archives it.")
    print("It never reads or prints the generated password.")
    print("It does not access Workday or Outlook and never submits an application.")
    print("")
    approval = input(f"Type {APPROVAL_PHRASE} to continue: ").strip()
    if approval != APPROVAL_PHRASE:
        print("CANCELLED: The exact preflight approval was not provided.")
        print("No 1Password item was created.")
        return 2
    try:
        report = run_preflight(repo_root)
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__}")
        print("No Workday action occurred.")
        return 1

    print(f"Result: {report['result']}")
    print("Credential secret read: no")
    print("Generated output returned: no")
    print("Workday accessed: no")
    print("Application submitted: no")
    if report["result"] == "passed":
        print("SUCCESS: 1Password create and archive permissions are operational.")
        return 0
    if report["result"] == "create_failed":
        print("FAILED: 1Password could not create the temporary Login.")
        print("Check that the service account can create items in Job Applications.")
        return 1
    print("FAILED: The temporary Login was created but could not be archived.")
    print("Do not retry until the temporary probe item is reconciled.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
