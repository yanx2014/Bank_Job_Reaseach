"""Canonical-PDF-only CDPQ experience facts; never emit candidate values."""
from __future__ import annotations

import csv
import hashlib
import re
import time
from pathlib import Path

from scripts.phase5_cdpq_controlled_fill_core import ControlledFillError
from scripts.phase5_cdpq_resume_source import TITLE_POLICY, job_title_before_comma

def load_experience(repo_root):
    resume = repo_root / "recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf"
    csv_path = repo_root / "profile/job_application/canonical_experience_records.csv"
    with csv_path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    source_hash = hashlib.sha256(resume.read_bytes()).hexdigest()
    if len(rows) != 2 or [row.get("position") for row in rows] != ["1", "2"]:
        raise ControlledFillError("resume_experience_count_changed")
    records = []
    for row in rows:
        if (row.get("source_kind") != "canonical_resume_pdf"
                or row.get("source_path") != "recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf"
                or row.get("source_sha256") != source_hash
                or row.get("title_policy") != TITLE_POLICY
                or row.get("user_validated", "").casefold() != "true"):
            raise ControlledFillError("resume_extraction_source_changed")
        description_parts = [row.get(f"description_{index}", "").strip() for index in range(1, 6)]
        if any(not part and any(description_parts[later] for later in range(index + 1, 5))
               for index, part in enumerate(description_parts)):
            raise ControlledFillError("resume_description_sequence_invalid")
        records.append({
            "company": row.get("company", "").strip(),
            "title": row.get("title", "").strip(),
            "location": row.get("location", "").strip(),
            "description": "\n".join(f"– {part}" for part in description_parts if part),
            "start": [row.get("start_month", ""), row.get("start_year", "")],
            "end": [row.get("end_month", ""), row.get("end_year", "")],
        })
    for record in records:
        if any(not isinstance(record.get(key), str) or not record[key].strip()
               for key in ("company", "title", "location")) or not isinstance(record.get("description"), str):
            raise ControlledFillError("resume_experience_record_incomplete")
        location_parts = [part.strip() for part in record["location"].rsplit(",", 1)]
        if len(location_parts) != 2 or not all(location_parts):
            raise ControlledFillError("experience_location_country_missing")
        if record["title"] != job_title_before_comma(record["title"]):
            raise ControlledFillError("resume_title_policy_mismatch")
        for key in ("start", "end"):
            date = record.get(key)
            if (not isinstance(date, list) or len(date) != 2
                    or not re.fullmatch(r"0[1-9]|1[0-2]", date[0]) or not re.fullmatch(r"20\d{2}", date[1])):
                raise ControlledFillError("resume_experience_date_invalid")
    return records


def experience_block(main, index):
    company = main.locator('[data-automation-id="formField-companyName"]').nth(index)
    block = company.locator("xpath=ancestor::*[.//*[@data-automation-id='formField-jobTitle'] and .//*[@data-automation-id='formField-startDate']][1]")
    if block.count() != 1 or block.locator('[data-automation-id="formField-companyName"]').count() != 1:
        raise ControlledFillError("experience_block_ambiguous")
    return block


def experience_section(main, visible):
    headings = visible(main.get_by_role("heading", name="Work Experience", exact=True))
    if len(headings) != 1:
        raise ControlledFillError("experience_heading_ambiguous")
    section = headings[0].locator(
        "xpath=ancestor::*[.//button[contains(normalize-space(), 'Add')]][1]"
    )
    if section.count() != 1:
        raise ControlledFillError("experience_section_ambiguous")
    return section


