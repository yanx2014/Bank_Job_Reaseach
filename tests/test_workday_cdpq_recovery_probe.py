from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import MagicMock, patch

from scripts.phase5_workday_cdpq_password_recovery_probe import (
    _click_workday_forgot_password,
    _open_private_browser,
    _open_microsoft_device_authorization,
)


class WorkdayCdpqRecoveryProbeGuidanceTests(unittest.TestCase):
    def test_device_flow_opens_microsoft_page_and_distinguishes_workday(self) -> None:
        output = io.StringIO()
        with patch(
            "scripts.phase5_workday_cdpq_password_recovery_probe._open_private_browser"
        ) as browser_open, redirect_stdout(output):
            _open_microsoft_device_authorization(
                "Open the Microsoft page and enter the locally displayed code."
            )

        browser_open.assert_called_once_with("https://www.microsoft.com/link")
        rendered = output.getvalue()
        self.assertIn("NOT a Workday password-recovery", rendered)
        self.assertIn("will not send this device code to Outlook", rendered)
        self.assertIn("Do not copy the code into ChatGPT", rendered)
        self.assertIn("ONLY as yann.brou222@outlook.com", rendered)

    def test_private_browser_uses_incognito_when_chrome_is_available(self) -> None:
        with patch("shutil.which", side_effect=lambda name: "C:/chrome.exe" if name == "chrome" else None), patch(
            "subprocess.Popen"
        ) as popen:
            _open_private_browser("https://www.microsoft.com/link")
        popen.assert_called_once_with(
            ["C:/chrome.exe", "--incognito", "https://www.microsoft.com/link"]
        )

    def test_recovery_uses_the_observed_cdpq_workday_control(self) -> None:
        page = MagicMock()
        main = MagicMock()
        control = MagicMock()
        page.get_by_role.return_value = main
        main.get_by_role.return_value = control
        control.count.return_value = 1
        control.is_visible.return_value = True

        _click_workday_forgot_password(page)

        page.get_by_role.assert_called_once_with("main")
        main.get_by_role.assert_called_once_with(
            "button",
            name="Forgot your password?",
            exact=True,
        )
        control.click.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
