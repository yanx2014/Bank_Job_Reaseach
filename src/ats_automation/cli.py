from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from .browser import (
    BrowserPolicy,
    BrowserPreparationError,
    BrowserPreparationService,
    BrowserPreparationStatus,
    OriginPolicy,
    PlaywrightRuntime,
    PlaywrightUnavailableError,
    reconcile_page,
)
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

    browser_inspect = commands.add_parser(
        "browser-inspect", help="inspect a live ATS form without entering values"
    )
    _add_browser_arguments(browser_inspect)

    browser_prepare = commands.add_parser(
        "browser-prepare", help="fill and validate a supported ATS form without submitting"
    )
    _add_browser_arguments(browser_prepare)
    browser_prepare.add_argument("--job-key", required=True)
    browser_prepare.add_argument("--answers", required=True, help="non-secret JSON answers")

    browser_reconcile = commands.add_parser(
        "browser-reconcile", help="classify the current ATS page without changing job state"
    )
    _add_browser_arguments(browser_reconcile, require_application_context=False)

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


def _add_browser_arguments(
    parser: argparse.ArgumentParser, *, require_application_context: bool = True
) -> None:
    parser.add_argument("--url", required=True)
    parser.add_argument(
        "--platform",
        required=require_application_context,
        choices=["Greenhouse", "SuccessFactors", "SAP SuccessFactors"],
    )
    parser.add_argument(
        "--application-language",
        required=require_application_context,
        choices=["en", "fr"],
    )
    parser.add_argument("--cv-path")
    parser.add_argument("--candidate-email", default="yann.brou222@outlook.com")
    parser.add_argument("--browser-policy", default="config/browser_policy.json")
    parser.add_argument("--headed", action="store_true")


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


def _cv_path(application_language: str, explicit_path: str | None) -> str:
    if explicit_path:
        return explicit_path
    return {
        "en": "recherche_emploi/cv/pdf/CV_Yann-Emmanuel_BROU_EN.pdf",
        "fr": "recherche_emploi/cv/pdf/CV_Yann-Emmanuel_BROU.pdf",
    }[application_language]


def _snapshot_json(snapshot) -> dict[str, object]:
    return {
        "origin": snapshot.origin,
        "platform": snapshot.platform,
        "application_language": snapshot.application_language,
        "cv_path": snapshot.cv_path,
        "final_action_label": snapshot.final_action_label,
        "fields": [
            {
                "field_id": field.field_id,
                "label": field.label,
                "input_type": field.input_type,
                "required": field.required,
                "options": list(field.options),
                "options_complete": field.options_complete,
                "semantic": field.semantic,
                "checked": field.checked,
            }
            for field in snapshot.fields
        ],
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
    elif args.command in {"browser-inspect", "browser-prepare", "browser-reconcile"}:
        policy = BrowserPolicy.from_file(args.browser_policy)
        runtime = PlaywrightRuntime.launch(
            user_data_dir=policy.user_data_dir,
            headless=not args.headed,
            timeout_ms=policy.timeout_ms,
        )
        try:
            page = runtime.active_page()
            page.navigate(args.url)
            origin_policy = OriginPolicy(
                allowed_origins=policy.allowed_origins,
                allowed_host_suffixes=policy.allowed_host_suffixes,
            )
            origin_policy.assert_allowed(page.url)
            if args.command == "browser-reconcile":
                reconciliation = reconcile_page(page)
                print(
                    json.dumps(
                        {
                            "state": reconciliation.state.value,
                            "reason": reconciliation.reason,
                            "page_url": reconciliation.page_url,
                        },
                        ensure_ascii=False,
                        indent=2,
                    )
                )
                return 0
            cv_path = _cv_path(args.application_language, args.cv_path)
            if args.command == "browser-inspect":
                challenge = page.challenge_category()
                if challenge:
                    print(
                        json.dumps(
                            {
                                "status": "paused",
                                "challenge_category": challenge,
                                "page_url": page.url,
                            },
                            indent=2,
                        )
                    )
                    return 30
                snapshot = page.inventory(
                    platform=args.platform,
                    application_language=args.application_language,
                    cv_path=cv_path,
                    candidate_email=args.candidate_email,
                )
                print(json.dumps(_snapshot_json(snapshot), ensure_ascii=False, indent=2))
                return 0
            answers = json.loads(Path(args.answers).read_text(encoding="utf-8"))
            if not isinstance(answers, dict):
                raise BrowserPreparationError("browser answers must be a JSON object")
            preparation = BrowserPreparationService(
                service.database, origin_policy
            ).prepare(
                job_key=args.job_key,
                page=page,
                platform=args.platform,
                answers=answers,
                application_language=args.application_language,
                cv_path=cv_path,
                candidate_email=args.candidate_email,
            )
            print(json.dumps(preparation.as_dict(), ensure_ascii=False, indent=2))
            return {
                BrowserPreparationStatus.PREPARED: 0,
                BrowserPreparationStatus.ALREADY_PREPARED: 0,
                BrowserPreparationStatus.BLOCKED: 20,
                BrowserPreparationStatus.AUTHENTICATION_REQUIRED: 30,
                BrowserPreparationStatus.CHALLENGE_REQUIRED: 31,
            }[preparation.status]
        finally:
            runtime.close()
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
        BrowserPreparationError,
        DatabaseError,
        EligibilityError,
        IdentityError,
        InvalidTransitionError,
        PlaywrightUnavailableError,
        SecretDetectedError,
        WorkflowError,
        OSError,
        ValueError,
    ) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