def remove_existing_experiences(page, main, origin, section, report, checkpoint):
    """Remove inherited draft rows so excluded roles cannot survive a new iteration."""
    from scripts.phase5_cdpq_fresh_iteration import guard, visible

    groups = section.locator('[data-automation-id="formField-companyName"]')
    report["previous_experience_entries_removed"] = 0
    # Workday keeps one non-deletable row in this section. Remove every other
    # inherited row, then overwrite the required first row from the CSV.
    while groups.count() > 1:
        guard(page, main, origin, "My Experience")
        before = groups.count()
        deletes = visible(section.get_by_role("button", name=re.compile("delete|remove", re.I)))
        report["experience_delete_controls_observed"] = {
            "entry_count": before,
            "matching_delete_count": len(deletes),
            "button_classes": section.get_by_role("button").evaluate_all(r"""buttons => buttons
              .filter(button => {const r=button.getBoundingClientRect();return r.width>0&&r.height>0})
              .map(button => {
                const name=(button.getAttribute('aria-label') || button.getAttribute('title') || button.innerText || '').trim();
                if (/delete/i.test(name)) return 'delete';
                if (/remove/i.test(name)) return 'remove';
                if (/add another/i.test(name)) return 'add_another';
                if (/^add/i.test(name)) return 'add';
                return 'other';
              })"""),
        }
        checkpoint()
        if len(deletes) != before - 1:
            raise ControlledFillError("experience_delete_control_ambiguous")
        report["experience_delete_attempt"] = before
        checkpoint()
        deletes[-1].click()
        deadline = time.monotonic() + 3
        while groups.count() == before and time.monotonic() < deadline:
            guard(page, main, origin, "My Experience")
            dialogs = visible(page.get_by_role("dialog"))
            if dialogs:
                confirms = visible(dialogs[0].get_by_role(
                    "button", name=re.compile(r"^(Delete|Remove)$", re.I)
                ))
                if len(confirms) != 1:
                    raise ControlledFillError("experience_delete_confirmation_ambiguous")
                confirms[0].click()
            time.sleep(0.15)
        if groups.count() != before - 1:
            raise ControlledFillError("experience_delete_unconfirmed")
        report["previous_experience_entries_removed"] += 1
        checkpoint()


def date_readback(control, display, expected):
    """Workday can move committed digits from its editor to a display node."""
    values = {"input": control.input_value(), "aria": control.get_attribute("aria-valuenow") or ""}
    if display.count() == 1:
        values["display"] = display.inner_text().strip()
    numeric = {key: int(value) for key, value in values.items() if value.isdigit()}
    states = {key: {"numeric": value.isdigit(), "matches_expected": value.isdigit() and int(value) == int(expected)}
              for key, value in values.items()}
    return bool(numeric) and all(value == int(expected) for value in numeric.values()), states


def committed_numeric(control, display):
    values = [control.input_value(), control.get_attribute("aria-valuenow") or ""]
    if display.count() == 1:
        values.append(display.inner_text().strip())
    numbers = {int(value) for value in values if value.isdigit()}
    if len(numbers) != 1:
        raise ControlledFillError("date_numeric_state_ambiguous")
    return numbers.pop()


def reconcile_month(group, expected, before_key):
    """Reconcile a known numeric composite month using its native spin control.

    No uncertain keystroke is repeated. Each arrow must produce exactly one
    observed numeric step; the sibling year is verified again by the caller.
    """
    control = group.locator('[data-automation-id="dateSectionMonth-input"]')
    display = group.locator('[data-automation-id="dateSectionMonth-display"]')
    target = int(expected)
    for _ in range(12):
        current = committed_numeric(control, display)
        if current == target:
            return
        if not 1 <= current <= 12 or control.get_attribute("role") != "spinbutton":
            raise ControlledFillError("date_month_not_reconcilable")
        direction = 1 if target > current else -1
        before_key()
        control.press("ArrowUp" if direction == 1 else "ArrowDown")
        deadline = time.monotonic() + 2
        while committed_numeric(control, display) == current and time.monotonic() < deadline:
            time.sleep(0.1)
        if committed_numeric(control, display) != current + direction:
            raise ControlledFillError("date_month_arrow_result_unconfirmed")
        control.press("Tab")
        if committed_numeric(control, display) != current + direction:
            raise ControlledFillError("date_month_arrow_not_committed")
    raise ControlledFillError("date_month_reconciliation_limit")


