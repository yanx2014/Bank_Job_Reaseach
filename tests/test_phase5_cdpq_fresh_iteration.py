from __future__ import annotations

import inspect
import ast
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from scripts.phase5_cdpq_controlled_fill_core import ControlledFillError, PlannedField, SAFE_FAILURE_STEPS
from scripts.phase5_cdpq_fresh_iteration import (
    information_plan, refill, run, continue_once, attach_safe_network_diagnostics,
    load_error_instruction,
    recover_initial_loading,
    wait_for_user_close,
)
from scripts.phase5_workday_cdpq_field_metadata_inventory import _normalize_field_metadata

ORIGIN = "https://cdpq-fixture.invalid"


class Control:
    def __init__(self, value):
        self.value = value
        self.writes = 0

    def read(self):
        return self.value

    def fill(self, value):
        self.value = value
        self.writes += 1


def fixture(preferred=False):
    definitions = [
        ("Given Name(s)*", "text", True, "formField-legalName--firstName"),
        ("Family Name*", "text", True, "formField-legalName--lastName"),
        ("I have a preferred name", "checkbox", False, "formField-havePreferredName"),
        ("Street Name and Type", "text", False, "formField-addressLine1"),
        ("City*", "text", True, "formField-city"),
        ("Postal Code*", "text", True, "formField-postalCode"),
        ("Country Phone Code*", "text", True, "formField-countryPhoneCode"),
        ("Phone Number*", "text", True, "formField-phoneNumber"),
        ("Phone Extension", "text", False, "formField-phoneExtension"),
        ("Yes", "radio", False, "formField-candidateIsPreviousWorker"),
        ("No", "radio", False, "formField-candidateIsPreviousWorker"),
    ]
    if preferred:
        definitions += [("Given Name(s)*", "text", True, "formField-preferredName--firstName"),
                        ("Family Name*", "text", True, "formField-preferredName--lastName")]
    fields = _normalize_field_metadata([
        {"label": label, "input_type": kind, "required": required, "field_context": context,
         "group_required": context == "formField-candidateIsPreviousWorker"}
        for label, kind, required, context in definitions], exact_origin=ORIGIN)
    answers = {key: {"status": "verified", "scope": "application_form", "value": value}
               for key, value in {"identity.first_name": "Example", "identity.last_name": "Candidate",
                                  "identity.has_preferred_name": True, "identity.preferred_name": "Test",
                                  "contact.city": "Example", "contact.postal_code": "00000",
                                  "contact.phone": "+33 6 00 00 00 00",
                                  "employment.cdpq_previous_worker": False}.items()}
    answers["contact.address_line_1"] = {"status": "missing", "scope": "street_field_only", "value": None}
    return fields, answers


