from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from scripts.phase5_workday_cdpq_password_recovery_probe import (
    _open_microsoft_device_authorization,
)


class WorkdayCdpqRecoveryProbeGuidanceTests(unittest.TestCase):
    def test_device_flow_opens_microsoft_page_and_distinguishes_workday(self) -> None:
        output = io.StringIO()
        with patch("webbrowser.open", return_value=True) as browser_open, redirect_stdout(
            output
        ):
            _open_microsoft_device_authorization(
                "Open the Microsoft page and enter the locally displayed code."
            )

        browser_open.assert_called_once_with(
            "https://www.microsoft.com/link", new=2
        )
        rendered = output.getvalue()
        self.assertIn("NOT a Workday password-recovery", rendered)
        self.assertIn("will not send this device code to Outlook", rendered)
        self.assertIn("Do not copy the code into ChatGPT", rendered)


if __name__ == "__main__":
    unittest.main()
