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
from scripts.phase5_cdpq_fresh_iteration import (
    stage_on_page, information_plan, bind_controls, refill, stage_control_metadata,
    continue_once, language_validation_retry_allowed, submit_final_once,
)
from scripts.phase5_cdpq_experience import fill_experience, upload_resume
from scripts.phase5_cdpq_questions import fill_questions, inspect_questions
from scripts.phase5_cdpq_languages import fill_languages, resolve_language_proficiency_choices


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
    assert resolve_language_proficiency_choices(
        ["Beginner", "Advanced", "Expert"], ["Beginner", "Advanced", "Expert"]
    ) == ("Expert", "Advanced")
    assert resolve_language_proficiency_choices(
        ["Advanced", "Bilingual", "Native language"], ["Advanced", "Bilingual"]
    ) == ("Bilingual", "Bilingual")
    assert resolve_language_proficiency_choices(
        ["Advanced", "Native language"], ["Intermediate", "Advanced"]
    ) == ("Native language", "Advanced")
    assert resolve_language_proficiency_choices(
        ["Beginner", "Expert"], ["Beginner", "Intermediate", "Expert"]
    ) == ("Expert", "Intermediate")
    assert language_validation_retry_allowed({
        "workflow_stage": "my_experience",
        "language_entries_verified": 2,
        "invalid_field_contexts": ["formField-language", "formField-language"],
    })
    assert not language_validation_retry_allowed({
        "workflow_stage": "my_experience",
        "language_entries_verified": 2,
        "invalid_field_contexts": ["formField-language", "formField-endDate"],
    })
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
            from test_phase5_cdpq_fresh_iteration import fixture
            definitions, answers = fixture(preferred=True)
            markup = '<main><h2 hidden>My Information</h2><h2>My Information</h2>'
            for index, field in enumerate(definitions):
                kind = field['input_type']
                group = ' name="former"' if kind == 'radio' else ''
                required = ' required' if field['required'] else ''
                marker = '<legend>Previously worked here*</legend>' if kind == 'radio' else ''
                markup += (f'<div data-automation-id="{field["field_context"]}">{marker}'
                           f'<label for="fresh{index}">{field["label"]}</label>'
                           f'<input id="fresh{index}" type="{kind}"{group}{required}></div>')
            page.set_content(markup + '</main>')
            assert stage_on_page(main) == 'My Information'
            fields = _safe_field_metadata(main, exact_origin=ORIGIN)
            fresh_plan = information_plan(fields, answers, ORIGIN)
            fresh_controls = bind_controls(page, main, ORIGIN, fields, fresh_plan)
            page.locator('#fresh0').fill('Old draft is not evidence')
            # The fixture represents the selected phone-code display separately.
            page.locator('[data-automation-id="formField-countryPhoneCode"]').evaluate(
                "el => el.insertAdjacentHTML('beforeend', '<div data-automation-id=selectedItem>France (+33)</div>')")
            verified = []
            refill(fresh_plan, fresh_controls, lambda f: None, verified.append)
            assert len(verified) == 10
            assert page.locator('#fresh0').input_value() == answers['identity.first_name']['value']
            entry = '<div class="entry">'
            for context in ('jobTitle', 'companyName', 'location', 'roleDescription', 'currentlyWorkHere'):
                kind = 'checkbox' if context == 'currentlyWorkHere' else 'text'
                element = '<textarea></textarea>' if context == 'roleDescription' else f'<input type="{kind}">'
                entry += f'<div data-automation-id="formField-{context}">{element}</div>'
            for context in ('startDate', 'endDate'):
                entry += f'''<div data-automation-id="formField-{context}"><input role="spinbutton" data-automation-id="dateSectionMonth-input" onkeydown="if(event.key==='ArrowUp') this.value=Number(this.value)+1; if(event.key==='ArrowDown') this.value=Number(this.value)-1;">
                  <input data-automation-id="dateSectionYear-input" onkeydown="if(event.key==='Backspace') this.parentElement.querySelectorAll('input').forEach(el=>el.value=''); if(event.ctrlKey && event.key.toLowerCase()==='a') this.dataset.typed=''; else if(/^[0-9]$/.test(event.key)) this.dataset.typed=(this.dataset.typed||'')+event.key"
                    onblur="if(this.dataset.typed!==this.value) this.value=''; else if(!this.dataset.shifted){{this.previousElementSibling.value=Number(this.previousElementSibling.value)%12+1;this.dataset.shifted='true'}}"></div>'''
            entry += '</div>'
            page.set_content('<main><h2>My Experience</h2><section><h3>Work Experience</h3>' + entry +
              '<template id="entryTemplate">' + entry + '''</template>
              <button onclick="let source=document.querySelector('.entry')||document.querySelector('#entryTemplate').content.firstElementChild; let entry=source.cloneNode(true); entry.querySelectorAll('input,textarea').forEach(el=>{el.value='';el.checked=false}); let remove=document.createElement('button');remove.textContent='Delete';remove.onclick=()=>entry.remove();entry.append(remove);this.before(entry)">Add Another</button>
              </section>
              <div data-automation-id="formField-linkedInAccount"><input></div>
              <div data-automation-id="attachments-FileUpload"><input type="file" onchange="if(this.files.length) this.insertAdjacentHTML('afterend','<span>'+this.files[0].name+' Successfully Uploaded!</span>')"></div></main>''')
            records = [{"company": "Fixture A", "title": "Analyst", "location": "Fixture City", "description": "Exact CV sentence.", "start": ("01", "2023"), "end": ("12", "2024")},
                       {"company": "Fixture B", "title": "Assistant", "location": "Fixture City", "description": "", "start": ("06", "2021"), "end": ("09", "2022")}]
            profile = {"contact.linkedin": {"value": "https://example.invalid/profile", "status": "verified", "scope": "application_form"}}
            report = {}
            fill_experience(page, main, ORIGIN, records, profile, report, lambda: None)
            assert report['experience_entries_verified'] == 2
            assert main.locator('[data-automation-id="formField-companyName"]').count() == 2
            main.evaluate('''main => {const section=document.createElement('section');section.id='languages';
              section.innerHTML='<h2>Languages</h2><button id="languageAdd">Add</button>';
              const add=section.querySelector('button');add.onclick=()=>{const entry=document.createElement('div');entry.className='languageEntry';
                const choice=(context,label,values)=>{const group=document.createElement('div');group.dataset.automationId=context;
                  group.innerHTML='<label>'+label+'</label><button>Select One</button><div hidden></div>';
                  const button=group.querySelector('button'),list=group.lastElementChild;button.onclick=()=>{list.hidden=false};
                  for(const value of values){const option=document.createElement('div');option.role='option';option.textContent=value;
                    option.onclick=()=>{button.textContent=value;list.hidden=true};list.append(option)}return group};
                entry.append(choice('formField-language','Language*',['French','English']));
                const native=document.createElement('div');native.dataset.automationId='formField-native';
                native.innerHTML='<label>I am fluent in this language.<input type="checkbox"></label>';entry.append(native);
                entry.append(choice('formField-684d5f705ba001c809e8a901d4008d03','Spoken comprehension*',['Advanced','Beginner','Expert','Intermediate']));
                entry.append(choice('formField-684d5f705ba00101a16caf01d4008e03','Written comprehension*',['Advanced','Beginner','Expert','Intermediate']));
                const remove=document.createElement('button');remove.textContent='Delete';remove.onclick=()=>entry.remove();entry.append(remove);
                add.before(entry);add.textContent='Add Another'};main.append(section)}''')
            languages = [{"language": "French", "fluent": True, "spoken": "Expert", "written": "Expert"},
                         {"language": "English", "fluent": True, "spoken": "Advanced", "written": "Advanced"}]
            fill_languages(page, main, ORIGIN, languages, report, lambda: None)
            assert report['language_entries_verified'] == 2
            assert main.locator('.languageEntry').count() == 2
            assert main.locator('[data-automation-id="formField-native"] input').evaluate_all('els=>els.every(el=>el.checked)')
            assert main.locator('[data-automation-id="formField-language"] button').all_inner_texts() == ['French', 'English']
            fill_languages(
                page, main, ORIGIN, languages, report, lambda: None,
                force_language_choice=True,
            )
            assert report['language_entries_verified'] == 2
            assert main.locator('[data-automation-id="formField-language"] button').all_inner_texts() == ['French', 'English']
            fill_languages(
                page, main, ORIGIN, languages, report, lambda: None,
                replace_existing=True,
            )
            assert report['previous_language_entries_removed'] == 2
            assert main.locator('.languageEntry').count() == 2
            # Repeated start/end Month labels must stay scoped to each entry/date group.
            assert main.locator('[data-automation-id="formField-startDate"] [data-automation-id="dateSectionMonth-input"]').nth(1).input_value() == '06'
            assert main.locator('[data-automation-id="formField-endDate"] [data-automation-id="dateSectionMonth-input"]').nth(1).input_value() == '09'
            fill_experience(page, main, ORIGIN, records, profile, report, lambda: None)
            assert main.locator('[data-automation-id="formField-companyName"]').count() == 2
            resume = Path(directory) / 'recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf'
            resume.parent.mkdir(parents=True)
            resume.write_bytes(b'%PDF-fixture')
            upload_resume(page, main, ORIGIN, Path(directory), report, lambda: None)
            assert report['resume_uploaded'] is True
            assert report['date_month_corrections'] > 0
            root = main.locator('[data-automation-id="attachments-FileUpload"]')
            root.evaluate('''(el, filename) => {el.querySelector('span').remove();
              const tile=document.createElement('div'); tile.innerHTML='<span>'+filename+'</span><span>Successfully Uploaded!</span>';
              const remove=document.createElement('button'); remove.textContent='Delete file';
              remove.onclick=()=>{window.removals=(window.removals||0)+1;tile.remove()};
              tile.append(remove);el.append(tile);}''', resume.name)
            upload_resume(page, main, ORIGIN, Path(directory), report, lambda: None)
            assert report['previous_resume_removed'] and report['resume_uploaded']
            assert page.evaluate('window.removals') == 1
            print('PASS: fresh experience fields, date commit and canonical attachment replacement', flush=True)
            page.set_content('<main><h2>Application Questions</h2><div data-automation-id="formField-question"><label>Fixture question*</label><button>Select One</button><input hidden></div></main>')
            assert _safe_field_metadata(main, exact_origin=ORIGIN) == []
            question_metadata = stage_control_metadata(main, ORIGIN)
            assert len(question_metadata) == 1 and question_metadata[0]['input_type'] == 'button_choice'
            labels = [
                'Have you heard about our employer pledge?',
                'Has this distinctive employer pledge influenced your decision?',
                'With your consent, your application may be managed using artificial intelligence. This consent is optional and does not affect your application.',
                'Are you legally authorized to work for La Caisse at the location where the position is based?',
            ]
            page.set_content('<main><h2>Application Questions</h2></main>')
            main.evaluate('''(main, labels) => {for (const [i,label] of labels.entries()) {
              const group=document.createElement('div'); group.dataset.automationId='formField-question'+i;
              group.innerHTML='<label>'+label+'*</label><button>Select One</button><input hidden><div hidden></div>';
              const button=group.querySelector('button');const list=group.lastElementChild;
              const choices=i===2 ? ['I consent to the described use','I do not consent to the described use','Prefer not to answer'] : ['Yes','No'];
              for(const value of choices) {const option=document.createElement('div');option.role='option';option.textContent=value;
                option.onclick=()=>{window.choiceClicks=(window.choiceClicks||0)+1;list.hidden=true;setTimeout(()=>{button.textContent=value}, 200)};list.append(option)}
              button.onclick=()=>{list.hidden=false};main.append(group);}
              const next=document.createElement('button');next.textContent='Save and Continue';
              next.onclick=()=>{window.continues=(window.continues||0)+1;main.innerHTML='<h2>Review</h2><button>Submit</button>';
                main.querySelector('button').onclick=()=>{window.finalClicks=(window.finalClicks||0)+1;main.innerHTML='<h2>Application Submitted</h2>'}};main.append(next);
            }''', labels)
            report = {'continue_attempts': [], 'application_submitted': False}
            explicit = dict(zip(('employer_pledge_awareness', 'employer_pledge_influence',
                                 'optional_ai_screening_consent', 'france_work_authorization'), (False, False, False, True)))
            inspection = inspect_questions(page, main, ORIGIN, explicit)
            assert len(inspection) == 4 and all(item['unselected'] for item in inspection)
            assert not page.evaluate('window.continues || 0')
            fill_questions(page, main, ORIGIN, explicit, report, lambda: None)
            assert report['application_questions_verified'] == 4
            assert page.evaluate('window.choiceClicks') == 4
            assert all(item['matches_reviewed'] for item in inspect_questions(page, main, ORIGIN, explicit))
            continue_once(page, main, ORIGIN, 'Application Questions', 'Review', report, lambda: None)
            assert report['workflow_stage'] == 'review' and report['final_submit_observed_not_clicked']
            assert page.evaluate('window.continues') == 1
            assert not page.evaluate('window.finalClicks || 0')
            try:
                continue_once(page, main, ORIGIN, 'Review', 'Review', report, lambda: None)
            except ControlledFillError as exc:
                assert str(exc) == 'final_submission_forbidden'
            else:
                raise AssertionError('Review must never advance automatically')
            submit_final_once(page, main, ORIGIN, report, lambda: None)
            assert page.evaluate('window.finalClicks') == 1
            assert report['application_submitted'] is True
            assert report['submission_confirmation_observed'] is True
            print('PASS: button-only questions and final Review without Submit', flush=True)
        finally:
            browser.close()
    print("PASS: offline Chromium fill/readback, delayed checkbox, accurate failure counts, stable identity after expansion to 13 fields, two scoped preferred names")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
