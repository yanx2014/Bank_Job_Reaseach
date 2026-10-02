from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol
from urllib.parse import urlparse

from .contracts import (
    AccountExistenceStatus,
    AuthOperationResult,
    AuthOperationStatus,
    PasswordRecoveryObservation,
    PasswordRecoveryProbeRequest,
    SecretInputSink,
    VerificationRequest,
)


class OutlookGraphError(RuntimeError):
    pass


class AccessTokenProvider(Protocol):
    def acquire_token(self) -> str: ...


class MsalKeyringTokenProvider:
    """Delegated Microsoft token provider with a DPAPI-encrypted MSAL cache."""

    def __init__(
        self,
        *,
        client_id: str,
        mailbox_account: str,
        authority: str = "https://login.microsoftonline.com/consumers",
        scopes: tuple[str, ...] = ("Mail.Read",),
        keyring_service: str = "ats-automation-msal-cache",
        cache_path: str | Path | None = None,
        device_prompt: Callable[[str], None] = print,
        device_flow_timeout_seconds: int = 300,
    ) -> None:
        self.client_id = client_id
        self.mailbox_account = mailbox_account
        self.authority = authority
        self.scopes = scopes
        self.keyring_service = keyring_service
        self.cache_path = Path(cache_path) if cache_path is not None else None
        self.device_prompt = device_prompt
        self.device_flow_timeout_seconds = device_flow_timeout_seconds

    def acquire_token(self) -> str:
        try:
            import msal
            from msal_extensions import build_encrypted_persistence
        except ImportError as exc:
            raise OutlookGraphError(
                "install the auth extra to use Microsoft Graph verification"
            ) from exc

        cache_location = self._cache_location()
        try:
            cache_location.parent.mkdir(parents=True, exist_ok=True)
            persistence = build_encrypted_persistence(str(cache_location))
            if not bool(getattr(persistence, "is_encrypted", False)):
                raise OutlookGraphError("Microsoft token-cache encryption is unavailable")
        except OutlookGraphError:
            raise
        except Exception as exc:
            raise OutlookGraphError(
                "the encrypted Microsoft token cache could not be initialized"
            ) from exc

        cache = msal.SerializableTokenCache()
        try:
            serialized = persistence.load() if persistence.exists() else ""
        except Exception as exc:
            self._quarantine_unreadable_cache(cache_location, exc)
            try:
                persistence = build_encrypted_persistence(str(cache_location))
            except Exception as rebuild_exc:
                raise OutlookGraphError(
                    "the encrypted Microsoft token cache could not be rebuilt"
                ) from rebuild_exc
            serialized = ""
        if serialized:
            cache.deserialize(serialized)
        app = msal.PublicClientApplication(
            self.client_id,
            authority=self.authority,
            token_cache=cache,
        )
        accounts = app.get_accounts(username=self.mailbox_account)
        selected_account = accounts[0] if accounts else None
        result = app.acquire_token_silent(self.scopes, account=selected_account)
        interactive_result = False
        if not result:
            flow = app.initiate_device_flow(scopes=list(self.scopes))
            if "user_code" not in flow or "message" not in flow:
                raise OutlookGraphError("Microsoft device authorization could not start")
            self.device_prompt(str(flow["message"]))
            deadline = time.monotonic() + self.device_flow_timeout_seconds
            result = app.acquire_token_by_device_flow(
                flow,
                exit_condition=lambda _flow: time.monotonic() >= deadline,
            )
            interactive_result = True
            if (
                isinstance(result, dict)
                and result.get("error") == "authorization_pending"
            ):
                raise OutlookGraphError("Microsoft device authorization timed out")
        if not isinstance(result, dict) or not result.get("access_token"):
            raise OutlookGraphError("Microsoft delegated authorization failed")
        if interactive_result:
            authorized_account = self._authorized_account(result)
            if authorized_account.casefold() != self.mailbox_account.casefold():
                raise OutlookGraphError(
                    "Microsoft authorized a different mailbox; token was rejected"
                )
        elif selected_account is None or str(
            selected_account.get("username", "")
        ).casefold() != self.mailbox_account.casefold():
            raise OutlookGraphError(
                "cached Microsoft authorization does not match the approved mailbox"
            )
        if cache.has_state_changed:
            try:
                persistence.save(cache.serialize())
            except Exception as exc:
                raise OutlookGraphError(
                    "the encrypted Microsoft token cache could not be stored"
                ) from exc
        return str(result["access_token"])

    def _cache_location(self) -> Path:
        if self.cache_path is not None:
            return self.cache_path
        base = os.environ.get("LOCALAPPDATA")
        if base:
            root = Path(base)
        else:
            root = Path.home() / ".local" / "share"
        identity = (
            f"{self.keyring_service}|{self.client_id}|{self.mailbox_account.casefold()}"
        )
        suffix = hashlib.sha256(identity.encode()).hexdigest()[:16]
        return root / "ATSAutomation" / f"msal-token-cache-{suffix}.bin"

    @staticmethod
    def _quarantine_unreadable_cache(cache_location: Path, cause: Exception) -> None:
        del cause
        if not cache_location.exists():
            return
        timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        backup = cache_location.with_name(
            f"{cache_location.name}.unreadable-{timestamp}"
        )
        try:
            cache_location.replace(backup)
        except Exception as exc:
            raise OutlookGraphError(
                "the unreadable encrypted Microsoft token cache could not be quarantined"
            ) from exc

    @staticmethod
    def _authorized_account(result: dict[str, Any]) -> str:
        claims = result.get("id_token_claims")
        if not isinstance(claims, dict):
            raise OutlookGraphError(
                "Microsoft authorization identity could not be verified"
            )
        for claim in ("preferred_username", "email", "upn"):
            value = str(claims.get(claim, "")).strip()
            if value:
                return value
        raise OutlookGraphError("Microsoft authorization identity could not be verified")


