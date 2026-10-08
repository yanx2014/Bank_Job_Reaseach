"""CDPQ Workday language section: inspect structure before entering facts."""
from __future__ import annotations

import csv
import json
import re
import time

from scripts.phase5_cdpq_controlled_fill_core import ControlledFillError


LANGUAGE_POLICY_KEYS = {
    "language.application_languages",
    "language.english_level_display_policy",
    "language.french_level_display_policy",
    "language.workday_qualitative_mapping",
    "language.english_fluent",
    "language.french_workday_proficiency",
    "language.english_workday_proficiency",
    "language.bilingual_choice_policy",
    "language.french_choice_precedence",
    "language.english_choice_fallback",
}


def resolve_language_proficiency_choices(french_options, english_options, *, english_default="Advanced"):
    """Resolve reviewed proficiency precedence without inventing an unavailable choice."""
    def indexed(options):
        return {" ".join(option.split()).casefold(): option for option in options}

    french = indexed(french_options)
    english = indexed(english_options)
    if "bilingual" in french and "bilingual" in english:
        return french["bilingual"], english["bilingual"]
    for label in ("native language", "native", "expert", "fluent", "advanced", "intermediate", "beginner", "basic"):
        if label in french:
            french_choice = french[label]
            break
    else:
        raise ControlledFillError("french_proficiency_options_unclassified")
    english_key = english_default.casefold()
    if english_key in english:
        return french_choice, english[english_key]
    proficiency_order = (
        "basic",
        "beginner",
        "intermediate",
        "advanced",
        "fluent",
        "expert",
        "native",
        "native language",
    )
    recognized_english = [english[label] for label in proficiency_order if label in english]
    if len(recognized_english) < 2:
        raise ControlledFillError("english_proficiency_fallback_unavailable")
    return french_choice, recognized_english[-2]


def load_language_records(repo_root, answers):
    with (repo_root / "profile/job_application/reusable_form_answers.csv").open(
        encoding="utf-8", newline=""
    ) as stream:
        rows = list(csv.DictReader(stream))
    policies = {key: [row for row in rows if row.get("normalized_question_key") == key]
                for key in LANGUAGE_POLICY_KEYS}
    if any(len(matches) != 1 for matches in policies.values()):
        raise ControlledFillError("language_policy_missing_or_duplicate")
    if any(matches[0].get("user_validated", "").casefold() != "true" for matches in policies.values()):
        raise ControlledFillError("language_policy_unvalidated")
    if policies["language.application_languages"][0].get("answer") != "French|English":
        raise ControlledFillError("application_languages_policy_changed")
    if policies["language.english_fluent"][0].get("answer", "").casefold() != "true":
        raise ControlledFillError("english_fluent_policy_changed")
    mapping = policies["language.workday_qualitative_mapping"][0].get("answer", "")
    if not all(marker in mapping for marker in (
        "French: fluent=true", "spoken=Expert", "written=Expert",
        "English: fluent=true", "spoken=Advanced", "written=Advanced",
    )):
        raise ControlledFillError("workday_language_mapping_changed")
    french_level = policies["language.french_workday_proficiency"][0].get("answer")
    english_level = policies["language.english_workday_proficiency"][0].get("answer")
    if french_level != "Expert" or english_level != "Advanced":
        raise ControlledFillError("workday_language_levels_changed")
    french_level, english_level = resolve_language_proficiency_choices(
        ("Beginner", "Intermediate", "Advanced", "Expert"),
        ("Beginner", "Intermediate", "Advanced", "Expert"),
        english_default=english_level,
    )
    french = answers.get("language.french", {})
    english = answers.get("language.english", {})
    if (french.get("status") != "verified" or french.get("scope") != "application_form"
            or str(french.get("value", "")).casefold() != "native"):
        raise ControlledFillError("french_language_fact_unverified")
    if (english.get("status") != "verified" or english.get("scope") != "application_form"
            or "b2" not in str(english.get("value", "")).casefold()):
        raise ControlledFillError("english_language_fact_unverified")
    return [
        {"language": "French", "fluent": True, "spoken": french_level, "written": french_level},
        {"language": "English", "fluent": True, "spoken": english_level, "written": english_level},
    ]


def language_section(main, visible):
    headings = visible(main.get_by_role("heading", name="Languages", exact=True))
    if len(headings) != 1:
        raise ControlledFillError("language_heading_ambiguous")
    section = headings[0].locator(
        "xpath=ancestor::*[.//button[normalize-space()='Add' or normalize-space()='Add Another']][1]"
    )
    if section.count() != 1:
        raise ControlledFillError("language_section_ambiguous")
    return section


