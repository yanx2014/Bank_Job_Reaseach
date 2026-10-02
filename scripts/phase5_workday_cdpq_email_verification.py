from __future__ import annotations

import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlparse
from uuid import uuid4

from ats_automation.auth import (
    AuthPolicy,
    CredentialLookupStatus,
    MsalKeyringTokenProvider,
    OnePasswordCliInjector,
)
from ats_automation.browser.playwright_runtime import PlaywrightRuntime
from ats_automation.database import WorkflowDatabase
from ats_automation.enums import AccountState, VerificationState


APPROVAL_PHRASE = "APPROVE CDPQ EMAIL VERIFICATION"
REPORT_NAME = "phase5_workday_cdpq_email_verification.json"
JOB_KEY = "workday:cdpq:R04871"
ACCOUNT_KEY = "workday:cdpq"
WAIT_SECONDS = 180
POLL_SECONDS = 10
CHALLENGE_WAIT_SECONDS = 1800

ALLOWED_SENDER_DOMAINS = ("myworkday.com", "workday.com", "cdpq.com")
SUBJECT_MARKERS = (
    "verify",
    "verification",
    "vérification",
    "activate",
    "activation",
    "confirm",
    "confirmation",
    "workday",
)
LINK_MARKERS = ("verify", "verification", "confirm", "activate", "token")
SUCCESS_MARKERS = (
    "email address has been verified",
    "email has been verified",
    "email verified",
    "verification successful",
    "successfully verified",
    "account has been activated",
    "account activated",
)
FAILURE_MARKERS = (
    "verification link has expired",
    "link has expired",
    "invalid verification link",
    "unable to verify",
    "verification failed",
)


class VerificationGateError(RuntimeError):
    pass


