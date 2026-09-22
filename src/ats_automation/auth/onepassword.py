from __future__ import annotations

import os
import shutil
import subprocess
from collections.abc import Callable
from typing import Any

from .contracts import SecretInputSink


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

    def _read(self, reference: str) -> str:
        token = self._service_token()
        if not token:
            raise OnePasswordError("1Password service-account token is unavailable")
        process_environment = dict(os.environ)
        process_environment[self.service_account_env] = token
        try:
            result = self._runner(
                ["op", "read", reference],
                capture_output=True,
                text=True,
                timeout=self.command_timeout_seconds,
                check=False,
                env=process_environment,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise OnePasswordError("1Password CLI invocation failed") from exc
        if result.returncode != 0:
            raise OnePasswordError("1Password could not resolve the credential reference")
        return result.stdout.rstrip("\r\n")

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

    def _assert_alias(self, alias: str) -> None:
        if not alias.startswith(self.allowed_alias_prefix):
            raise OnePasswordError("credential alias is outside the dedicated vault")
        remainder = alias[len(self.allowed_alias_prefix) :].strip("/")
        if not remainder or "/" in remainder or "?" in remainder or "#" in remainder:
            raise OnePasswordError("credential alias must identify one vault item")