def fill_experience(page, main, origin, records, answers, report, checkpoint):
    from scripts.phase5_cdpq_fresh_iteration import guard, visible, verified_answer
    guard(page, main, origin, "My Experience")
    section = experience_section(main, visible)
    groups = section.locator('[data-automation-id="formField-companyName"]')
    if not records:
        raise ControlledFillError("unexpected_experience_count")
    if groups.count():
        remove_existing_experiences(page, main, origin, section, report, checkpoint)
    report["experience_entries_verified"] = 0
    for index, record in enumerate(records):
        guard(page, main, origin, "My Experience")
        if groups.count() == index:
            labels = ("Add Work Experience", "Add", "Add Another") if index == 0 else ("Add Another",)
            add = [button for label in labels
                   for button in visible(section.get_by_role("button", name=label, exact=True))]
            if len(add) != 1:
                raise ControlledFillError("experience_add_ambiguous")
            report["experience_add_attempt"] = index + 1
            checkpoint()
            add[0].click()
            deadline = time.monotonic() + 10
            while groups.count() == index and time.monotonic() < deadline:
                time.sleep(0.2)
            if groups.count() != index + 1:
                raise ControlledFillError("experience_add_unconfirmed")
        block = experience_block(main, index)
        report["experience_active_entry"] = index + 1
        checkpoint()
        def write(context, selector, value, date=False):
            guard(page, main, origin, "My Experience")
            control = block.locator(f'[data-automation-id="{context}"]').locator(selector)
            if control.count() != 1 or not control.is_visible() or not control.is_editable():
                raise ControlledFillError("experience_control_changed")
            report["experience_active_context"] = context
            report["experience_active_control"] = "month" if "Month" in selector else "year" if "Year" in selector else "text"
            report["personal_data_entered"] = True
            checkpoint()
            if date:
                # Workday's segmented year editor commits keyboard events;
                # a programmatic fill can be discarded when focus leaves it.
                # Replace the selected segment without Backspace: that key
                # can clear the entire composite date, including its sibling.
                control.press("Control+A")
                control.press_sequentially(value)
            else:
                control.fill(value)
            control.press("Tab")
            current = control.input_value()
            verified = current == value
            if date:
                display = block.locator(f'[data-automation-id="{context}"]').locator(selector.replace('-input', '-display'))
                verified, states = date_readback(control, display, value)
                report.setdefault("date_readback_evidence", []).append({
                    "entry": index + 1, "context": context, "part": report["experience_active_control"], "states": states})
                checkpoint()
            if not verified:
                raise ControlledFillError("experience_readback_mismatch")
        write("formField-jobTitle", "input", record["title"])
        write("formField-companyName", "input", record["company"])
        write("formField-location", "input", record["location"])
        # Copy the PDF's description exactly; a compact CV entry without a
        # description stays empty. No LinkedIn or knowledge-base enrichment.
        write("formField-roleDescription", "textarea", record["description"])
        current = block.locator('[data-automation-id="formField-currentlyWorkHere"] input[type="checkbox"]')
        if current.count() != 1:
            raise ControlledFillError("current_employment_control_changed")
        # Every parsed record has a verified end month; do not mark it current.
        checkpoint()
        current.uncheck()
        if current.is_checked():
            raise ControlledFillError("current_employment_readback_mismatch")
        for context, key in (("formField-startDate", "start"), ("formField-endDate", "end")):
            write(context, '[data-automation-id="dateSectionMonth-input"]', record[key][0], date=True)
            write(context, '[data-automation-id="dateSectionYear-input"]', record[key][1], date=True)
        for context, key in (("formField-startDate", "start"), ("formField-endDate", "end")):
            group = block.locator(f'[data-automation-id="{context}"]')
            year = group.locator('[data-automation-id="dateSectionYear-input"]')
            year_display = group.locator('[data-automation-id="dateSectionYear-display"]')
            if not date_readback(year, year_display, record[key][1])[0]:
                raise ControlledFillError("experience_year_not_committed")
            def before_key():
                guard(page, main, origin, "My Experience")
                report["date_month_corrections"] = report.get("date_month_corrections", 0) + 1
                checkpoint()
            reconcile_month(group, record[key][0], before_key)
        for context, key in (("formField-startDate", "start"), ("formField-endDate", "end")):
            for part, expected in zip(("Month", "Year"), record[key], strict=True):
                group = block.locator(f'[data-automation-id="{context}"]')
                control = group.locator(f'[data-automation-id="dateSection{part}-input"]')
                display = group.locator(f'[data-automation-id="dateSection{part}-display"]')
                valid, states = date_readback(control, display, expected)
                report.setdefault("date_pair_evidence", []).append({
                    "entry": index + 1, "context": context, "part": part.lower(), "states": states})
                checkpoint()
                if not valid:
                    raise ControlledFillError("experience_date_pair_not_committed")
        report["experience_entries_verified"] += 1
        checkpoint()
    linkedin = main.locator('[data-automation-id="formField-linkedInAccount"] input')
    if linkedin.count() != 1:
        raise ControlledFillError("linkedin_control_changed")
    value = verified_answer(answers, "contact.linkedin")
    guard(page, main, origin, "My Experience")
    checkpoint()
    linkedin.fill(value)
    if linkedin.input_value() != value:
        raise ControlledFillError("linkedin_readback_mismatch")
    report["linkedin_verified"] = True


