"""Explicit, requisition-scoped answers; no inferred preferences or submission."""
import csv
import json
import re
import time

from scripts.phase5_cdpq_controlled_fill_core import ControlledFillError

PREFIXES = {
    "Have you heard about our employer pledge": "employer_pledge_awareness",
    "Has this distinctive employer pledge influenced your decision": "employer_pledge_influence",
    "With your consent, your application may be managed": "optional_ai_screening_consent",
    "Are you legally authorized to work for La Caisse at the location": "france_work_authorization",
}
AI_CONSENT_SCOPE = "prescreening_and_deidentified_provider_improvement_v1"
OPTIONAL_DEFAULT_KEY = "application.optional_binary_preference_default"
REQUIRED_ACK_KEY = "application.required_acknowledgement_default"
MARKETING_DEFAULT_KEY = "marketing.promotional_offers_opt_in"
CAPTURE_POLICY_KEY = "application.answer_capture_policy"


def load_reusable_defaults(repo_root):
    path = repo_root / "profile/job_application/reusable_form_answers.csv"
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    keys = (OPTIONAL_DEFAULT_KEY, REQUIRED_ACK_KEY, MARKETING_DEFAULT_KEY, CAPTURE_POLICY_KEY)
    selected = {key: [row for row in rows if row.get("normalized_question_key") == key] for key in keys}
    if any(len(matches) != 1 for matches in selected.values()):
        raise ControlledFillError("reusable_answer_policy_missing_or_duplicate")
    if any(matches[0].get("user_validated", "").casefold() != "true" for matches in selected.values()):
        raise ControlledFillError("reusable_answer_policy_unvalidated")
    parsed = {}
    for key in (OPTIONAL_DEFAULT_KEY, REQUIRED_ACK_KEY, MARKETING_DEFAULT_KEY):
        value = selected[key][0].get("answer", "").casefold()
        if value not in {"true", "false"}:
            raise ControlledFillError("reusable_boolean_policy_invalid")
        parsed[key] = value == "true"
    if parsed != {OPTIONAL_DEFAULT_KEY: False, REQUIRED_ACK_KEY: True, MARKETING_DEFAULT_KEY: False}:
        raise ControlledFillError("reusable_answer_policy_conflict")
    return parsed


def classify_question(label):
    normalized = " ".join(label.split())
    keys = [key for prefix, key in PREFIXES.items() if normalized.startswith(prefix)]
    if len(keys) != 1:
        raise ControlledFillError("application_question_unclassified")
    key = keys[0]
    if key == "optional_ai_screening_consent" and not all(
        marker in normalized.casefold() for marker in ("artificial intelligence", "consent is optional", "does not affect")
    ):
        raise ControlledFillError("ai_consent_scope_changed")
    return key


def load_question_answers(repo_root, origin, requisition, *, require_consent_scope=True):
    payload = json.loads((repo_root / "runtime/private/cdpq_question_answers.json").read_text(encoding="utf-8"))
    if (payload.get("exact_origin") != origin or payload.get("job_requisition_id") != requisition
            or payload.get("scope") != "this_application_only"):
        raise ControlledFillError("question_answers_scope_mismatch")
    if require_consent_scope and payload.get("ai_consent_scope_reviewed") != AI_CONSENT_SCOPE:
        raise ControlledFillError("full_ai_consent_scope_needs_user_answer")
    defaults = load_reusable_defaults(repo_root)
    answers = payload.get("answers", {})
    expected = set(PREFIXES.values()) - {"france_work_authorization"}
    if set(answers) != expected or any(type(value) is not bool for value in answers.values()):
        raise ControlledFillError("question_answers_incomplete")
    if (payload.get("applied_reusable_policy") != OPTIONAL_DEFAULT_KEY
            or answers["optional_ai_screening_consent"] is not defaults[OPTIONAL_DEFAULT_KEY]):
        raise ControlledFillError("optional_consent_default_not_applied")
    policy = json.loads((repo_root / "config/eligibility_policy.json").read_text(encoding="utf-8"))
    knowledge = (repo_root / "profile/APPLICATION_KNOWLEDGE_BASE.md").read_text(encoding="utf-8")
    section = knowledge.split("## Work authorization", 1)[1].split("\n## ", 1)[0]
    france = [line.casefold() for line in section.splitlines() if line.startswith("- ") and re.search(r"\bFrance\b", line)]
    if (len(france) != 1 or "authorized" not in france[0] or "not authorized" in france[0]
            or policy["work_authorization"]["FR"]["status"] != "authorized"):
        raise ControlledFillError("france_work_authorization_unverified")
    return {**answers, "france_work_authorization": True}


