from __future__ import annotations

from typing import Any

from ..browser.preparation import OriginPolicy


class SecureInputError(RuntimeError):
    pass


class PlaywrightSecretInputSink:
    """Enter secrets into browser controls without exposing readback operations."""

    def __init__(self, page: Any, origin_policy: OriginPolicy) -> None:
        self._page = page
        self._origin_policy = origin_policy

    @property
    def url(self) -> str:
        return str(self._page.url)

    def enter_credentials(self, username: str, password: str) -> None:
        self._origin_policy.assert_allowed(self.url)
        password_fields = self._page.locator('input[type="password"]:visible')
        if password_fields.count() != 1:
            raise SecureInputError("expected exactly one visible password field")
        username_fields = self._page.locator(
            'input[autocomplete="username"]:visible, '
            'input[type="email"]:visible, input[name*="user" i]:visible'
        )
        if username_fields.count() == 0:
            raise SecureInputError("no visible username or email field was found")
        username_fields.first.fill(username)
        password_fields.first.fill(password)

    def enter_verification_code(self, code: str) -> None:
        self._origin_policy.assert_allowed(self.url)
        fields = self._page.locator(
            'input[autocomplete="one-time-code"]:visible, '
            'input[name*="code" i]:visible, input[id*="code" i]:visible'
        )
        if fields.count() != 1:
            raise SecureInputError("expected exactly one visible verification-code field")
        fields.first.fill(code)

    def navigate_verification_link(self, url: str) -> None:
        self._origin_policy.assert_allowed(url)
        self._page.goto(url, wait_until="domcontentloaded")