def safe_language_inventory(page, main, origin, report, checkpoint):
    """Open one empty language entry and retain labels/control shape, never values."""
    from scripts.phase5_cdpq_fresh_iteration import guard, visible

    guard(page, main, origin, "My Experience")
    section = language_section(main, visible)
    groups = section.locator('[data-automation-id^="formField-"]')
    if groups.count() == 0:
        adds = visible(section.get_by_role("button", name="Add", exact=True))
        if len(adds) != 1:
            raise ControlledFillError("language_add_control_ambiguous")
        report["language_inventory_add_attempted"] = True
        checkpoint()
        adds[0].click()
        deadline = time.monotonic() + 10
        while groups.count() == 0 and time.monotonic() < deadline:
            guard(page, main, origin, "My Experience")
            time.sleep(0.2)
        if groups.count() == 0:
            raise ControlledFillError("language_entry_not_observed")
    report["language_inventory"] = {
        "group_count": groups.count(),
        "action_controls": section.get_by_role("button").evaluate_all(r"""buttons => buttons
          .filter(button => {const r=button.getBoundingClientRect();return r.width>0&&r.height>0})
          .map(button => {
            const name=(button.getAttribute('aria-label') || button.getAttribute('title') || button.innerText || '').trim();
            if (/^add another$/i.test(name)) return 'add_another';
            if (/^add$/i.test(name)) return 'add';
            if (/delete/i.test(name)) return 'delete';
            if (/remove/i.test(name)) return 'remove';
            return 'other';
          })"""),
        "groups": groups.evaluate_all(r"""roots => roots.map(root => {
          const label=root.querySelector('label,legend,[data-automation-id="formLabel"]');
          return {context:root.getAttribute('data-automation-id'),
            label:label ? label.textContent.trim().slice(0,300) : '',
            required:!!label && label.textContent.includes('*'),
            controls:Array.from(root.querySelectorAll('input,select,button,[role="combobox"]'))
              .filter(el => {const r=el.getBoundingClientRect();return r.width>0&&r.height>0})
              .map(el => ({tag:el.tagName.toLowerCase(),type:el.getAttribute('type'),role:el.getAttribute('role'),
                automation:el.getAttribute('data-automation-id')}))};
        })"""),
        "visible_automations": section.locator('[data-automation-id]').evaluate_all(r"""els => els
          .filter(el => {const r=el.getBoundingClientRect();return r.width>0&&r.height>0})
          .map(el => el.getAttribute('data-automation-id')).filter(x => /^[a-zA-Z0-9_-]{1,100}$/.test(x || ''))"""),
    }
    option_shapes = []
    for index in range(groups.count()):
        group = groups.nth(index)
        buttons = visible(group.get_by_role("button"))
        if len(buttons) != 1:
            continue
        label = group.locator('label,legend,[data-automation-id="formLabel"]').first.inner_text().strip()
        buttons[0].click()
        deadline = time.monotonic() + 8
        options = []
        while time.monotonic() < deadline:
            guard(page, main, origin, "My Experience")
            locator = page.get_by_role("option")
            options = [locator.nth(i) for i in range(locator.count()) if locator.nth(i).is_visible()]
            if options:
                break
            time.sleep(0.15)
        if not options:
            raise ControlledFillError("language_options_not_observed")
        texts = [" ".join(option.inner_text().split()) for option in options]
        shape = {"label": label, "visible_option_count": len(options),
                 "exact_french_count": texts.count("French"), "exact_english_count": texts.count("English")}
        if label.casefold() != "language*":
            shape["option_labels"] = texts[:20]
            shape["labels_truncated"] = len(texts) > 20
        option_shapes.append(shape)
        page.keyboard.press("Escape")
    report["language_inventory"]["option_shapes"] = option_shapes
    checkpoint()
    return report["language_inventory"]


def language_block(section, index):
    anchor = section.locator('[data-automation-id="formField-language"]').nth(index)
    block = anchor.locator(
        "xpath=ancestor::*[.//*[@data-automation-id='formField-native'] "
        "and .//*[@data-automation-id='formField-684d5f705ba001c809e8a901d4008d03'] "
        "and .//*[@data-automation-id='formField-684d5f705ba00101a16caf01d4008e03']][1]"
    )
    if block.count() != 1 or block.locator('[data-automation-id="formField-language"]').count() != 1:
        raise ControlledFillError("language_block_ambiguous")
    return block


