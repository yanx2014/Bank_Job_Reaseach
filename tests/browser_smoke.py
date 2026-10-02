from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

from ats_automation.browser.playwright_runtime import PlaywrightPagePort


def main() -> int:
    fixture = Path(__file__).parent / "fixtures" / "browser_form.html"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.set_content(fixture.read_text(encoding="utf-8"))
            port = PlaywrightPagePort(page)
            snapshot = port.inventory(
                platform="Greenhouse",
                application_language="en",
                cv_path="recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf",
                candidate_email="yann.brou222@outlook.com",
            )
            fields = {field.field_id: field for field in snapshot.fields}
            assert fields["country"].options == ("France", "Luxembourg")
            assert fields["country"].options_complete is True
            assert fields["work_authorization"].options == ("Yes", "No")
            assert snapshot.final_action_label == "Submit Application"

            port.fill_field("email", "yann.brou222@outlook.com")
            port.fill_field("country", "Luxembourg")
            port.fill_field("work_authorization", "Yes")
            port.fill_field("alerts", False)
            assert port.read_field("email") == "yann.brou222@outlook.com"
            assert port.read_field("country") == "Luxembourg"
            assert port.read_field("work_authorization") == "Yes"
            assert port.read_field("alerts") is False
            assert port.read_field("submit") is None
        finally:
            browser.close()
    print("VALID: real Chromium field inventory and safe fill smoke test passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

