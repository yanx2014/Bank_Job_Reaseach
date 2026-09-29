from __future__ import annotations

import os
import shutil
import subprocess
from collections.abc import Callable
from typing import Any
from urllib.parse import urlparse

from .contracts import GeneratedCredentialSink, SecretInputSink


class OnePasswordError(RuntimeError):
    pass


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

    def create_and_inject(
        self,
        *,
        credential_alias: str,
        exact_origin: str,
        login_identifier: str,
        sink: GeneratedCredentialSink,
    ) -> None:
        """Create a Login item with a 1Password-generated password and fill the form."""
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
                f"--url={exact_origin}",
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
