from __future__ import annotations

import os
import json
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any
from uuid import uuid4
from urllib.parse import urlparse

from .contracts import GeneratedCredentialSink, SecretInputSink


class OnePasswordError(RuntimeError):
    pass


class CredentialLookupStatus(StrEnum):
    FOUND = "found"
    NOT_FOUND = "not_found"
    PROVIDER_UNAVAILABLE = "provider_unavailable"
    AMBIGUOUS = "ambiguous"


@dataclass(frozen=True, slots=True)
class CredentialLookupResult:
    status: CredentialLookupStatus
    safe_reason: str
    credential_alias: str = ""
    match_count: int = 0


class OnePasswordCliInjector:
    """Resolve two 1Password fields and inject them without returning either value."""

    def __init__(
        self,
        *,
        allowed_alias_prefix: str = "op://Job Applications/",
        service_account_env: str = "OP_SERVICE_ACCOUNT_TOKEN",
        keyring_service: str = "ats-automation-1password",
        keyring_username: str = "service-account-token",
        command_timeout_seconds: int = 20,
        runner: Callable[..., Any] = subprocess.run,
    ) -> None:
        self.allowed_alias_prefix = allowed_alias_prefix.rstrip("/") + "/"
        self.service_account_env = service_account_env
        self.keyring_service = keyring_service
        self.keyring_username = keyring_username
        self.command_timeout_seconds = command_timeout_seconds
        self._runner = runner

    def readiness(self) -> tuple[bool, str]:
        if shutil.which("op") is None:
            return False, "1Password CLI is not installed or is not on PATH"
        if not self._service_token():
            return False, "1Password service-account token is not available in the OS keyring"
        return True, "1Password CLI and service-account credential are available"

    def store_service_token(self, token: str) -> None:
        if not token.strip():
            raise OnePasswordError("service-account token cannot be empty")
        try:
            import keyring
        except ImportError as exc:
            raise OnePasswordError("install the auth extra to use the OS keyring") from exc
        try:
            keyring.set_password(self.keyring_service, self.keyring_username, token.strip())
        except Exception as exc:
            raise OnePasswordError("the OS keyring could not store the token") from exc

    def inject(self, credential_alias: str, sink: SecretInputSink) -> None:
        self._assert_alias(credential_alias)
        ready, reason = self.readiness()
        if not ready:
            raise OnePasswordError(reason)
        username = self._read(f"{credential_alias.rstrip('/')}/username")
        password = self._read(f"{credential_alias.rstrip('/')}/password")
        try:
            if not username or not password:
                raise OnePasswordError("credential item has an empty username or password")
            sink.enter_credentials(username, password)
        finally:
            username = ""
            password = ""

    def find_login_for_origin(
        self,
        exact_origin: str,
        *,
        vault: str = "Job Applications",
    ) -> CredentialLookupResult:
        """Find one Login by website origin without requesting secret fields."""
        ready, reason = self.readiness()
        if not ready:
            return CredentialLookupResult(
                CredentialLookupStatus.PROVIDER_UNAVAILABLE,
                reason,
            )
        expected_origin = self._validated_origin(exact_origin)
        listing = self._run_command(
            [
                "op",
                "item",
                "list",
                "--categories=Login",
                f"--vault={vault}",
                "--format=json",
            ],
            failure="1Password could not list credential metadata",
        )
        try:
            items = json.loads(listing.stdout)
        except (TypeError, json.JSONDecodeError) as exc:
            raise OnePasswordError("1Password returned invalid item metadata") from exc
        if not isinstance(items, list):
            raise OnePasswordError("1Password item metadata must be a list")

        matches: list[str] = []
        for item in items:
            if not isinstance(item, dict) or not str(item.get("id", "")).strip():
                continue
            item_id = str(item["id"]).strip()
            details = self._run_command(
                [
                    "op",
                    "item",
                    "get",
                    item_id,
                    f"--vault={vault}",
                    "--format=json",
                ],
                failure="1Password could not read credential metadata",
            )
            try:
                metadata = json.loads(details.stdout)
            except (TypeError, json.JSONDecodeError) as exc:
                raise OnePasswordError("1Password returned invalid login metadata") from exc
            urls = metadata.get("urls", []) if isinstance(metadata, dict) else []
            for entry in urls if isinstance(urls, list) else []:
                href = str(entry.get("href", "")) if isinstance(entry, dict) else ""
                try:
                    candidate_origin = self._validated_origin(href)
                except OnePasswordError:
                    continue
                if candidate_origin == expected_origin:
                    matches.append(item_id)
                    break

        if not matches:
            return CredentialLookupResult(
                CredentialLookupStatus.NOT_FOUND,
                "no exact-origin credential is registered in the dedicated vault",
            )
        if len(matches) > 1:
            return CredentialLookupResult(
                CredentialLookupStatus.AMBIGUOUS,
                "multiple exact-origin credentials require reconciliation",
                match_count=len(matches),
            )
        alias = f"op://{vault}/{matches[0]}"
        self._assert_alias(alias)
        return CredentialLookupResult(
            CredentialLookupStatus.FOUND,
            "one exact-origin credential is registered in the dedicated vault",
            credential_alias=alias,
            match_count=1,
        )

    def count_login_items_by_alias(
        self,
        credential_alias: str,
    ) -> int:
        """Count active Login items by exact vault/title using list metadata only."""
        self._assert_alias(credential_alias)
        self._ensure_ready()
        vault, item = self._alias_parts(credential_alias)
        listing = self._run_command(
            [
                "op",
                "item",
                "list",
                "--categories=Login",
                f"--vault={vault}",
                "--format=json",
            ],
            failure="1Password could not list credential metadata",
        )
        try:
            items = json.loads(listing.stdout)
        except (TypeError, json.JSONDecodeError) as exc:
            raise OnePasswordError("1Password returned invalid item metadata") from exc
        if not isinstance(items, list):
            raise OnePasswordError("1Password item metadata must be a list")
        return sum(
            1
            for entry in items
            if isinstance(entry, dict)
            and str(entry.get("title", "")).strip() == item
        )

    def probe_write_and_archive(
        self,
        *,
        vault: str = "Job Applications",
    ) -> str:
        """Create and archive a uniquely named test Login without exposing its fields."""
        self._ensure_ready()
        allowed_vault = self.allowed_alias_prefix.removeprefix("op://").rstrip("/")
        if vault != allowed_vault:
            raise OnePasswordError("write probe is restricted to the dedicated vault")
        title = f"ATS Automation Write Probe {uuid4().hex}"
        try:
            self._run_command_quiet(
                [
                    "op",
                    "item",
                    "create",
                    "--category=Login",
                    f"--title={title}",
                    f"--vault={vault}",
                    "username=permission-probe@example.invalid",
                    "--generate-password=letters,digits,symbols,32",
                ],
                failure="1Password write probe could not create a temporary Login",
            )
        except OnePasswordError:
            return "create_failed"
        try:
            self._run_command_quiet(
                [
                    "op",
                    "item",
                    "delete",
                    title,
                    f"--vault={vault}",
                    "--archive",
                ],
                failure="1Password write probe could not archive its temporary Login",
            )
        except OnePasswordError:
            return "archive_failed"
        return "passed"

    def create_and_inject(
        self,
        *,
        credential_alias: str,
        exact_origin: str,
        login_identifier: str,
        sink: GeneratedCredentialSink,
    ) -> None:
        """Create a provisional Login without a website and fill the live form.

        The exact ATS origin is attached only after the browser proves that the
        account was created. This prevents an unconfirmed credential from being
        discovered later as a valid exact-origin login.
        """
        self._ensure_ready()
        vault, item = self._alias_parts(credential_alias)
        parsed_origin = urlparse(exact_origin)
        if (
            parsed_origin.scheme.casefold() != "https"
            or not parsed_origin.hostname
            or parsed_origin.username is not None
            or parsed_origin.password is not None
            or parsed_origin.path not in {"", "/"}
            or parsed_origin.query
            or parsed_origin.fragment
        ):
            raise OnePasswordError("credential website must use HTTPS")
        if not login_identifier.strip():
            raise OnePasswordError("login identifier cannot be empty")
        self._run_command(
            [
                "op",
                "item",
                "create",
                "--category=Login",
                f"--title={item}",
                f"--vault={vault}",
                f"username={login_identifier}",
                "--generate-password=letters,digits,symbols,32",
            ],
            failure="1Password could not create the credential item",
        )
        self._inject_generated(
            credential_alias,
            sink,
            identifier_required=True,
        )

    def finalize_created_credential(
        self,
        *,
        credential_alias: str,
        exact_origin: str,
    ) -> None:
        """Attach the exact website only after confirmed ATS account creation."""
        self._ensure_ready()
        vault, item = self._alias_parts(credential_alias)
        origin = self._validated_origin(exact_origin)
        self._run_command(
            [
                "op",
                "item",
                "edit",
                item,
                f"--vault={vault}",
                f"url={origin}",
            ],
            failure="1Password could not finalize the credential website",
        )

    def discard_created_credential(
        self,
        *,
        credential_alias: str,
    ) -> None:
        """Archive the provisional Login when the ATS proves an account exists."""
        self._ensure_ready()
        vault, item = self._alias_parts(credential_alias)
        self._run_command(
            [
                "op",
                "item",
                "delete",
                item,
                f"--vault={vault}",
                "--archive",
            ],
            failure="1Password could not archive the provisional credential",
        )

    def rotate_and_inject(
        self,
        *,
        credential_alias: str,
        sink: GeneratedCredentialSink,
    ) -> None:
        """Rotate a Login password in 1Password and fill the reset form directly."""
        self._ensure_ready()
        vault, item = self._alias_parts(credential_alias)
        self._run_command(
            [
                "op",
                "item",
                "edit",
                item,
                f"--vault={vault}",
                "--generate-password=letters,digits,symbols,32",
            ],
            failure="1Password could not rotate the credential password",
        )
        self._inject_generated(
            credential_alias,
            sink,
            identifier_required=False,
        )

    def _inject_generated(
        self,
        credential_alias: str,
        sink: GeneratedCredentialSink,
        *,
        identifier_required: bool,
    ) -> None:
        self._assert_alias(credential_alias)
        username = self._read(f"{credential_alias.rstrip('/')}/username")
        password = self._read(f"{credential_alias.rstrip('/')}/password")
        try:
            if not username or not password:
                raise OnePasswordError("credential item has an empty username or password")
            sink.enter_generated_credentials(
                username,
                password,
                identifier_required=identifier_required,
            )
        finally:
            username = ""
            password = ""

    def _read(self, reference: str) -> str:
        result = self._run_command(
            ["op", "read", reference],
            failure="1Password could not resolve the credential reference",
        )
        return result.stdout.rstrip("\r\n")

    def _run_command(self, command: list[str], *, failure: str) -> Any:
        token = self._service_token()
        if not token:
            raise OnePasswordError("1Password service-account token is unavailable")
        process_environment = dict(os.environ)
        process_environment[self.service_account_env] = token
        try:
            result = self._runner(
                command,
                capture_output=True,
                text=True,
                timeout=self.command_timeout_seconds,
                check=False,
                env=process_environment,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise OnePasswordError("1Password CLI invocation failed") from exc
        if result.returncode != 0:
            raise OnePasswordError(failure)
        return result

    def _run_command_quiet(self, command: list[str], *, failure: str) -> Any:
        token = self._service_token()
        if not token:
            raise OnePasswordError("1Password service-account token is unavailable")
        process_environment = dict(os.environ)
        process_environment[self.service_account_env] = token
        try:
            result = self._runner(
                command,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
                timeout=self.command_timeout_seconds,
                check=False,
                env=process_environment,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise OnePasswordError("1Password CLI invocation failed") from exc
        if result.returncode != 0:
            raise OnePasswordError(failure)
        return result

    def _service_token(self) -> str:
        environment_token = os.environ.get(self.service_account_env, "")
        if environment_token:
            return environment_token
        try:
            import keyring
        except ImportError:
            return ""
        try:
            return keyring.get_password(self.keyring_service, self.keyring_username) or ""
        except Exception:
            return ""

    def _ensure_ready(self) -> None:
        ready, reason = self.readiness()
        if not ready:
            raise OnePasswordError(reason)

    def _assert_alias(self, alias: str) -> None:
        if not alias.startswith(self.allowed_alias_prefix):
            raise OnePasswordError("credential alias is outside the dedicated vault")
        remainder = alias[len(self.allowed_alias_prefix) :].strip("/")
        if not remainder or "/" in remainder or "?" in remainder or "#" in remainder:
            raise OnePasswordError("credential alias must identify one vault item")

    def _alias_parts(self, alias: str) -> tuple[str, str]:
        self._assert_alias(alias)
        reference = alias.removeprefix("op://")
        vault, item = reference.split("/", 1)
        return vault, item

    @staticmethod
    def _validated_origin(url: str) -> str:
        parsed = urlparse(url)
        if (
            parsed.scheme.casefold() != "https"
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
        ):
            raise OnePasswordError("credential website must use HTTPS")
        try:
            port = parsed.port
        except ValueError as exc:
            raise OnePasswordError("credential website must use HTTPS") from exc
        host = parsed.hostname.casefold()
        if ":" in host:
            host = f"[{host}]"
        if port not in {None, 443}:
            host = f"{host}:{port}"
        return f"https://{host}"