def wait_for_choice(button, desired, guard_read, *, semantic=None, timeout=5,
                    clock=time.monotonic, pause=time.sleep):
    """Wait for two stable readbacks after one selection; never click again."""
    deadline = clock() + timeout
    stable = 0
    while True:
        guard_read()
        observed = " ".join(button.inner_text().split())
        matches = observed == desired or (semantic is not None and option_semantic(observed) == semantic)
        stable = stable + 1 if matches else 0
        if stable >= 2:
            return
        if clock() >= deadline:
            raise ControlledFillError("question_readback_mismatch")
        pause(0.15)


def wait_for_visible_options(page, guard_read, *, timeout=5, clock=time.monotonic, pause=time.sleep):
    """Return the currently open menu's visible options without assuming labels."""
    deadline = clock() + timeout
    while True:
        guard_read()
        options = [option for option in (
            page.get_by_role("option").nth(i) for i in range(page.get_by_role("option").count())
        ) if option.is_visible()]
        if options:
            return options
        if clock() >= deadline:
            raise ControlledFillError("question_options_not_observed")
        pause(0.15)


def option_semantic(text):
    """Classify explicit binary-consent wording; unknown/neutral stays blocked."""
    normalized = " ".join(text.casefold().replace("’", "'").split()).strip(" .:;,-")
    if normalized in {"select one", "choose one", "make a selection", "please select"}:
        return "placeholder"
    if (normalized == "no" or normalized.startswith("no ")
            or "do not consent" in normalized or "don't consent" in normalized
            or "i decline" in normalized or "i refuse" in normalized):
        return "negative"
    if (normalized == "yes" or normalized.startswith("yes ")
            or normalized == "i consent" or normalized.startswith("i consent ")):
        return "positive"
    return "unknown"