class WorkdayVerificationMessageReader:
    """Select one authenticated message, then read only that message body."""

    _URL_PATTERN = re.compile(r"https://[^\s<>\"']+", re.IGNORECASE)
    _HREF_PATTERN = re.compile(
        r"href\s*=\s*[\"'](https://[^\"']+)[\"']", re.IGNORECASE
    )

    def __init__(
        self,
        token_provider,
        *,
        opener: Callable[..., Any] = urllib.request.urlopen,
        graph_base_url: str = "https://graph.microsoft.com/v1.0",
        timeout_seconds: int = 20,
    ) -> None:
        self._token_provider = token_provider
        self._opener = opener
        self._graph_base_url = graph_base_url.rstrip("/")
        self._timeout_seconds = timeout_seconds
        self._access_token: str | None = None
        self._last_scan_summary: dict[str, int] = {
            "messages_checked": 0,
            "allowed_sender": 0,
            "authenticated_sender": 0,
            "within_time_window": 0,
            "subject_match": 0,
        }

    def find_link(
        self,
        *,
        requested_after: datetime,
        exact_origin: str,
    ) -> tuple[str, str, str]:
        messages = self._message_metadata()
        self._last_scan_summary = self._scan_summary(messages, requested_after)
        candidates = [
            message
            for message in messages
            if self._matches_metadata(message, requested_after)
        ]
        if not candidates:
            raise VerificationGateError("verification_message_pending")
        if len(candidates) != 1:
            raise VerificationGateError("verification_message_ambiguous")

        message = candidates[0]
        message_id = str(message.get("id", "")).strip()
        if not message_id:
            raise VerificationGateError("verification_message_missing_id")
        body = self._message_body(message_id)
        links = self._verification_links(body, exact_origin)
        if len(links) != 1:
            category = "verification_link_missing" if not links else "verification_link_ambiguous"
            raise VerificationGateError(category)
        sender_domain = self._sender_domain(message)
        evidence_hash = hashlib.sha256(message_id.encode()).hexdigest()
        return links[0], evidence_hash, sender_domain

    def authorize(self) -> None:
        if self._access_token is None:
            self._access_token = self._token_provider.acquire_token()

    def safe_scan_summary(self) -> dict[str, int]:
        return dict(self._last_scan_summary)

    def _request_json(self, url: str) -> dict[str, Any]:
        if self._access_token is None:
            self._access_token = self._token_provider.acquire_token()
        request = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {self._access_token}",
                "Accept": "application/json",
                "Prefer": 'outlook.body-content-type="text"',
            },
        )
        try:
            with self._opener(request, timeout=self._timeout_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            raise VerificationGateError("outlook_graph_request_failed") from exc
        if not isinstance(payload, dict):
            raise VerificationGateError("outlook_graph_response_invalid")
        return payload

    def _message_metadata(self) -> list[dict[str, Any]]:
        query = urllib.parse.urlencode(
            {
                "$select": "id,subject,receivedDateTime,from,internetMessageHeaders",
                "$orderby": "receivedDateTime desc",
                "$top": "100",
            }
        )
        payload = self._request_json(
            f"{self._graph_base_url}/me/messages?{query}"
        )
        values = payload.get("value")
        if not isinstance(values, list):
            raise VerificationGateError("outlook_graph_response_invalid")
        return [value for value in values if isinstance(value, dict)]

    def _message_body(self, message_id: str) -> str:
        encoded = urllib.parse.quote(message_id, safe="")
        query = urllib.parse.urlencode({"$select": "id,body"})
        payload = self._request_json(
            f"{self._graph_base_url}/me/messages/{encoded}?{query}"
        )
        body = payload.get("body")
        if not isinstance(body, dict):
            raise VerificationGateError("verification_message_body_invalid")
        return str(body.get("content", ""))

    @classmethod
    def _scan_summary(
        cls, messages: list[dict[str, Any]], requested_after: datetime
    ) -> dict[str, int]:
        summary = {
            "messages_checked": len(messages),
            "allowed_sender": 0,
            "authenticated_sender": 0,
            "within_time_window": 0,
            "subject_match": 0,
        }
        for message in messages:
            sender_domain = cls._sender_domain(message)
            if not any(
                sender_domain == allowed or sender_domain.endswith("." + allowed)
                for allowed in ALLOWED_SENDER_DOMAINS
            ):
                continue
            summary["allowed_sender"] += 1
            if not cls._sender_authenticated(message):
                continue
            summary["authenticated_sender"] += 1
            received = cls._parse_datetime(str(message.get("receivedDateTime", "")))
            if (
                received is None
                or received < requested_after
                or received > datetime.now(UTC) + timedelta(minutes=2)
            ):
                continue
            summary["within_time_window"] += 1
            subject = " ".join(str(message.get("subject", "")).casefold().split())
            if any(marker in subject for marker in SUBJECT_MARKERS):
                summary["subject_match"] += 1
        return summary

    @classmethod
    def _matches_metadata(
        cls, message: dict[str, Any], requested_after: datetime
    ) -> bool:
        sender_domain = cls._sender_domain(message)
        if not any(
            sender_domain == allowed or sender_domain.endswith("." + allowed)
            for allowed in ALLOWED_SENDER_DOMAINS
        ):
            return False
        if not cls._sender_authenticated(message):
            return False
        received = cls._parse_datetime(str(message.get("receivedDateTime", "")))
        if received is None or received < requested_after or received > datetime.now(UTC) + timedelta(minutes=2):
            return False
        subject = " ".join(str(message.get("subject", "")).casefold().split())
        return any(marker in subject for marker in SUBJECT_MARKERS)

    @staticmethod
    def _sender_domain(message: dict[str, Any]) -> str:
        sender = message.get("from")
        if not isinstance(sender, dict):
            return ""
        address = sender.get("emailAddress")
        if not isinstance(address, dict):
            return ""
        value = str(address.get("address", "")).casefold()
        return value.rsplit("@", 1)[-1] if "@" in value else ""

    @staticmethod
    def _sender_authenticated(message: dict[str, Any]) -> bool:
        headers = message.get("internetMessageHeaders")
        if not isinstance(headers, list):
            return False
        auth = " ".join(
            str(header.get("value", ""))
            for header in headers
            if isinstance(header, dict)
            and str(header.get("name", "")).casefold() == "authentication-results"
        ).casefold()
        return bool(re.search(r"\bdmarc=pass\b", auth)) or (
            bool(re.search(r"\bspf=pass\b", auth))
            and bool(re.search(r"\bdkim=pass\b", auth))
        )

    @classmethod
    def _verification_links(cls, body: str, exact_origin: str) -> tuple[str, ...]:
        decoded = html.unescape(body)
        raw = cls._HREF_PATTERN.findall(decoded) + cls._URL_PATTERN.findall(decoded)
        links: list[str] = []
        for candidate in raw:
            link = candidate.rstrip(".,);]")
            if not any(marker in link.casefold() for marker in LINK_MARKERS):
                continue
            if not cls._link_allowed(link, exact_origin):
                continue
            if link not in links:
                links.append(link)
        return tuple(links)

    @staticmethod
    def _link_allowed(link: str, exact_origin: str) -> bool:
        parsed = urlparse(link)
        if parsed.scheme != "https" or not parsed.hostname:
            return False
        hostname = parsed.hostname.casefold()
        exact_host = (urlparse(exact_origin).hostname or "").casefold()
        allowed = (exact_host, "myworkday.com", "myworkdayjobs.com", "workday.com")
        return any(hostname == host or hostname.endswith("." + host) for host in allowed if host)

    @staticmethod
    def _parse_datetime(value: str) -> datetime | None:
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
        return parsed.astimezone(UTC) if parsed.tzinfo is not None else None


def _load_resolution(path: Path, exact_origin: str) -> tuple[dict[str, object], datetime]:
    if not path.is_file():
        raise RuntimeError("the successful CDPQ account-resolution report is missing")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if (
        payload.get("status") != "PASS"
        or payload.get("resolution") != "verification_required"
        or payload.get("exact_origin") != exact_origin
        or payload.get("account_created") is not True
        or payload.get("verification_required") is not True
        or payload.get("existing_account_detected") is not False
        or payload.get("application_submitted") is not False
        or payload.get("credential_secret_returned") is not False
    ):
        raise RuntimeError("the CDPQ account-resolution report is not a verification precondition")
    try:
        checked_at = datetime.fromisoformat(
            str(payload["checked_at_utc"]).replace("Z", "+00:00")
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise RuntimeError("the account-resolution timestamp is invalid") from exc
    if checked_at.tzinfo is None:
        raise RuntimeError("the account-resolution timestamp lacks a timezone")
    return payload, checked_at.astimezone(UTC)


def _verification_search_start(
    repo_root: Path, account_created_at: datetime
) -> tuple[datetime, bool]:
    default_start = account_created_at - timedelta(minutes=2)
    path = repo_root / "runtime" / "phase5_workday_cdpq_verification_resend.json"
    if not path.is_file():
        return default_start, False
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        observed = datetime.fromisoformat(
            str(payload["request_observed_at_utc"]).replace("Z", "+00:00")
        )
    except (KeyError, TypeError, ValueError, json.JSONDecodeError):
        return default_start, False
    if observed.tzinfo is None:
        return default_start, False
    if payload.get("status") != "PASS" or payload.get("resolution") not in {
        "verification_email_resent",
        "automatic_verification_request_detected",
    }:
        return default_start, False
    return observed.astimezone(UTC) - timedelta(minutes=2), True


def _challenge_present(page) -> bool:
    frames = page.locator(
        'iframe[src*="captcha" i], iframe[src*="recaptcha" i], '
        'iframe[src*="hcaptcha" i], iframe[src*="turnstile" i]'
    )
    try:
        if frames.count() > 0:
            return True
        text = page.locator("body").inner_text(timeout=5000).casefold()
    except Exception:
        return False
    return any(
        marker in text
        for marker in (
            "verify you are human",
            "i am not a robot",
            "je ne suis pas un robot",
            "security challenge",
        )
    )


def _open_and_confirm(page, link: str, exact_origin: str) -> str:
    if not WorkdayVerificationMessageReader._link_allowed(link, exact_origin):
        raise VerificationGateError("verification_link_origin_rejected")
    page.goto(link, wait_until="domcontentloaded")
    deadline = time.monotonic() + 45
    challenge_deadline: float | None = None
    challenge_announced = False
    while time.monotonic() < deadline or challenge_deadline is not None:
        if _challenge_present(page):
            if challenge_deadline is None:
                challenge_deadline = time.monotonic() + CHALLENGE_WAIT_SECONDS
            if not challenge_announced:
                print("")
                print("HIGH PRIORITY: CAPTCHA detected during CDPQ email verification.")
                print("Solve it in the visible browser; the Gate will resume automatically.")
                challenge_announced = True
            if time.monotonic() >= challenge_deadline:
                raise VerificationGateError("manual_captcha_timeout")
            time.sleep(1)
            continue
        if challenge_deadline is not None:
            challenge_deadline = None
            deadline = time.monotonic() + 45
            print("CAPTCHA cleared. Resuming verification confirmation.")

        parsed = urlparse(str(page.url))
        hostname = (parsed.hostname or "").casefold()
        if not WorkdayVerificationMessageReader._link_allowed(str(page.url), exact_origin):
            raise VerificationGateError("post_verification_origin_rejected")
        try:
            body = " ".join(page.locator("body").inner_text(timeout=5000).casefold().split())
        except Exception:
            body = ""
        if any(marker in body for marker in FAILURE_MARKERS):
            raise VerificationGateError("verification_rejected_by_workday")
        if any(marker in body for marker in SUCCESS_MARKERS):
            return hashlib.sha256(f"{hostname}{parsed.path}".encode()).hexdigest()
        if page.get_by_role("heading", name="My Information", exact=True).count() == 1:
            return hashlib.sha256(f"{hostname}{parsed.path}".encode()).hexdigest()
        time.sleep(1)
    raise VerificationGateError("verification_confirmation_not_observed")


def run_verification(repo_root: Path) -> dict[str, object]:
    try:
        from .phase5_workday_cdpq_acceptance import load_pilot
        from .phase5_workday_cdpq_password_recovery_probe import (
            _open_microsoft_device_authorization,
        )
    except ImportError:  # Direct script execution from the repository root.
        from phase5_workday_cdpq_acceptance import load_pilot
        from phase5_workday_cdpq_password_recovery_probe import (
            _open_microsoft_device_authorization,
        )

    pilot = load_pilot(repo_root / "config" / "workday_pilots.json")
    policy = AuthPolicy.from_file(repo_root / "config" / "auth_policy.json")
    _, account_created_at = _load_resolution(
        repo_root / "runtime" / "phase5_workday_cdpq_account_resolution.json",
        pilot.exact_origin,
    )
    message_search_start, used_resend_window = _verification_search_start(
        repo_root, account_created_at
    )

    database = WorkflowDatabase(repo_root / "runtime" / "ats_automation.db")
    database.initialize()
    account = database.get_account(ACCOUNT_KEY)
    if account is None or account.state is not AccountState.SECURE_HANDOFF:
        raise RuntimeError("the CDPQ account is not awaiting verified handoff")
    if account.exact_origin != pilot.exact_origin:
        raise RuntimeError("the CDPQ account origin changed")

    checks: dict[str, str] = {
        "account_resolution_precondition": "PASS",
        "database_secure_handoff": "PASS",
    }
    if used_resend_window:
        checks["verification_resend_window"] = "PASS"
    injector = OnePasswordCliInjector(
        allowed_alias_prefix=policy.credential_alias_prefix,
        service_account_env=policy.service_account_env,
    )
    lookup = injector.find_login_for_origin(pilot.exact_origin)
    if lookup.status is not CredentialLookupStatus.FOUND:
        raise RuntimeError("the finalized exact-origin CDPQ credential was not found")
    checks["onepassword_exact_origin_found"] = "PASS"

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
    reader = WorkdayVerificationMessageReader(token_provider)

    print("Waiting for Microsoft Graph authorization to complete...")
    reader.authorize()
    print("Microsoft Graph authorization: PASS")
    print("Searching for the authenticated CDPQ Workday verification message...")

    link = evidence_hash = sender_domain = ""
    deadline = time.monotonic() + WAIT_SECONDS
    pending_checks = 0
    while True:
        try:
            link, evidence_hash, sender_domain = reader.find_link(
                requested_after=message_search_start,
                exact_origin=pilot.exact_origin,
            )
            break
        except VerificationGateError as exc:
            if str(exc) != "verification_message_pending":
                raise
            if time.monotonic() >= deadline:
                summary = reader.safe_scan_summary()
                print(
                    "Mailbox metadata scan (secret-free): "
                    f"checked={summary['messages_checked']}, "
                    f"allowed_sender={summary['allowed_sender']}, "
                    f"authenticated_sender={summary['authenticated_sender']}, "
                    f"within_time_window={summary['within_time_window']}, "
                    f"subject_match={summary['subject_match']}."
                )
                raise
            pending_checks += 1
            print(
                "Verification message not visible yet; checking again "
                f"({pending_checks}, maximum wait {WAIT_SECONDS} seconds)."
            )
            time.sleep(POLL_SECONDS)
    checks["one_authenticated_message"] = "PASS"
    checks["one_allowlisted_verification_link"] = "PASS"

    profile = repo_root / "runtime" / "workday-cdpq-account-discovery-profile"
    runtime = PlaywrightRuntime.launch(
        user_data_dir=profile,
        headless=False,
        timeout_ms=30000,
    )
    try:
        page = runtime.active_native_page()
        browser_evidence_hash = _open_and_confirm(page, link, pilot.exact_origin)
    finally:
        runtime.close()
    checks["workday_verification_confirmed"] = "PASS"

    now = datetime.now(UTC).replace(microsecond=0)
    request_id = str(uuid4())
    database.save_verification_checkpoint(
        request_id=request_id,
        job_key=JOB_KEY,
        account_key=ACCOUNT_KEY,
        exact_origin=pilot.exact_origin,
        sender_domain=sender_domain,
        reference_hash=hashlib.sha256(
            f"workday-account-verification:{pilot.job_requisition_id}".encode()
        ).hexdigest(),
        requested_after=message_search_start.isoformat().replace("+00:00", "Z"),
        expires_at=(now + timedelta(minutes=policy.verification_ttl_minutes))
        .isoformat()
        .replace("+00:00", "Z"),
        state=VerificationState.COMPLETED,
        evidence_hash=hashlib.sha256(
            f"{evidence_hash}:{browser_evidence_hash}".encode()
        ).hexdigest(),
    )
    checks["secret_free_checkpoint"] = "PASS"

    report = {
        "schema_version": "1.0.0",
        "checked_at_utc": datetime.now(UTC).isoformat(),
        "status": "PASS",
        "platform": "Workday",
        "exact_origin": pilot.exact_origin,
        "job_requisition_id": pilot.job_requisition_id,
        "resolution": "email_verified",
        "verification_request_id_hash": hashlib.sha256(request_id.encode()).hexdigest(),
        "checks": checks,
        "credential_secret_read": False,
        "credential_secret_returned": False,
        "mailbox_identity_verified": True,
        "mail_body_read_locally": True,
        "mail_body_returned": False,
        "verification_material_returned": False,
        "verification_link_opened_locally": True,
        "password_reset": False,
        "account_created_again": False,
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
    print("Phase 5 Workday CDPQ controlled email verification")
    print("============================================================")
    print("This Gate reads only one strictly matched authenticated Workday email body.")
    print("It opens one allowlisted verification link in the local visible browser.")
    print("No code, link, token, password, or email content is printed or persisted.")
    print("It never submits a job application.")
    print("")
    approval = input(f"Type {APPROVAL_PHRASE} to continue: ").strip()
    if approval != APPROVAL_PHRASE:
        print("CANCELLED: The exact email-verification approval was not provided.")
        print("No Outlook message body was read and no verification link was opened.")
        return 2
    try:
        report = run_verification(repo_root)
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__}")
        if isinstance(exc, VerificationGateError):
            print(f"Failure category: {exc}")
        print("No application was submitted. Do not disclose verification material.")
        return 1

    print("")
    print("SUCCESS: CDPQ Workday email verification completed.")
    print(f"Resolution: {report['resolution']}")
    print("Microsoft mailbox identity: verified exactly")
    print("Authenticated Workday message selected: yes")
    print("Verification material returned: no")
    print("Credential secret returned: no")
    print("Application submitted: no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