class FreshIterationTests(unittest.TestCase):
    def test_question_reconciliation_disallows_mutating_modes(self):
        for mode in ({"authorized_fill": True}, {"authorized_fill": False, "to_review": True},
                     {"authorized_fill": False, "through_experience": True}):
            with self.assertRaisesRegex(ControlledFillError, "readonly_mode_disallows_fill"):
                run(None, "unused", questions_readonly=True, **mode)

    def test_normal_user_close_preserves_review_success(self):
        state = {"closed": False}
        def close_during_wait(timeout):
            state["closed"] = True
            raise RuntimeError("Page closed")
        page = SimpleNamespace(is_closed=lambda: state["closed"], wait_for_timeout=close_during_wait)
        wait_for_user_close(page)

    def test_plans_empty_or_restored_preferred_layout_from_live_metadata(self):
        for preferred, count in ((False, 11), (True, 13)):
            fields, answers = fixture(preferred)
            plan = information_plan(fields, answers, ORIGIN)
            self.assertEqual(len(plan), count)
            self.assertEqual(sum(field.omit for field in plan), 3)

    def test_unknown_duplicate_or_required_missing_field_fails(self):
        fields, answers = fixture()
        for changed in (fields + [fields[0]], fields[:-1],
                        [{**f, "required": True} if f["normalized_label"] == "street_name_and_type" else f for f in fields]):
            with self.assertRaises(ControlledFillError):
                information_plan(changed, answers, ORIGIN)

    def test_replays_current_verified_source_not_old_draft_value(self):
        plan = [PlannedField("a", "identity.first_name", "text", "Reviewed")]
        controls = [Control("Old draft")]
        verified = []
        refill(plan, controls, lambda f: None, verified.append)
        self.assertEqual(controls[0].read(), "Reviewed")
        self.assertEqual(controls[0].writes, 1)
        self.assertEqual(len(verified), 1)
        refill(plan, controls, lambda f: None, lambda f: None)
        self.assertEqual(controls[0].writes, 2)

    def test_missing_optional_source_does_not_erase_existing_content(self):
        plan = [PlannedField("a", "", "text", None, True)]
        controls = [Control("Unverified draft")]
        with self.assertRaisesRegex(ControlledFillError, "unverified_optional_draft_value"):
            refill(plan, controls, lambda f: None, lambda f: None)
        self.assertEqual(controls[0].writes, 0)

    def test_runner_never_loads_runtime_checkpoint_or_previous_browser_profile(self):
        source = inspect.getsource(run)
        self.assertIn("browser.new_context", source)
        self.assertIn("return_to_first_page", source)
        self.assertNotIn("launch_persistent", source)
        self.assertNotIn("previous_report", source)
        self.assertNotIn("reconciliation_report", source)
        self.assertIn("final_submission_forbidden", inspect.getsource(continue_once))

    def test_every_failure_step_is_a_known_safe_code(self):
        tree = ast.parse(inspect.getsource(run))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "mark_step":
                self.assertIn(node.args[1].value, SAFE_FAILURE_STEPS)

    def test_network_diagnostics_never_include_url_or_error_text(self):
        events = {}
        page = SimpleNamespace(on=lambda event, handler: events.__setitem__(event, handler))
        report = {}
        attach_safe_network_diagnostics(page, report, ORIGIN)
        request = SimpleNamespace(url=ORIGIN + "/wday/cxs/private-secret?token=never-log",
                                  resource_type="fetch", method="POST", failure="net::ERR_ABORTED")
        events["response"](SimpleNamespace(status=500, request=request))
        events["requestfailed"](request)
        events["pageerror"](ValueError("TypeError private-secret never-log"))
        self.assertEqual(report["network_failures"][0]["status"], 500)
        for forbidden in ("private-secret", "never-log", ORIGIN):
            self.assertNotIn(forbidden, repr(report))

    def test_page_recovery_honors_specific_instructions(self):
        for text, expected in (
            ("Something went wrong", "no_specific_instruction"),
            ("Something went wrong. Please refresh the page.", "reload_instructed"),
            ("Please try again", "retry_instructed"),
            ("Too many requests; please try again later", "wait_or_support"),
            ("Contact support", "wait_or_support"),
            ("Your session has expired. Sign in again", "reauthentication_required"),
        ):
            self.assertEqual(load_error_instruction(text), expected)

    def test_reload_is_once_and_only_before_application_mutations(self):
        reloads = []
        page = SimpleNamespace(url=ORIGIN + "/application", locator=lambda _: SimpleNamespace(inner_text=lambda: "Something went wrong"),
                               reload=lambda **kw: reloads.append(kw))
        report = {"personal_data_entered": False, "continue_clicked": False}
        with patch("scripts.phase5_cdpq_fresh_iteration._challenge_present", return_value=False):
            recover_initial_loading(page, None, ORIGIN, report, lambda: None)
            self.assertEqual(len(reloads), 1)
            with self.assertRaisesRegex(ControlledFillError, "load_recovery_not_safe"):
                recover_initial_loading(page, None, ORIGIN, report, lambda: None)
            for key in ("personal_data_entered", "continue_clicked"):
                changed = {"personal_data_entered": False, "continue_clicked": False, key: True}
                with self.assertRaisesRegex(ControlledFillError, "load_recovery_not_safe"):
                    recover_initial_loading(page, None, ORIGIN, changed, lambda: None)
        self.assertEqual(len(reloads), 1)


if __name__ == "__main__":
    unittest.main()
