from __future__ import annotations

import argparse
import getpass
import json
import os
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from .browser import (
    BrowserPolicy,
    BrowserPreparationError,
    BrowserPreparationService,
    BrowserPreparationStatus,
    CaptchaNotice,
    OriginPolicy,
    PlaywrightRuntime,
    PlaywrightUnavailableError,
    notify_manual_captcha,
    reconcile_page,
    wait_for_manual_captcha,
)
from .auth import (
    AuthPolicy,
    GraphOutlookVerificationResolver,
    MsalKeyringTokenProvider,
    OnePasswordCliInjector,
    OnePasswordError,
    OutlookGraphError,
    PlaywrightSecretInputSink,
    SecureAuthError,
    SecureAuthService,
    SecureInputError,
)
from .database import DatabaseError, WorkflowDatabase
from .eligibility import EligibilityEngine, EligibilityError, EligibilityPolicy, JobPosting
from .enums import AccountState, ApplicationState, AuthAction
from .idempotency import IdentityError
from .models import AccountMetadata, JobOffer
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

    account = commands.add_parser(
        "register-account", help="store non-secret ATS account metadata"
    )
    account.add_argument("--account-key", required=True)
    account.add_argument("--platform", required=True)
    account.add_argument("--origin", required=True)
    account.add_argument("--employer", required=True)
    account.add_argument("--identifier-hint", required=True)
    account.add_argument("--credential-alias", required=True)

    auth_check = commands.add_parser(
        "auth-provider-check", help="check local Phase 4 provider readiness"
    )
    auth_check.add_argument("--auth-policy", default="config/auth_policy.json")

    auth_store_token = commands.add_parser(
        "auth-store-1password-token",
        help="store the 1Password service-account token in the OS keyring",
    )
    auth_store_token.add_argument("--auth-policy", default="config/auth_policy.json")

    auth_request = commands.add_parser(
        "auth-request-action", help="request one-use account creation or reset approval"
    )
    auth_request.add_argument("--job-key", required=True)
    auth_request.add_argument("--account-key", required=True)
    auth_request.add_argument(
        "--action", required=True, choices=[item.value for item in AuthAction]
    )
    auth_request.add_argument("--ttl-minutes", type=int)
    auth_request.add_argument("--auth-policy", default="config/auth_policy.json")

    auth_approve = commands.add_parser(
        "auth-approve-action", help="approve one pending Phase 4 action"
    )
    auth_approve.add_argument("--approval-id", required=True)

    auth_consume = commands.add_parser(
        "auth-consume-action", help="consume one approved account action"
    )
    auth_consume.add_argument("--approval-id", required=True)
    auth_consume.add_argument("--job-key", required=True)
    auth_consume.add_argument("--account-key", required=True)
    auth_consume.add_argument(
        "--action", required=True, choices=[item.value for item in AuthAction]
    )
    auth_consume.add_argument("--page-url", required=True)

    auth_sign_in = commands.add_parser(
        "auth-sign-in", help="enter an existing ATS credential through 1Password"
    )
    _add_secure_browser_arguments(auth_sign_in)

    auth_verify = commands.add_parser(
        "auth-verify-outlook", help="resolve one restricted Outlook verification challenge"
    )
    _add_secure_browser_arguments(auth_verify)
    auth_verify.add_argument("--sender-domain", required=True)
    auth_verify.add_argument("--reference", required=True)
    auth_verify.add_argument("--allowed-link-host", action="append", default=[])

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


def _add_secure_browser_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--job-key", required=True)
    parser.add_argument("--account-key", required=True)
    parser.add_argument("--url", required=True)
    parser.add_argument("--browser-policy", default="config/browser_policy.json")
    parser.add_argument("--auth-policy", default="config/auth_policy.json")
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


def _exact_https_origin(value: str) -> str:
    parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.hostname:
        raise SecureAuthError("ATS account origin must use HTTPS")
    origin = f"{parsed.scheme}://{parsed.netloc}"
    if value.rstrip("/") != origin:
        raise SecureAuthError("ATS account origin must not contain a path, query, or fragment")
    return origin


