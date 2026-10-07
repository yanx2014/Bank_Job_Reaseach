"""Offline real-Chromium regression for the CDPQ controlled-fill boundary.

All browser requests are fulfilled locally. No account or candidate data is used.
"""
from __future__ import annotations

import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

from scripts.phase5_cdpq_controlled_fill_core import (
    ControlledFillError, PlannedField, apply_plan, approved_conditional_preferred_names,
)
from scripts.phase5_workday_cdpq_controlled_fill import (
    _LiveControl, _write_safe_report, _complete_required_button_choice,
)
from scripts.phase5_workday_cdpq_field_metadata_inventory import _safe_field_metadata


ORIGIN = "https://cdpq-fixture.invalid"
HTML = """<!doctype html><main>
<label>Given Name(s)<input type="text" autocomplete="given-name" required></label>
<label>Family Name<input type="text" autocomplete="family-name" required></label>
<label>I have a preferred name<input id="preferredCheck" type="checkbox"></label>
<label>Address Line 1<input type="text"></label>
<label>City<input type="text" required></label>
<label>Postal Code<input type="text" required></label>
<label>Country Phone Code<input type="text" required></label>
<label>Phone Number<input type="text" required></label>
<label>Phone Extension<input type="text"></label>
<label>Yes<input type="radio" name="former"></label>
<label>No<input type="radio" name="former"></label>
</main>"""


def main() -> int:
    with tempfile.TemporaryDirectory() as directory, sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.route("**/*", lambda route: route.fulfill(content_type="text/html", body=HTML))
            page.goto(ORIGIN)
            main = page.get_by_role("main")
            metadata = _safe_field_metadata(main, exact_origin=ORIGIN)
            values = ["Fixture", "Candidate", True, None, "Sample City", "00000",
                      "+00", "000000000", None, None, None]
            plan = [PlannedField(field["field_fingerprint"], "fixture", field["input_type"],
                                 value, value is None)
                    for field, value in zip(metadata, values, strict=True)]
            controls = [_LiveControl(page, main, field["field_fingerprint"], field["input_type"],
                                     ORIGIN, position=index, expected_count=len(metadata),
                                     element_id="preferredCheck" if field["input_type"] == "checkbox" else None)
                        for index, field in enumerate(metadata)]
            checkpoint = Path(directory) / "checkpoint.json"
            changed, verified = apply_plan(
                plan, controls,
                before_mutation=lambda: _write_safe_report(checkpoint, {"attempted": True}),
            )
            assert (changed, verified) == (7, 7)
            assert apply_plan(plan, controls) == (0, 7)
            page.set_content(HTML.replace(
                'type="checkbox"',
                'type="checkbox" onclick="event.preventDefault(); '
                'window.checkboxClicks=(window.checkboxClicks||0)+1; '
                'setTimeout(() => this.checked=true, 150)"',
            ))
            assert apply_plan(plan, controls) == (7, 7)
            assert page.evaluate("window.checkboxClicks") == 1
            page.set_content(HTML.replace('type="checkbox"',
                                          'type="checkbox" onclick="event.preventDefault()"'))
            progress = []
            active = []
            try:
                apply_plan(plan, controls, on_progress=lambda c, v: progress.append((c, v)),
                           on_field=lambda field: active.append(field.input_type))
            except ControlledFillError as exc:
                assert str(exc) == "field_mutation_result_unknown"
                assert str(exc.__cause__) == "checkbox_state_not_verified"
                assert "clicking the checkbox did not change its state" in str(exc.__cause__.__cause__).casefold()
                assert sum(control.read() == field.value for field, control in zip(plan, controls)
                           if not field.omit and field.input_type == "text") == 6
                assert progress[-1] == (6, 6)
                assert active[-1] == "checkbox"
            else:
                raise AssertionError("fixture must reproduce failed checkbox after six text writes")
            page.set_content(HTML)
            page.locator("#preferredCheck").evaluate("""el => el.addEventListener('click', () => {
              el.parentElement.insertAdjacentHTML('beforebegin',
                '<div data-automation-id="formField-preferredName--firstName"><label>Given Name(s)<input id="preferredGiven" type="text" required></label></div>' +
                '<div data-automation-id="formField-preferredName--lastName"><label>Family Name<input id="preferredFamily" type="text" required></label></div>');
            }, {once: true})""")
            assert apply_plan(plan, controls) == (7, 7)
            expanded = _safe_field_metadata(main, exact_origin=ORIGIN)
            assert len(expanded) == 13
            assert len({field["field_fingerprint"] for field in expanded}) == 13
            answers = {key: {"value": value, "status": "verified", "scope": "application_form"}
                       for key, value in (("identity.preferred_name", "Preferred"),
                                          ("identity.last_name", "Candidate"))}
            additions = approved_conditional_preferred_names(metadata, expanded, answers)
            assert len(additions) == 2
            extras = [_LiveControl(page, main, field.fingerprint, "text", ORIGIN,
                                   element_id="preferredGiven" if field.answer_key == "identity.preferred_name" else "preferredFamily")
                      for field in additions]
            assert apply_plan(additions, extras) == (2, 2)
            page.set_content('''<main><div data-automation-id="formField-countryPhoneCode">
              <label>Country Phone Code*<input id="code" type="text"></label>
              <div data-automation-id="selectedItem" role="option">France (+33)</div>
              </div><div data-automation-id="formField-phoneType"><label>Phone Device Type*</label>
              <button onclick="document.getElementById('options').hidden=false">Select One</button>
              <div id="options" hidden><div role="option" onclick="this.parentElement.previousElementSibling.textContent='Mobile'; this.parentElement.hidden=true">Mobile</div></div>
              </div></main>''')
            metadata = _safe_field_metadata(main, exact_origin=ORIGIN)
            field = metadata[0]
            phone = _LiveControl(page, main, field["field_fingerprint"], "text", ORIGIN,
                                 element_id="code", field_context="formField-countryPhoneCode")
            assert phone.read() == "+33"
            assert page.locator("#code").input_value() == ""
            checkpoints = []
            assert _complete_required_button_choice(page, main, ORIGIN, "formField-phoneType", "Mobile",
                                                    lambda: checkpoints.append(True)) == 1
            assert _complete_required_button_choice(page, main, ORIGIN, "formField-phoneType", "Mobile",
                                                    lambda: checkpoints.append(True)) == 0
            assert len(checkpoints) == 1
        finally:
            browser.close()
    print("PASS: offline Chromium fill/readback, delayed checkbox, accurate failure counts, stable identity after expansion to 13 fields, two scoped preferred names")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