def choose_language_value(page, main, origin, group, desired, report, checkpoint, key, *, force=False):
    from scripts.phase5_cdpq_fresh_iteration import guard, visible
    from scripts.phase5_cdpq_questions import wait_for_visible_options

    buttons = visible(group.get_by_role("button"))
    if len(buttons) != 1:
        raise ControlledFillError("language_choice_control_ambiguous")
    button = buttons[0]
    if force or " ".join(button.inner_text().split()) != desired:
        report["active_language_control"] = key
        checkpoint()
        button.click()
        owned_id = button.get_attribute("aria-controls") or button.get_attribute("aria-owns")
        if owned_id:
            owned = page.locator(f'[id={json.dumps(owned_id)}]')
            if owned.count() != 1:
                raise ControlledFillError("language_choice_popup_ambiguous")
            deadline = time.monotonic() + 8
            options = []
            while time.monotonic() < deadline:
                guard(page, main, origin, "My Experience")
                options = visible(owned.get_by_role("option"))
                if options:
                    break
                time.sleep(0.15)
            if not options:
                raise ControlledFillError("language_choice_options_not_observed")
            report["language_option_scope"] = "owned_popup"
        else:
            options = wait_for_visible_options(page, lambda: guard(page, main, origin, "My Experience"))
            report["language_option_scope"] = "page_visible_unique"
        matching = [option for option in options if " ".join(option.inner_text().split()) == desired]
        if len(matching) != 1:
            raise ControlledFillError("language_choice_option_ambiguous")
        report["personal_data_entered"] = True
        checkpoint()
        matching[0].click()
    deadline = time.monotonic() + 5
    stable = 0
    while time.monotonic() < deadline:
        guard(page, main, origin, "My Experience")
        stable = stable + 1 if " ".join(button.inner_text().split()) == desired else 0
        if stable >= 2:
            return
        time.sleep(0.15)
    raise ControlledFillError("language_choice_readback_mismatch")


def remove_existing_languages(page, main, origin, section, report, checkpoint):
    """Remove inherited draft rows so every iteration creates fresh language controls."""
    from scripts.phase5_cdpq_fresh_iteration import guard, visible

    groups = section.locator('[data-automation-id="formField-language"]')
    report["previous_language_entries_removed"] = 0
    while groups.count():
        guard(page, main, origin, "My Experience")
        before = groups.count()
        deletes = visible(section.get_by_role("button", name=re.compile("delete|remove", re.I)))
        if len(deletes) != before:
            raise ControlledFillError("language_delete_control_ambiguous")
        report["language_delete_attempt"] = before
        checkpoint()
        deletes[-1].click()
        deadline = time.monotonic() + 3
        while groups.count() == before and time.monotonic() < deadline:
            guard(page, main, origin, "My Experience")
            dialogs = visible(page.get_by_role("dialog"))
            if dialogs:
                confirms = visible(dialogs[0].get_by_role("button", name=re.compile(r"^(Delete|Remove)$", re.I)))
                if len(confirms) != 1:
                    raise ControlledFillError("language_delete_confirmation_ambiguous")
                confirms[0].click()
            time.sleep(0.15)
        if groups.count() != before - 1:
            raise ControlledFillError("language_delete_unconfirmed")
        report["previous_language_entries_removed"] += 1
        checkpoint()


def fill_languages(page, main, origin, records, report, checkpoint, *, force_language_choice=False,
                   replace_existing=False):
    from scripts.phase5_cdpq_fresh_iteration import guard, visible

    if len(records) != 2 or [record["language"] for record in records] != ["French", "English"]:
        raise ControlledFillError("language_records_changed")
    guard(page, main, origin, "My Experience")
    section = language_section(main, visible)
    groups = section.locator('[data-automation-id="formField-language"]')
    if replace_existing and groups.count():
        remove_existing_languages(page, main, origin, section, report, checkpoint)
    if groups.count() > len(records):
        raise ControlledFillError("unexpected_language_entry_count")
    report["language_entries_verified"] = 0
    for index, record in enumerate(records):
        guard(page, main, origin, "My Experience")
        if groups.count() == index:
            adds = []
            for label in ("Add Another", "Add"):
                adds.extend(visible(section.get_by_role("button", name=label, exact=True)))
            if len(adds) != 1:
                raise ControlledFillError("language_add_control_ambiguous")
            report["language_add_attempt"] = index + 1
            checkpoint()
            adds[0].click()
            deadline = time.monotonic() + 10
            while groups.count() == index and time.monotonic() < deadline:
                guard(page, main, origin, "My Experience")
                time.sleep(0.2)
            if groups.count() != index + 1:
                raise ControlledFillError("language_add_unconfirmed")
        block = language_block(section, index)
        choose_language_value(page, main, origin,
                              block.locator('[data-automation-id="formField-language"]'),
                              record["language"], report, checkpoint, "language",
                              force=force_language_choice)
        fluent = block.locator('[data-automation-id="formField-native"] input[type="checkbox"]')
        if fluent.count() != 1 or not fluent.is_visible():
            raise ControlledFillError("language_fluent_control_changed")
        report["active_language_control"] = "fluent"
        report["personal_data_entered"] = True
        checkpoint()
        fluent.check() if record["fluent"] else fluent.uncheck()
        if fluent.is_checked() is not record["fluent"]:
            raise ControlledFillError("language_fluent_readback_mismatch")
        for context, key in (("formField-684d5f705ba001c809e8a901d4008d03", "spoken"),
                             ("formField-684d5f705ba00101a16caf01d4008e03", "written")):
            choose_language_value(page, main, origin, block.locator(f'[data-automation-id="{context}"]'),
                                  record[key], report, checkpoint, key)
        report["language_entries_verified"] += 1
        checkpoint()
    if groups.count() != len(records):
        raise ControlledFillError("language_entry_count_mismatch")