def upload_resume(page, main, origin, repo_root, report, checkpoint):
    from scripts.phase5_cdpq_fresh_iteration import guard, visible
    guard(page, main, origin, "My Experience")
    path = repo_root / "recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf"
    if not path.is_file() or not path.read_bytes().startswith(b"%PDF-"):
        raise ControlledFillError("canonical_resume_unavailable")
    root = main.locator('[data-automation-id="attachments-FileUpload"]')
    upload = root.locator('input[type="file"]')
    if root.count() != 1 or upload.count() != 1:
        raise ControlledFillError("resume_upload_control_ambiguous")
    if path.name in root.inner_text():
        # Re-upload the canonical source instead of trusting an old filename.
        # Only one exact, recoverable PDF attachment may be replaced here.
        pdf_names = root.get_by_text(re.compile(r"^[^\r\n]+\.pdf$", re.I))
        deletes = visible(root.get_by_role("button", name=re.compile(
            r"^(Delete|Remove)( file)?(?:[: ]+" + re.escape(path.name) + r")?$", re.I)))
        if (len(visible(pdf_names)) != 1 or len(visible(root.get_by_text(path.name, exact=True))) != 1
                or len(deletes) != 1):
            report["attachment_structure"] = root.locator('[data-automation-id]').evaluate_all(r"""els => els
              .map(el => ({tag: el.tagName.toLowerCase(), automation: el.getAttribute('data-automation-id')}))
              .filter(el => /^[a-zA-Z0-9_-]{1,100}$/.test(el.automation || ''))""")
            raise ControlledFillError("existing_resume_replacement_control_unclassified")
        report["resume_replacement_attempted"] = True
        checkpoint()
        guard(page, main, origin, "My Experience")
        deletes[0].click()
        deadline = time.monotonic() + 10
        while path.name in root.inner_text() and time.monotonic() < deadline:
            time.sleep(0.2)
        if path.name in root.inner_text():
            raise ControlledFillError("resume_removal_not_confirmed")
        report["previous_resume_removed"] = True
        checkpoint()
        # Native file inputs need a cleared selection to dispatch change again
        # for the same file. Only clear after the exact attachment was removed.
        if upload.evaluate("el => el.files.length"):
            upload.set_input_files([])
    report["resume_upload_attempted"] = True
    checkpoint()
    upload.set_input_files(str(path))
    deadline = time.monotonic() + 45
    while True:
        guard(page, main, origin, "My Experience")
        text = root.inner_text().casefold()
        if any(marker in text for marker in ("upload failed", "file too large", "invalid file", "error uploading")):
            raise ControlledFillError("resume_upload_rejected")
        if path.name.casefold() in text and any(marker in text for marker in ("successfully uploaded", "upload complete")):
            report["resume_uploaded"] = True
            checkpoint()
            return
        if time.monotonic() >= deadline:
            report["attachment_structure"] = root.locator('[data-automation-id]').evaluate_all(r"""els => els
              .map(el => ({tag: el.tagName.toLowerCase(), automation: el.getAttribute('data-automation-id')}))
              .filter(el => /^[a-zA-Z0-9_-]{1,100}$/.test(el.automation || ''))""")
            report["resume_name_observed"] = path.name.casefold() in text
            raise ControlledFillError("resume_upload_completion_not_confirmed")
        time.sleep(0.3)


if __name__ == "__main__":
    try:
        records = load_experience(Path(__file__).resolve().parents[1])
    except Exception as exc:
        print(str(exc) if isinstance(exc, ControlledFillError) else type(exc).__name__)
        raise SystemExit(1)
    print(f"Source check: {len(records)} complete employer/title/date records; no values emitted.")
