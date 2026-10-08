"""Explicit, requisition-scoped answers; no inferred preferences or submission."""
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
    answers = payload.get("answers", {})
    expected = set(PREFIXES.values()) - {"france_work_authorization"}
    if set(answers) != expected or any(type(value) is not bool for value in answers.values()):
        raise ControlledFillError("question_answers_incomplete")
    policy = json.loads((repo_root / "config/eligibility_policy.json").read_text(encoding="utf-8"))
    knowledge = (repo_root / "profile/APPLICATION_KNOWLEDGE_BASE.md").read_text(encoding="utf-8")
    section = knowledge.split("## Work authorization", 1)[1].split("\n## ", 1)[0]
    france = [line.casefold() for line in section.splitlines() if line.startswith("- ") and re.search(r"\bFrance\b", line)]
    if (len(france) != 1 or "authorized" not in france[0] or "not authorized" in france[0]
            or policy["work_authorization"]["FR"]["status"] != "authorized"):
        raise ControlledFillError("france_work_authorization_unverified")
    return {**answers, "france_work_authorization": True}


def wait_for_choice(button, desired, guard_read, *, timeout=5, clock=time.monotonic, pause=time.sleep):
    """Wait for two stable readbacks after one selection; never click again."""
    deadline = clock() + timeout
    stable = 0
    while True:
        guard_read()
        matches = " ".join(button.inner_text().split()) == desired
        stable = stable + 1 if matches else 0
        if stable >= 2:
            return
        if clock() >= deadline:
            raise ControlledFillError("question_readback_mismatch")
        pause(0.15)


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
            button.click()
            option = page.get_by_role("option", name=desired, exact=True)
            option.wait_for(state="visible", timeout=5000)
            guard(page, main, origin, "Application Questions")
            if len(visible(option)) != 1:
                raise ControlledFillError("question_option_ambiguous")
            report["active_question_key"] = key
            report["personal_data_entered"] = True
            checkpoint()
            visible(option)[0].click()
        try:
            wait_for_choice(button, desired, lambda: guard(page, main, origin, "Application Questions"))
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
        evidence.append({"question_key": key, "matches_reviewed": value == desired,
                         "has_binary_choice": value in {"Yes", "No"},
                         "unselected": value in {"", "Select One"}})
    return evidence