def fill_questions(page, main, origin, answers, report, checkpoint):
    from scripts.phase5_cdpq_fresh_iteration import guard, visible
    guard(page, main, origin, "Application Questions")
    groups = main.locator('[data-automation-id^="formField-"]')
    plan = []
    for i in range(groups.count()):
        group = groups.nth(i)
        label = group.locator('label, legend, [data-automation-id="formLabel"]').first.inner_text()
        key = classify_question(label)
        plan.append((group, key))
    if len(plan) != 4 or {key for _, key in plan} != set(PREFIXES.values()):
        raise ControlledFillError("question_layout_changed")
    report["application_questions_verified"] = 0
    for group, key in plan:
        guard(page, main, origin, "Application Questions")
        buttons = visible(group.get_by_role("button"))
        if len(buttons) != 1:
            raise ControlledFillError("question_choice_ambiguous")
        desired = "Yes" if answers[key] else "No"
        button = buttons[0]
        if " ".join(button.inner_text().split()) != desired:
            report["active_question_key"] = key
            checkpoint()
            button.click()
            options = wait_for_visible_options(
                page, lambda: guard(page, main, origin, "Application Questions"))
            matching = [option for option in options if " ".join(option.inner_text().split()) == desired]
            if key == "optional_ai_screening_consent" and len(matching) != 1:
                wanted = "positive" if answers[key] else "negative"
                matching = [option for option in options if option_semantic(option.inner_text()) == wanted]
            if len(matching) != 1:
                semantics = [option_semantic(option.inner_text()) for option in options]
                report["active_question_option_shape"] = {
                    "visible_option_count": len(options),
                    "exact_yes_count": sum(" ".join(option.inner_text().split()) == "Yes" for option in options),
                    "exact_no_count": sum(" ".join(option.inner_text().split()) == "No" for option in options),
                    "positive_semantic_count": semantics.count("positive"),
                    "negative_semantic_count": semantics.count("negative"),
                    "placeholder_count": semantics.count("placeholder"),
                    "unknown_count": semantics.count("unknown"),
                }
                checkpoint()
                raise ControlledFillError("question_option_ambiguous")
            report["personal_data_entered"] = True
            checkpoint()
            matching[0].click()
        try:
            wait_for_choice(
                button, desired, lambda: guard(page, main, origin, "Application Questions"),
                semantic=(("positive" if answers[key] else "negative")
                          if key == "optional_ai_screening_consent" else None),
            )
        except ControlledFillError:
            report["question_readback"] = inspect_questions(page, main, origin, answers)
            checkpoint()
            raise
        report["application_questions_verified"] += 1
        checkpoint()
    if not all(item["matches_reviewed"] for item in inspect_questions(page, main, origin, answers)):
        raise ControlledFillError("final_question_readback_mismatch")


def inspect_questions(page, main, origin, answers):
    """Read-only reconciliation: no control clicks, answer values or raw text."""
    from scripts.phase5_cdpq_fresh_iteration import guard, visible
    guard(page, main, origin, "Application Questions")
    groups = main.locator('[data-automation-id^="formField-"]')
    evidence = []
    for index in range(groups.count()):
        group = groups.nth(index)
        label = group.locator('label, legend, [data-automation-id="formLabel"]').first.inner_text()
        key = classify_question(label)
        buttons = visible(group.get_by_role("button"))
        if len(buttons) != 1:
            raise ControlledFillError("question_choice_ambiguous")
        value = " ".join(buttons[0].inner_text().split())
        desired = "Yes" if answers[key] else "No"
        observed = " ".join(buttons[0].inner_text().split())
        semantic_match = (key == "optional_ai_screening_consent"
                          and option_semantic(observed) == ("positive" if answers[key] else "negative"))
        evidence.append({"question_key": key, "matches_reviewed": value == desired or semantic_match,
                         "has_binary_choice": value in {"Yes", "No"},
                         "unselected": value in {"", "Select One"},
                         "semantic_match": semantic_match})
    return evidence


def inspect_question_option_shapes(page, main, origin, answers):
    """Open and close each dropdown without selecting; retain counts, not labels."""
    from scripts.phase5_cdpq_fresh_iteration import guard, visible
    guard(page, main, origin, "Application Questions")
    shapes = []
    groups = main.locator('[data-automation-id^="formField-"]')
    for index in range(groups.count()):
        group = groups.nth(index)
        key = classify_question(group.locator('label, legend, [data-automation-id="formLabel"]').first.inner_text())
        buttons = visible(group.get_by_role("button"))
        if len(buttons) != 1:
            raise ControlledFillError("question_choice_ambiguous")
        buttons[0].click()
        options = wait_for_visible_options(page, lambda: guard(page, main, origin, "Application Questions"))
        shapes.append({"question_key": key, "visible_option_count": len(options),
                       "exact_yes_count": sum(" ".join(item.inner_text().split()) == "Yes" for item in options),
                       "exact_no_count": sum(" ".join(item.inner_text().split()) == "No" for item in options),
                       "desired_exact_present": sum(" ".join(item.inner_text().split()) ==
                                                    ("Yes" if answers[key] else "No") for item in options) == 1})
        page.keyboard.press("Escape")
    return shapes