class GraphOutlookVerificationResolver:
    _CODE_PATTERN = re.compile(r"(?<!\d)(\d{6,8})(?!\d)")
    _URL_PATTERN = re.compile(r"https://[^\s<>\"']+", re.IGNORECASE)
    _LINK_MARKERS = ("verify", "confirm", "activate", "magic", "token", "reset")

    def __init__(
        self,
        token_provider: AccessTokenProvider,
        *,
        graph_base_url: str = "https://graph.microsoft.com/v1.0",
        timeout_seconds: int = 20,
        opener: Callable[..., Any] = urllib.request.urlopen,
    ) -> None:
        self.token_provider = token_provider
        self.graph_base_url = graph_base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self._opener = opener

    def resolve(
        self, request: VerificationRequest, sink: SecretInputSink
    ) -> AuthOperationResult:
        if request.mailbox_account.casefold() != "yann.brou222@outlook.com":
            return self._blocked("mailbox account is not the approved Outlook address")
        if datetime.fromisoformat(request.expires_at.replace("Z", "+00:00")) <= datetime.now(UTC):
            return AuthOperationResult(
                AuthOperationStatus.EXPIRED,
                True,
                "verification request expired",
            )

        messages = self._messages()
        matches = [message for message in messages if self._matches(message, request)]
        if not matches:
            return AuthOperationResult(
                AuthOperationStatus.PENDING,
                False,
                "no matching verification message is available yet",
            )
        if len(matches) != 1:
            return AuthOperationResult(
                AuthOperationStatus.AMBIGUOUS,
                True,
                "multiple messages match the restricted verification request",
            )

        message = matches[0]
        content = self._message_content(message)
        codes = tuple(dict.fromkeys(self._CODE_PATTERN.findall(content)))
        evidence_hash = self._evidence_hash(str(message.get("id", "")))
        if len(codes) == 1:
            sink.enter_verification_code(codes[0])
            return AuthOperationResult(
                AuthOperationStatus.VERIFICATION_MATERIAL_ENTERED,
                False,
                "one matching verification code was entered locally",
                evidence_hash,
            )
        if len(codes) > 1:
            return AuthOperationResult(
                AuthOperationStatus.AMBIGUOUS,
                True,
                "the matching message contains multiple possible codes",
                evidence_hash,
            )

        links = tuple(
            dict.fromkeys(
                link.rstrip(".,);")
                for link in self._URL_PATTERN.findall(content)
                if any(marker in link.casefold() for marker in self._LINK_MARKERS)
            )
        )
        safe_links = tuple(link for link in links if self._link_allowed(link, request))
        if len(safe_links) == 1 and len(links) == 1:
            sink.navigate_verification_link(safe_links[0])
            return AuthOperationResult(
                AuthOperationStatus.VERIFICATION_MATERIAL_ENTERED,
                False,
                "one allowlisted verification link was opened locally",
                evidence_hash,
            )
        return AuthOperationResult(
            AuthOperationStatus.USER_ACTION_REQUIRED,
            True,
            "verification material was absent, ambiguous, or outside the link allowlist",
            evidence_hash,
        )

    def _messages(self) -> list[dict[str, Any]]:
        token = self.token_provider.acquire_token()
        query = urllib.parse.urlencode(
            {
                "$select": (
                    "id,subject,receivedDateTime,from,body,internetMessageHeaders"
                ),
                "$orderby": "receivedDateTime desc",
                "$top": "50",
            }
        )
        url = f"{self.graph_base_url}/me/mailFolders/inbox/messages?{query}"
        request = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "Prefer": 'outlook.body-content-type="text"',
            },
        )
        try:
            with self._opener(request, timeout=self.timeout_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            raise OutlookGraphError("Microsoft Graph mailbox request failed") from exc
        values = payload.get("value") if isinstance(payload, dict) else None
        if not isinstance(values, list):
            raise OutlookGraphError("Microsoft Graph returned an unexpected response")
        return [item for item in values if isinstance(item, dict)]

    @staticmethod
    def _matches(message: dict[str, Any], request: VerificationRequest) -> bool:
        sender = (
            message.get("from", {}).get("emailAddress", {}).get("address", "")
            if isinstance(message.get("from"), dict)
            else ""
        )
        sender_domain = sender.rsplit("@", 1)[-1].casefold() if "@" in sender else ""
        expected = request.sender_domain.casefold().lstrip(".")
        if not (sender_domain == expected or sender_domain.endswith("." + expected)):
            return False
        if not GraphOutlookVerificationResolver._sender_authenticated(message):
            return False
        received = GraphOutlookVerificationResolver._parse_datetime(
            str(message.get("receivedDateTime", ""))
        )
        requested_after = GraphOutlookVerificationResolver._parse_datetime(
            request.requested_after
        )
        expires_at = GraphOutlookVerificationResolver._parse_datetime(request.expires_at)
        if received is None or requested_after is None or expires_at is None:
            return False
        if received < requested_after or received > expires_at:
            return False
        haystack = (
            str(message.get("subject", ""))
            + " "
            + GraphOutlookVerificationResolver._message_content(message)
        ).casefold()
        return request.reference_token.casefold() in haystack

    @staticmethod
    def _message_content(message: dict[str, Any]) -> str:
        body = message.get("body", {})
        return str(body.get("content", "")) if isinstance(body, dict) else ""

    @staticmethod
    def _sender_authenticated(message: dict[str, Any]) -> bool:
        raw_headers = message.get("internetMessageHeaders", [])
        if not isinstance(raw_headers, list):
            return False
        authentication_results = " ".join(
            str(header.get("value", ""))
            for header in raw_headers
            if isinstance(header, dict)
            and str(header.get("name", "")).casefold() == "authentication-results"
        ).casefold()
        dmarc_passed = bool(re.search(r"\bdmarc=pass\b", authentication_results))
        spf_passed = bool(re.search(r"\bspf=pass\b", authentication_results))
        dkim_passed = bool(re.search(r"\bdkim=pass\b", authentication_results))
        return dmarc_passed or (spf_passed and dkim_passed)

    @staticmethod
    def _link_allowed(link: str, request: VerificationRequest) -> bool:
        parsed = urlparse(link)
        if parsed.scheme != "https" or not parsed.hostname:
            return False
        origin_host = urlparse(request.exact_origin).hostname or ""
        allowed = {
            origin_host.casefold(),
            *(host.casefold() for host in request.allowed_link_hosts),
        }
        hostname = parsed.hostname.casefold()
        return any(hostname == host or hostname.endswith("." + host) for host in allowed if host)

    @staticmethod
    def _evidence_hash(message_id: str) -> str:
        return hashlib.sha256(message_id.encode()).hexdigest()[:24]

    @staticmethod
    def _parse_datetime(value: str) -> datetime | None:
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
        if parsed.tzinfo is None:
            return None
        return parsed

    @staticmethod
    def _blocked(reason: str) -> AuthOperationResult:
        return AuthOperationResult(AuthOperationStatus.BLOCKED, True, reason)


class GraphOutlookPasswordRecoveryProbe:
    """Observe authenticated reset-message metadata without reading its body."""

    def __init__(
        self,
        token_provider: AccessTokenProvider,
        *,
        graph_base_url: str = "https://graph.microsoft.com/v1.0",
        timeout_seconds: int = 20,
        opener: Callable[..., Any] = urllib.request.urlopen,
    ) -> None:
        self.token_provider = token_provider
        self.graph_base_url = graph_base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self._opener = opener

    def observe(
        self, request: PasswordRecoveryProbeRequest
    ) -> PasswordRecoveryObservation:
        if request.mailbox_account.casefold() != "yann.brou222@outlook.com":
            return PasswordRecoveryObservation(
                AccountExistenceStatus.BLOCKED,
                True,
                "mailbox account is not the approved Outlook address",
            )
        requested_after = GraphOutlookVerificationResolver._parse_datetime(
            request.requested_after
        )
        expires_at = GraphOutlookVerificationResolver._parse_datetime(
            request.expires_at
        )
        if requested_after is None or expires_at is None:
            return PasswordRecoveryObservation(
                AccountExistenceStatus.BLOCKED,
                True,
                "password-recovery observation window is invalid",
            )

        matches = [
            message
            for message in self._messages()
            if self._matches(
                message,
                request,
                requested_after=requested_after,
                expires_at=expires_at,
            )
        ]
        if not matches:
            return PasswordRecoveryObservation(
                AccountExistenceStatus.NOT_PROVEN,
                False,
                "no unique authenticated recovery message was observed in the allowed window",
            )
        if len(matches) != 1:
            return PasswordRecoveryObservation(
                AccountExistenceStatus.AMBIGUOUS,
                True,
                "multiple authenticated recovery messages matched the allowed window",
            )
        return PasswordRecoveryObservation(
            AccountExistenceStatus.EXISTING_ACCOUNT,
            False,
            "one authenticated recovery message proves that the ATS account exists",
            GraphOutlookVerificationResolver._evidence_hash(
                str(matches[0].get("id", ""))
            ),
        )

    def _messages(self) -> list[dict[str, Any]]:
        token = self.token_provider.acquire_token()
        query = urllib.parse.urlencode(
            {
                "$select": "id,subject,receivedDateTime,from,internetMessageHeaders",
                "$orderby": "receivedDateTime desc",
                "$top": "50",
            }
        )
        url = f"{self.graph_base_url}/me/mailFolders/inbox/messages?{query}"
        http_request = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
            },
        )
        try:
            with self._opener(http_request, timeout=self.timeout_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            raise OutlookGraphError("Microsoft Graph mailbox request failed") from exc
        values = payload.get("value") if isinstance(payload, dict) else None
        if not isinstance(values, list):
            raise OutlookGraphError("Microsoft Graph returned an unexpected response")
        return [item for item in values if isinstance(item, dict)]

    @staticmethod
    def _matches(
        message: dict[str, Any],
        request: PasswordRecoveryProbeRequest,
        *,
        requested_after: datetime,
        expires_at: datetime,
    ) -> bool:
        sender = (
            message.get("from", {}).get("emailAddress", {}).get("address", "")
            if isinstance(message.get("from"), dict)
            else ""
        )
        sender_domain = sender.rsplit("@", 1)[-1].casefold() if "@" in sender else ""
        allowed_domains = tuple(
            domain.casefold().lstrip(".") for domain in request.sender_domains
        )
        if not any(
            sender_domain == domain or sender_domain.endswith("." + domain)
            for domain in allowed_domains
            if domain
        ):
            return False
        if not GraphOutlookVerificationResolver._sender_authenticated(message):
            return False
        received = GraphOutlookVerificationResolver._parse_datetime(
            str(message.get("receivedDateTime", ""))
        )
        if received is None or received < requested_after or received > expires_at:
            return False
        subject = str(message.get("subject", "")).casefold()
        markers = tuple(marker.casefold() for marker in request.subject_markers if marker)
        return any(marker in subject for marker in markers)