def _origin_policy(policy: BrowserPolicy) -> OriginPolicy:
    return OriginPolicy(
        allowed_origins=policy.allowed_origins,
        allowed_host_suffixes=policy.allowed_host_suffixes,
    )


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
            headless=not (args.headed or policy.headed_by_default),
            timeout_ms=policy.timeout_ms,
            runtime_engine=policy.runtime_engine,
        )
        try:
            page = runtime.active_page()
            page.navigate(args.url)
            origin_policy = _origin_policy(policy)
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
                if challenge == "captcha":
                    notice = CaptchaNotice.from_page(
                        job_key="browser-inspection",
                        ats_name=args.platform,
                        page_url=page.url,
                    )
                    notify_manual_captcha(notice, desktop=policy.notify_on_captcha)
                    cleared = wait_for_manual_captcha(
                        runtime.active_native_page(),
                        timeout_seconds=policy.manual_captcha_timeout_seconds,
                        poll_interval_seconds=policy.captcha_poll_interval_seconds,
                    )
                    challenge = page.challenge_category() if cleared else "captcha"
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
            preparation_service = BrowserPreparationService(service.database, origin_policy)
            preparation = preparation_service.prepare(
                job_key=args.job_key,
                page=page,
                platform=args.platform,
                answers=answers,
                application_language=args.application_language,
                cv_path=cv_path,
                candidate_email=args.candidate_email,
            )
            if (
                preparation.status is BrowserPreparationStatus.CHALLENGE_REQUIRED
                and preparation.challenge_category == "captcha"
            ):
                notice = CaptchaNotice.from_page(
                    job_key=args.job_key,
                    ats_name=args.platform,
                    page_url=page.url,
                )
                notify_manual_captcha(notice, desktop=policy.notify_on_captcha)
                if wait_for_manual_captcha(
                    runtime.active_native_page(),
                    timeout_seconds=policy.manual_captcha_timeout_seconds,
                    poll_interval_seconds=policy.captcha_poll_interval_seconds,
                ):
                    preparation = preparation_service.prepare(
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
    elif args.command == "register-account":
        if args.identifier_hint.casefold() != "yann.brou222@outlook.com":
            raise SecureAuthError("only the approved Outlook address may identify ATS accounts")
        origin = _exact_https_origin(args.origin)
        service.database.upsert_account(
            args.account_key,
            AccountMetadata(
                ats_platform=args.platform,
                exact_origin=origin,
                employer=args.employer,
                account_identifier_hint=args.identifier_hint,
                credential_alias=args.credential_alias,
                state=AccountState.UNKNOWN,
                verification_channel="outlook",
            ),
        )
        print(json.dumps({"account_key": args.account_key, "stored": True}))
    elif args.command == "auth-provider-check":
        policy = AuthPolicy.from_file(args.auth_policy)
        injector = OnePasswordCliInjector(
            allowed_alias_prefix=policy.credential_alias_prefix,
            service_account_env=policy.service_account_env,
        )
        op_ready, op_reason = injector.readiness()
        graph_client_ready = bool(os.environ.get(policy.graph_client_id_env))
        print(
            json.dumps(
                {
                    "onepassword_ready": op_ready,
                    "onepassword_reason": op_reason,
                    "graph_client_id_ready": graph_client_ready,
                    "mailbox_account": policy.mailbox_account,
                    "secrets_returned": False,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0 if op_ready and graph_client_ready else 30
    elif args.command == "auth-store-1password-token":
        policy = AuthPolicy.from_file(args.auth_policy)
        injector = OnePasswordCliInjector(
            allowed_alias_prefix=policy.credential_alias_prefix,
            service_account_env=policy.service_account_env,
        )
        token = getpass.getpass("1Password service-account token: ")
        try:
            injector.store_service_token(token)
        finally:
            token = ""
        print("Stored the service-account token in the OS credential store")
    elif args.command == "auth-request-action":
        policy = AuthPolicy.from_file(args.auth_policy)
        ttl = args.ttl_minutes or policy.action_approval_ttl_minutes
        approval_id = SecureAuthService(service.database).request_action(
            job_key=args.job_key,
            account_key=args.account_key,
            action=AuthAction(args.action),
            ttl_minutes=ttl,
        )
        print(json.dumps({"approval_id": approval_id, "status": "pending"}))
    elif args.command == "auth-approve-action":
        SecureAuthService(service.database).approve_action(args.approval_id)
        print(json.dumps({"approval_id": args.approval_id, "status": "approved"}))
    elif args.command == "auth-consume-action":
        SecureAuthService(service.database).consume_action(
            approval_id=args.approval_id,
            job_key=args.job_key,
            account_key=args.account_key,
            action=AuthAction(args.action),
            page_url=args.page_url,
        )
        print(json.dumps({"approval_id": args.approval_id, "status": "consumed"}))
    elif args.command in {"auth-sign-in", "auth-verify-outlook"}:
        browser_policy = BrowserPolicy.from_file(args.browser_policy)
        auth_policy = AuthPolicy.from_file(args.auth_policy)
        runtime = PlaywrightRuntime.launch(
            user_data_dir=browser_policy.user_data_dir,
            headless=not (args.headed or browser_policy.headed_by_default),
            timeout_ms=browser_policy.timeout_ms,
            runtime_engine=browser_policy.runtime_engine,
        )
        try:
            native_page = runtime.active_native_page()
            native_page.goto(args.url, wait_until="domcontentloaded")
            sink = PlaywrightSecretInputSink(native_page, _origin_policy(browser_policy))
            auth_service = SecureAuthService(service.database)
            if args.command == "auth-sign-in":
                injector = OnePasswordCliInjector(
                    allowed_alias_prefix=auth_policy.credential_alias_prefix,
                    service_account_env=auth_policy.service_account_env,
                )
                result = auth_service.secure_sign_in(
                    job_key=args.job_key,
                    account_key=args.account_key,
                    page_url=args.url,
                    injector=injector,
                    sink=sink,
                )
                print(json.dumps(result.as_dict(), ensure_ascii=False, indent=2))
                return 0
            client_id = os.environ.get(auth_policy.graph_client_id_env, "")
            if not client_id:
                raise SecureAuthError(
                    f"{auth_policy.graph_client_id_env} is not set in the local environment"
                )
            token_provider = MsalKeyringTokenProvider(
                client_id=client_id,
                mailbox_account=auth_policy.mailbox_account,
                authority=auth_policy.graph_authority,
                scopes=auth_policy.graph_scopes,
            )
            resolver = GraphOutlookVerificationResolver(token_provider)
            request_id, result = auth_service.resolve_verification(
                job_key=args.job_key,
                account_key=args.account_key,
                page_url=args.url,
                mailbox_account=auth_policy.mailbox_account,
                sender_domain=args.sender_domain,
                reference_token=args.reference,
                resolver=resolver,
                sink=sink,
                lookback_minutes=auth_policy.verification_lookback_minutes,
                ttl_minutes=auth_policy.verification_ttl_minutes,
                allowed_link_hosts=tuple(args.allowed_link_host),
            )
            print(
                json.dumps(
                    {"request_id": request_id, **result.as_dict()},
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0 if not result.requires_user_action else 30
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
        OnePasswordError,
        OutlookGraphError,
        PlaywrightUnavailableError,
        SecretDetectedError,
        SecureAuthError,
        SecureInputError,
        WorkflowError,
        OSError,
        ValueError,
    ) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
