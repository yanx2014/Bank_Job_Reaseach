from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from .database import DatabaseError, WorkflowDatabase
from .eligibility import EligibilityEngine, EligibilityError, EligibilityPolicy, JobPosting
from .enums import ApplicationState
from .idempotency import IdentityError
from .models import JobOffer
from .preflight import PreflightAction, PreflightService
from .security import SecretDetectedError
from .service import WorkflowError, WorkflowService
from .state_machine import InvalidTransitionError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--db",
        default="runtime/ats_automation.db",
        help="local SQLite path; runtime/ is ignored by Git",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("init-db", help="initialize or validate the local database")

    legacy = commands.add_parser("import-registry", help="import the existing JSON registry")
    legacy.add_argument("--path", default="data/job_application_registry.json")

    preflight = commands.add_parser(
        "preflight", help="qualify and deduplicate a structured job posting"
    )
    preflight.add_argument(
        "--input", required=True, help="JSON input matching job_preflight schema"
    )
    preflight.add_argument("--policy", default="config/eligibility_policy.json")
    preflight.add_argument("--evaluated-on", help="deterministic evaluation date in YYYY-MM-DD")
    preflight.add_argument(
        "--record",
        action="store_true",
        help="persist the audited decision and workflow state",
    )

    register = commands.add_parser("register-job", help="register a job idempotently")
    register.add_argument("--source", required=True)
    register.add_argument("--source-job-id", default="")
    register.add_argument("--source-url", default="")
    register.add_argument("--employer", required=True)
    register.add_argument("--title", required=True)
    register.add_argument("--country", required=True)
    register.add_argument("--application-url", default="")
    register.add_argument("--ats-platform", default="unknown")
    register.add_argument("--language", default="unknown")

    show = commands.add_parser("show", help="show one job and its event history")
    show.add_argument("--job-key", required=True)

    listing = commands.add_parser("list", help="list jobs")
    listing.add_argument("--state", choices=[state.value for state in ApplicationState])

    transition = commands.add_parser("transition", help="record a non-submission transition")
    transition.add_argument("--job-key", required=True)
    transition.add_argument(
        "--to", required=True, choices=[state.value for state in ApplicationState]
    )
    transition.add_argument("--reason", required=True)

    request = commands.add_parser(
        "request-approval", help="create a short-lived submission approval request"
    )
    request.add_argument("--job-key", required=True)
    request.add_argument("--ttl-minutes", type=int, default=30)

    approve = commands.add_parser("approve", help="approve a pending one-use request")
    approve.add_argument("--approval-id", required=True)

    begin = commands.add_parser(
        "begin-submission", help="consume an approval before the browser submits"
    )
    begin.add_argument("--job-key", required=True)
    begin.add_argument("--approval-id", required=True)

    confirm = commands.add_parser(
        "confirm-submission", help="mark submitted only after confirmation evidence"
    )
    confirm.add_argument("--job-key", required=True)
    confirm.add_argument("--evidence-reference", required=True)

    commands.add_parser("validate-store", help="check SQLite integrity and scan stored JSON")
    return parser


def _service(path: str) -> WorkflowService:
    service = WorkflowService(WorkflowDatabase(path))
    service.initialize()
    return service


def _job_json(job) -> dict[str, object]:
    return {
        "job_key": job.job_key,
        "state": job.state.value,
        "source": job.offer.source,
        "source_job_id": job.offer.source_job_id,
        "employer": job.offer.employer,
        "title": job.offer.title,
        "country": job.offer.country,
        "ats_platform": job.offer.ats_platform,
        "language": job.offer.language,
        "updated_at": job.updated_at,
    }


def run(args: argparse.Namespace) -> int:
    service = _service(args.db)
    if args.command == "init-db":
        print(f"Initialized {Path(args.db)}")
    elif args.command == "import-registry":
        inserted, existing = service.import_legacy_registry(args.path)
        print(f"Imported {inserted}; already present {existing}")
    elif args.command == "preflight":
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise EligibilityError("preflight input must be a JSON object")
        posting = JobPosting.from_mapping(payload)
        engine = EligibilityEngine(EligibilityPolicy.from_file(args.policy))
        evaluated_on = date.fromisoformat(args.evaluated_on) if args.evaluated_on else None
        result = PreflightService(service.database, engine).evaluate(
            posting, evaluated_on=evaluated_on, record=args.record
        )
        print(json.dumps(result.as_dict(), ensure_ascii=False, indent=2))
        return {
            PreflightAction.APPLY: 0,
            PreflightAction.RESUME_EXISTING: 0,
            PreflightAction.BLOCK_ALREADY_SUBMITTED: 10,
            PreflightAction.SKIP: 20,
            PreflightAction.MANUAL_REVIEW: 30,
        }[result.action]
    elif args.command == "register-job":
        offer = JobOffer(
            source=args.source,
            source_job_id=args.source_job_id,
            source_url=args.source_url,
            employer=args.employer,
            title=args.title,
            country=args.country,
            application_url=args.application_url,
            ats_platform=args.ats_platform,
            language=args.language,
        )
        job_key, inserted = service.register_job(offer)
        print(json.dumps({"job_key": job_key, "inserted": inserted}))
        return 0 if inserted else 10
    elif args.command == "show":
        job = service.database.get_job(args.job_key)
        if job is None:
            raise WorkflowError(f"job not found: {args.job_key}")
        result = _job_json(job)
        result["events"] = service.database.events_for(args.job_key)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "list":
        state = ApplicationState(args.state) if args.state else None
        print(
            json.dumps(
                [_job_json(job) for job in service.database.list_jobs(state)],
                ensure_ascii=False,
                indent=2,
            )
        )
    elif args.command == "transition":
        service.transition(args.job_key, ApplicationState(args.to), reason=args.reason)
        print(f"Transitioned {args.job_key} to {args.to}")
    elif args.command == "request-approval":
        approval_id = service.request_submission_approval(args.job_key, args.ttl_minutes)
        print(json.dumps({"approval_id": approval_id, "job_key": args.job_key}))
    elif args.command == "approve":
        service.approve_submission(args.approval_id)
        print(f"Approved {args.approval_id}")
    elif args.command == "begin-submission":
        service.begin_submission(args.job_key, args.approval_id)
        print(f"Submission authorized for {args.job_key}")
    elif args.command == "confirm-submission":
        service.confirm_submission(args.job_key, args.evidence_reference)
        print(f"Confirmed submission for {args.job_key}")
    elif args.command == "validate-store":
        result = service.database.integrity_check()
        if result != "ok":
            raise WorkflowError(f"SQLite integrity check failed: {result}")
        print("VALID: SQLite integrity and secret scan passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return run(build_parser().parse_args(argv))
    except (
        DatabaseError,
        EligibilityError,
        IdentityError,
        InvalidTransitionError,
        SecretDetectedError,
        WorkflowError,
        OSError,
        ValueError,
    ) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
