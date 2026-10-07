from __future__ import annotations

import json
import hashlib
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from scripts.phase5_cdpq_controlled_fill_core import (
    ControlledFillError, apply_plan, build_plan, match_live_metadata,
    metadata_difference, wait_for_stable_metadata, approved_conditional_preferred_name,
    approved_phone_layout, mark_step, record_failure, runner_mode,
    require_safe_fill_retry, require_reviewed_empty_retry,
    summarize_ambiguous_fill_report, PlannedField,
    previous_employer_from_verified_history,
)
from scripts.phase5_workday_cdpq_controlled_fill import (
    _LiveControl, _pause_before_browser_close, run_gate,
)


ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"


class FakeControl:
    def __init__(self, value):
        self.value = value
        self.fills = []

    def read(self):
        return self.value

    def fill(self, value):
        self.fills.append(value)
        self.value = value


class FailingControl(FakeControl):
    def __init__(self, value, *, fail_read=False, fail_fill=False):
        super().__init__(value)
        self.fail_read = fail_read
        self.fail_fill = fail_fill

    def read(self):
        if self.fail_read:
            raise RuntimeError("private value and browser URL must not appear")
        return super().read()

    def fill(self, value):
        if self.fail_fill:
            raise RuntimeError("private value and browser URL must not appear")
        super().fill(value)


class Phase5CdpqControlledFillTests(unittest.TestCase):
    def test_exhaustive_employer_history_resolves_only_verified_employer_aliases(self):
        answer = lambda value: {"value": value, "status": "verified", "scope": "application_form"}
        answers = {"employment.history_complete_to_cv_linkedin": answer(True),
                   "employment.employers": answer(["Example Company", "Autre entreprise"])}
        self.assertFalse(previous_employer_from_verified_history(answers, ("CDPQ", "La Caisse")))
        self.assertTrue(previous_employer_from_verified_history(answers, ("Example Company",)))
        answers["employment.history_complete_to_cv_linkedin"] = answer(False)
        with self.assertRaisesRegex(ControlledFillError, "employment_history_incomplete"):
            previous_employer_from_verified_history(answers, ("CDPQ",))

    def test_reviewed_continue_requires_safe_reconciliation_and_rejects_conflicts(self):
        previous = {
            "status": "FAIL", "exact_origin": ORIGIN, "job_requisition_id": "R04871",
            "workflow_stage": "my_information", "personal_data_entered": True,
            "fields_changed": "unknown_after_failure", "continue_clicked": True,
            "application_submitted": False, "failure_category": "continue_result_not_confirmed",
            "checked_at_utc": "2026-10-08T00:00:00+00:00",
        }
        reconciliation = {
            "status": "PASS", "exact_origin": ORIGIN, "job_requisition_id": "R04871",
            "workflow_stage": "my_information", "outcome": "partial_approved", "field_count": 13,
            "personal_data_entered": False, "resume_uploaded": False, "continue_clicked": False,
            "application_submitted": False, "retry_authorized": False,
            "checked_at_utc": "2026-10-08T00:01:00+00:00",
            "counts": {"approved_matches": 9, "empty": 1, "conflicts": 0,
                       "omitted_empty": 3, "omitted_populated": 0},
        }
        kwargs = dict(exact_origin=ORIGIN, job_requisition_id="R04871",
                      allow_reconciled_continue=True, allow_approved_values=True)
        require_reviewed_empty_retry(previous, reconciliation, **kwargs)
        reconciliation["counts"]["conflicts"] = 1
        reconciliation["counts"]["empty"] = 0
        with self.assertRaises(ControlledFillError):
            require_reviewed_empty_retry(previous, reconciliation, **kwargs)
    def test_origin_retry_keeps_browser_open_five_seconds_before_close(self):
        with patch("scripts.phase5_workday_cdpq_controlled_fill.time.sleep") as sleep:
            with redirect_stdout(StringIO()):
                _pause_before_browser_close(requested=True, runtime=object())
            sleep.assert_called_once_with(5)
            sleep.reset_mock()
            _pause_before_browser_close(requested=False, runtime=object())
            _pause_before_browser_close(requested=True, runtime=None)
            sleep.assert_not_called()

    def test_keyboard_mode_types_sequentially_without_fill(self):
        class FakeLocator:
            def __init__(self):
                self.typed = 0
                self.filled = 0

            def press_sequentially(self, value):
                self.typed += 1

            def fill(self, value):
                self.filled += 1

        locator = FakeLocator()
        control = _LiveControl(None, None, "fingerprint", "text", ORIGIN,
                               text_entry_method="keyboard")
        with patch.object(_LiveControl, "_locator", return_value=locator):
            control.fill("private-value")
        self.assertEqual((locator.typed, locator.filled), (1, 0))

    def test_bound_live_control_recovers_transient_single_field_scan(self):
        class Visible:
            def count(self):
                return 11

            def nth(self, position):
                return position

        page = type("Page", (), {"url": ORIGIN})()
        control = _LiveControl(page, object(), "fingerprint", "text", ORIGIN,
                               position=0, expected_count=11)
        with (patch("scripts.phase5_workday_cdpq_controlled_fill._visible_fields",
                    return_value=Visible()),
              patch("scripts.phase5_workday_cdpq_controlled_fill._safe_one_field_metadata",
                    side_effect=[RuntimeError("transient"),
                                 {"field_fingerprint": "fingerprint", "input_type": "text"}]),
              patch("scripts.phase5_workday_cdpq_controlled_fill._safe_field_metadata") as full_scan,
              patch("scripts.phase5_workday_cdpq_controlled_fill.time.sleep")):
            self.assertEqual(control._locator(), 0)
            full_scan.assert_not_called()

    def test_bound_live_control_retries_transient_url_read_but_not_origin_change(self):
        class Page:
            reads = 0

            @property
            def url(self):
                self.reads += 1
                if self.reads == 1:
                    raise RuntimeError("transient browser read")
                return ORIGIN

        class Visible:
            def count(self):
                return 11

            def nth(self, position):
                return position

        page = Page()
        control = _LiveControl(page, object(), "fingerprint", "text", ORIGIN,
                               position=0, expected_count=11)
        with (patch("scripts.phase5_workday_cdpq_controlled_fill._visible_fields",
                    return_value=Visible()),
              patch("scripts.phase5_workday_cdpq_controlled_fill._safe_one_field_metadata",
                    return_value={"field_fingerprint": "fingerprint", "input_type": "text"}),
              patch("scripts.phase5_workday_cdpq_controlled_fill.time.sleep")):
            self.assertEqual(control._locator(), 0)
        self.assertEqual(page.reads, 2)
        wrong_origin = type("Page", (), {"url": "https://other.example"})()
        control = _LiveControl(wrong_origin, object(), "fingerprint", "text", ORIGIN,
                               position=0, expected_count=11)
        with self.assertRaisesRegex(ValueError, "approved CDPQ origin"):
            control._locator()

    def test_bound_live_control_rejects_wrong_fingerprint(self):
        class Visible:
            def count(self):
                return 11

            def nth(self, position):
                return object()

        page = type("Page", (), {"url": ORIGIN})()
        control = _LiveControl(page, object(), "expected", "text", ORIGIN,
                               position=0, expected_count=11)
        with (patch("scripts.phase5_workday_cdpq_controlled_fill._visible_fields",
                    return_value=Visible()),
              patch("scripts.phase5_workday_cdpq_controlled_fill._safe_one_field_metadata",
                    return_value={"field_fingerprint": "wrong", "input_type": "text"}),
              patch("scripts.phase5_workday_cdpq_controlled_fill.time.sleep")):
            with self.assertRaisesRegex(ControlledFillError, "live_field_identity_changed"):
                control._locator()

    def test_second_reviewed_retry_cannot_run_as_unadvanced_or_inspection_mode(self):
        with self.assertRaisesRegex(ControlledFillError, "mode_conflict"):
            run_gate(Path("unused"), second_retry=True)
        with self.assertRaisesRegex(ControlledFillError, "mode_conflict"):
            run_gate(Path("unused"), inspect_only=True,
                     advance_one_stage=True, second_retry=True)
        with self.assertRaisesRegex(ControlledFillError, "mode_conflict"):
            run_gate(Path("unused"), bound_retry=True)
        with self.assertRaisesRegex(ControlledFillError, "mode_conflict"):
            run_gate(Path("unused"), origin_retry=True)
        with self.assertRaisesRegex(ControlledFillError, "mode_conflict"):
            run_gate(Path("unused"), trace_retry=True)
        with self.assertRaisesRegex(ControlledFillError, "mode_conflict"):
            run_gate(Path("unused"), advance_one_stage=True,
                     keyboard_retry=True, bound_retry=True)
        with self.assertRaisesRegex(ControlledFillError, "mode_conflict"):
            run_gate(Path("unused"), advance_one_stage=True,
                     bound_retry=True, origin_retry=True)
        with self.assertRaisesRegex(ControlledFillError, "mode_conflict"):
            run_gate(Path("unused"), advance_one_stage=True,
                     origin_retry=True, trace_retry=True)
        with self.assertRaisesRegex(ControlledFillError, "mode_conflict"):
            run_gate(Path("unused"), reviewed_resume=(
                "phase5_workday_cdpq_a.json", "phase5_workday_cdpq_b.json", "phase5_workday_cdpq_c.json"))
        with self.assertRaisesRegex(ControlledFillError, "invalid_reviewed_report_names"):
            run_gate(Path("unused"), advance_one_stage=True,
                     reviewed_resume=("../outside.json", "b.json", "c.json"))

    def test_reviewed_retry_requires_exact_empty_reconciliation_after_failure(self):
        previous = {
            "status": "FAIL", "exact_origin": ORIGIN,
            "job_requisition_id": "R04871", "workflow_stage": "my_information",
            "personal_data_entered": True, "fields_changed": "unknown_after_failure",
            "continue_clicked": False, "application_submitted": False,
            "checked_at_utc": "2026-10-07T16:54:00+00:00",
        }
        reconciliation = {
            "status": "PASS", "exact_origin": ORIGIN,
            "job_requisition_id": "R04871", "workflow_stage": "my_information",
            "outcome": "all_empty", "field_count": 11,
            "personal_data_entered": False, "resume_uploaded": False,
            "continue_clicked": False, "application_submitted": False,
            "retry_authorized": False,
            "counts": {"approved_matches": 0, "empty": 7, "conflicts": 0,
                       "omitted_empty": 4, "omitted_populated": 0},
            "checked_at_utc": "2026-10-07T21:49:26+00:00",
        }
        require_reviewed_empty_retry(previous, reconciliation,
                                     exact_origin=ORIGIN, job_requisition_id="R04871")
        for changed in (
            {**previous, "continue_clicked": True},
            {**previous, "fields_changed": 1},
            {**previous, "exact_origin": "https://other.example"},
        ):
            with self.assertRaises(ControlledFillError):
                require_reviewed_empty_retry(changed, reconciliation,
                                             exact_origin=ORIGIN, job_requisition_id="R04871")
        for changed in (
            {**reconciliation, "counts": {**reconciliation["counts"], "conflicts": 1}},
            {**reconciliation, "checked_at_utc": previous["checked_at_utc"]},
            {**reconciliation, "outcome": "partial_or_conflicting"},
        ):
            with self.assertRaises(ControlledFillError):
                require_reviewed_empty_retry(previous, changed,
                                             exact_origin=ORIGIN, job_requisition_id="R04871")

    def setUp(self):
        self.fields = [
            {"field_index": i, "field_fingerprint": f"fingerprint-{i}",
             "label": label, "normalized_label": normalized_label,
             "input_type": kind, "required": required, "autocomplete": ""}
            for i, (label, normalized_label, kind, required) in enumerate([
                ("Given Name(s)*", "given_name_s", "text", True),
                ("Family Name*", "family_name", "text", True),
                ("I have a preferred name", "i_have_a_preferred_name", "checkbox", False),
                ("Street Name and Type", "street_name_and_type", "text", False),
                ("City", "city", "text", False), ("Postal Code", "postal_code", "text", False),
            ], 1)
        ]
        keys = ["identity.first_name", "identity.last_name", "identity.has_preferred_name",
                "contact.address_line_1", "contact.city", "contact.postal_code"]
        self.decisions = [
            {"field_fingerprint": f["field_fingerprint"], "label": f["label"],
             "input_type": f["input_type"], "required": f["required"],
             "answer_key": key, "status": "omit_optional" if i == 3 else "ready_profile"}
            for i, (f, key) in enumerate(zip(self.fields, keys, strict=True))
        ]
        self.status = {
            "status": "PASS", "checkpoint": "ready_for_controlled_fill",
            "next_action": "run_controlled_fill_gate", "exact_origin": ORIGIN,
            "job_requisition_id": "R04871", "field_count": 6,
            "ready_field_count": 5, "omitted_optional_count": 1,
            "unresolved_field_count": 0, "missing_required_count": 0,
            "personal_data_entered": False, "application_submitted": False,
            "field_decisions": self.decisions,
        }
        self.metadata = {
            "status": "PASS", "exact_origin": ORIGIN,
            "job_requisition_id": "R04871", "workflow_stage": "my_information",
            "field_values_read": False, "application_submitted": False,
            "field_metadata": self.fields,
        }
        self.answers = {
            key: {"value": value, "status": "verified", "scope": "application_form"}
            for key, value in [
                ("identity.first_name", "Yann-Emmanuel"),
                ("identity.last_name", "BROU"),
                ("identity.has_preferred_name", True),
                ("contact.city", "Nanterre"),
                ("contact.postal_code", "92000"),
            ]
        }

    def plan(self):
        return build_plan(self.status, self.metadata, self.answers,
                          exact_origin=ORIGIN, job_requisition_id="R04871")

    def test_five_verified_values_omit_street_and_check_readback(self):
        plan = self.plan()
        self.assertEqual((len(plan), sum(p.omit for p in plan)), (6, 1))
        self.assertIsNone(plan[3].value)
        controls = [FakeControl(False if i == 2 else "") for i in range(6)]
        self.assertEqual(apply_plan(plan, controls), (5, 5))
        self.assertEqual(controls[3].fills, [])
        self.assertEqual(apply_plan(plan, controls), (0, 5))

    def test_existing_conflict_blocks_all_mutations(self):
        controls = [FakeControl(False if i == 2 else "") for i in range(6)]
        controls[4].value = "Unknown city"
        with self.assertRaisesRegex(ControlledFillError, "existing_field_value_conflict"):
            apply_plan(self.plan(), controls)
        self.assertFalse(any(control.fills for control in controls))

    def test_preflight_browser_error_leaves_no_mutation_checkpoint(self):
        controls = [FakeControl(False if i == 2 else "") for i in range(6)]
        controls[4] = FailingControl("", fail_read=True)
        checkpoints = []
        with self.assertRaisesRegex(ControlledFillError, "field_preflight_read_failed") as result:
            apply_plan(self.plan(), controls, before_mutation=lambda: checkpoints.append("write"))
        self.assertEqual(checkpoints, [])
        self.assertFalse(any(control.fills for control in controls))
        self.assertNotIn("private value", str(result.exception))

    def test_mutation_checkpoint_precedes_uncertain_browser_fill(self):
        controls = [FakeControl(False if i == 2 else "") for i in range(6)]
        controls[0] = FailingControl("", fail_fill=True)
        checkpoints = []
        with self.assertRaisesRegex(ControlledFillError, "field_mutation_result_unknown"):
            apply_plan(self.plan(), controls, before_mutation=lambda: checkpoints.append("write"))
        self.assertEqual(checkpoints, ["write"])
        self.assertFalse(any(control.fills for control in controls))

    def test_progress_survives_late_checkbox_failure(self):
        controls = [FakeControl(False if i == 2 else "") for i in range(6)]
        controls[2] = FailingControl(False, fail_fill=True)
        progress = []
        fields = []
        with self.assertRaisesRegex(ControlledFillError, "field_mutation_result_unknown"):
            apply_plan(self.plan(), controls,
                       on_progress=lambda c, v: progress.append((c, v)),
                       on_field=lambda field: fields.append(field.input_type))
        self.assertEqual(progress[-1], (4, 4))
        self.assertEqual(fields[-1], "checkbox")

    def test_filled_street_cannot_be_silently_ignored(self):
        controls = [FakeControl(False if i == 2 else "") for i in range(6)]
        controls[3].value = "Old street"
        with self.assertRaisesRegex(ControlledFillError, "omitted_field_already_populated"):
            apply_plan(self.plan(), controls)
        self.assertFalse(any(control.fills for control in controls))

    def test_changed_origin_or_mapping_blocks_before_values(self):
        self.status["exact_origin"] = "https://another.wd10.myworkdayjobs.com"
        with self.assertRaisesRegex(ControlledFillError, "checkpoint_precondition_failed"):
            self.plan()
        self.status["exact_origin"] = ORIGIN
        self.decisions[0]["answer_key"] = "contact.city"
        with self.assertRaisesRegex(ControlledFillError, "field_answer_mapping_changed"):
            self.plan()
        self.decisions[0]["answer_key"] = "identity.first_name"
        self.decisions[0]["field_fingerprint"] = "wrong"
        with self.assertRaisesRegex(ControlledFillError, "field_plan_mismatch"):
            self.plan()

    def test_no_private_reference_or_unverified_answer_is_filled(self):
        self.decisions[0]["status"] = "ready_private"
        with self.assertRaisesRegex(ControlledFillError, "secure_answer_resolution_required"):
            self.plan()
        self.decisions[0]["status"] = "ready_profile"
        self.answers["identity.first_name"]["status"] = "unverified"
        with self.assertRaisesRegex(ControlledFillError, "profile_answer_unverified"):
            self.plan()

    def test_wrong_type_and_extra_field_block(self):
        self.answers["identity.has_preferred_name"]["value"] = "yes"
        with self.assertRaisesRegex(ControlledFillError, "profile_answer_type_invalid"):
            self.plan()
        self.answers["identity.has_preferred_name"]["value"] = True
        self.metadata["field_metadata"] = self.fields + [dict(self.fields[0])]
        with self.assertRaisesRegex(ControlledFillError, "field_plan_count_changed"):
            self.plan()

    def test_safe_reordering_can_bind_exact_approved_fields(self):
        observed = [self.fields[2], self.fields[0], self.fields[1], *self.fields[3:]]
        positions = match_live_metadata(self.fields, observed)
        self.assertEqual(positions, [1, 2, 0, 3, 4, 5])
        controls = [FakeControl(False if field["input_type"] == "checkbox" else "")
                    for field in observed]
        approved_order = [controls[index] for index in positions]
        self.assertEqual(apply_plan(self.plan(), approved_order), (5, 5))
        self.assertEqual(controls[1].read(), "Yann-Emmanuel")
        self.assertEqual(controls[0].read(), True)

    def test_new_or_required_field_blocks_and_reports_only_metadata(self):
        observed = self.fields + [{
            "field_index": 7, "field_fingerprint": "new-field",
            "label": "Preferred Name", "normalized_label": "preferred_name",
            "input_type": "text", "required": True, "value": "must-stay-private",
        }]
        difference = metadata_difference(self.fields, observed)
        self.assertEqual(difference["observed_count"], 7)
        self.assertEqual(difference["observed_only"][0]["label"], "Preferred Name")
        self.assertNotIn("must-stay-private", json.dumps(difference))
        with self.assertRaisesRegex(ControlledFillError, "live_field_metadata_changed"):
            match_live_metadata(self.fields, observed)
        changed = [dict(field) for field in self.fields]
        changed[0]["required"] = False
        with self.assertRaisesRegex(ControlledFillError, "live_field_metadata_changed"):
            match_live_metadata(self.fields, changed)

    def test_duplicate_fingerprint_is_blocked(self):
        observed = [dict(field) for field in self.fields]
        observed[1]["field_fingerprint"] = observed[0]["field_fingerprint"]
        with self.assertRaisesRegex(ControlledFillError, "live_field_metadata_changed"):
            match_live_metadata(self.fields, observed)

    def test_transient_layout_waits_then_accepts_three_stable_snapshots(self):
        ticks = [0.0]
        sequence = [self.fields[:-1], self.fields + [{"field_fingerprint": "loading"}],
                    self.fields, self.fields, self.fields]
        reads = []

        def read_fields():
            value = sequence[len(reads)]
            reads.append(value)
            return value

        result = wait_for_stable_metadata(
            read_fields, expected=self.fields, timeout_seconds=2,
            interval_seconds=0.2, clock=lambda: ticks[0],
            pause=lambda duration: ticks.__setitem__(0, ticks[0] + duration),
        )
        self.assertIs(result, self.fields)
        self.assertEqual(len(reads), 5)

    def test_persistent_new_field_times_out_without_mutation(self):
        ticks = [0.0]
        unexpected = self.fields + [{"field_fingerprint": "new"}]
        with self.assertRaisesRegex(ControlledFillError, "stable_field_metadata_not_observed"):
            wait_for_stable_metadata(
                lambda: unexpected, expected=self.fields,
                timeout_seconds=0.4, interval_seconds=0.2,
                clock=lambda: ticks[0],
                pause=lambda duration: ticks.__setitem__(0, ticks[0] + duration),
            )

    def phone_fields(self):
        return [
            {"field_fingerprint": hashlib.sha256(f"{ORIGIN}\n{label}\n{kind}".encode()).hexdigest()[:16],
             "normalized_label": label, "label": label.replace("_", " ").title(),
             "input_type": kind, "required": required}
            for label, kind, required in [
                ("yes", "radio", False), ("phone_extension", "text", False),
                ("no", "radio", False), ("country_phone_code", "text", True),
                ("phone_number", "text", True),
            ]
        ]

    def test_reviewed_phone_layout_uses_only_verified_number_and_omits_optional_choices(self):
        self.answers["contact.phone"] = {
            "value": "+33 6 00 00 00 00", "status": "verified", "scope": "application_form",
        }
        observed = self.fields + self.phone_fields()
        layout, planned = approved_phone_layout(self.fields, observed, self.answers, exact_origin=ORIGIN)
        self.assertEqual(len(layout), 11)
        self.assertEqual([(item.answer_key, item.omit) for item in planned],
                         [("", True), ("", True), ("", True),
                          ("contact.phone", False), ("contact.phone", False)])
        self.assertEqual([item.value for item in planned if not item.omit], ["+33", "600000000"])
        controls = [FakeControl(False if field.input_type == "radio" else "") for field in planned]
        self.assertEqual(apply_plan(planned, controls), (2, 2))
        self.assertFalse(any(controls[i].fills for i in range(3)))
        controls[0].value = True
        with self.assertRaisesRegex(ControlledFillError, "omitted_field_already_populated"):
            apply_plan(planned, controls)

    def test_required_radio_group_is_never_silently_omitted(self):
        self.answers["contact.phone"] = {
            "value": "+33 6 00 00 00 00", "status": "verified", "scope": "application_form",
        }
        additions = self.phone_fields()
        for field in additions:
            if field["input_type"] == "radio":
                field.update(field_context="formField-candidateIsPreviousWorker", group_required=True)
        with self.assertRaisesRegex(ControlledFillError, "previous_worker_answer_required"):
            approved_phone_layout(self.fields, self.fields + additions, self.answers, exact_origin=ORIGIN)
        self.answers["employment.cdpq_previous_worker"] = {
            "value": False, "status": "verified", "scope": "application_form",
        }
        _, plan = approved_phone_layout(self.fields, self.fields + additions, self.answers, exact_origin=ORIGIN)
        radio_plan = [field for field in plan if field.input_type == "radio"]
        self.assertEqual([(field.value, field.omit) for field in radio_plan], [(None, True), (True, False)])

    def test_phone_layout_stops_on_missing_pair_unknown_fields_or_unverified_answer(self):
        self.answers["contact.phone"] = {
            "value": "+33 6 00 00 00 00", "status": "verified", "scope": "application_form",
        }
        observed = self.fields + self.phone_fields()
        with self.assertRaisesRegex(ControlledFillError, "phone_layout_needs_classification"):
            approved_phone_layout(self.fields, observed[:-1], self.answers, exact_origin=ORIGIN)
        wrong = [dict(field) for field in observed]
        wrong[-1]["required"] = False
        with self.assertRaisesRegex(ControlledFillError, "phone_field_identity_changed"):
            approved_phone_layout(self.fields, wrong, self.answers, exact_origin=ORIGIN)
        self.answers["contact.phone"]["status"] = "unverified"
        with self.assertRaisesRegex(ControlledFillError, "phone_answer_unverified"):
            approved_phone_layout(self.fields, observed, self.answers, exact_origin=ORIGIN)

    def test_stability_waits_for_reviewed_phone_section(self):
        self.answers["contact.phone"] = {
            "value": "+33 6 00 00 00 00", "status": "verified", "scope": "application_form",
        }
        full = self.fields + self.phone_fields()
        sequence = [self.fields, self.fields, full, full, full]
        ticks = [0.0]
        reads = []
        def read_fields():
            result = sequence[len(reads)]
            reads.append(result)
            return result
        def accept(fields):
            try:
                approved_phone_layout(self.fields, fields, self.answers, exact_origin=ORIGIN)
                return True
            except ControlledFillError:
                return False
        result = wait_for_stable_metadata(
            read_fields, accept=accept, timeout_seconds=2, interval_seconds=0.2,
            clock=lambda: ticks[0], pause=lambda duration: ticks.__setitem__(0, ticks[0] + duration),
        )
        self.assertIs(result, full)
        self.assertEqual(len(reads), 5)

    def test_approved_preferred_name_conditional_field(self):
        observed = self.fields + [{
            "field_index": 7, "field_fingerprint": "preferred",
            "normalized_label": "preferred_name", "input_type": "text", "required": True,
        }]
        self.answers["identity.preferred_name"] = {
            "value": "Yann", "status": "verified", "scope": "application_form",
        }
        field = approved_conditional_preferred_name(self.fields, observed, self.answers)
        self.assertEqual(field.answer_key, "identity.preferred_name")
        self.assertEqual(field.value, "Yann")
        self.assertIsNone(approved_conditional_preferred_name(self.fields, self.fields, self.answers))
        observed.append({"field_fingerprint": "unexpected", "input_type": "text"})
        with self.assertRaisesRegex(ControlledFillError, "dynamic_field_layout_ambiguous"):
            approved_conditional_preferred_name(self.fields, observed, self.answers)

    def test_unknown_conditional_field_stops_for_classification(self):
        observed = self.fields + [{
            "field_fingerprint": "other", "normalized_label": "preferred_last_name",
            "input_type": "text", "required": True,
        }]
        with self.assertRaisesRegex(ControlledFillError, "dynamic_field_needs_classification"):
            approved_conditional_preferred_name(self.fields, observed, self.answers)

    def test_failure_categories_do_not_include_values(self):
        secret = "do-not-print-user-value"
        self.answers["identity.first_name"]["value"] = secret
        self.answers["identity.last_name"]["value"] = ""
        with self.assertRaises(ControlledFillError) as result:
            self.plan()
        self.assertNotIn(secret, str(result.exception))
        self.assertNotIn(secret, json.dumps(self.status))

    def test_browser_failure_diagnostic_excludes_exception_text_and_rejects_arbitrary_steps(self):
        class FakePage:
            def is_closed(self):
                return True

        report = {}
        mark_step(report, "field_readback_and_fill")
        record_failure(report, RuntimeError("secret-form-value-or-url"), FakePage())
        self.assertEqual(report, {
            "failure_step": "field_readback_and_fill",
            "failure_category": "RuntimeError",
            "browser_page_closed_on_failure": True,
        })
        with self.assertRaisesRegex(ValueError, "unknown_failure_step"):
            mark_step(report, "secret-form-value-or-url")

    def test_wrapped_browser_failure_records_only_allowlisted_cause(self):
        try:
            raise RuntimeError("Timeout while filling private-value@example.com")
        except RuntimeError as cause:
            try:
                raise ControlledFillError("field_mutation_result_unknown") from cause
            except ControlledFillError as failure:
                report = {}
                record_failure(report, failure, None)
        self.assertEqual(report["failure_cause_category"], "browser_timeout")
        self.assertNotIn("private-value", json.dumps(report))

    def test_failure_report_keeps_only_allowlisted_code_sites(self):
        plan = [PlannedField("fingerprint", "identity.first_name", "text", "private-value")]
        with self.assertRaises(ControlledFillError) as failure:
            apply_plan(plan, [FailingControl("", fail_fill=True)])
        report = {}
        record_failure(report, failure.exception, None)
        self.assertTrue(any(":apply_plan:" in site
                            for site in report["failure_cause_code_sites"]))
        self.assertNotIn("private-value", json.dumps(report))

    def test_nested_keyboard_failure_keeps_only_safe_categories(self):
        try:
            raise RuntimeError("Element is detached; private-value@example.com")
        except RuntimeError as root:
            try:
                raise ControlledFillError("keyboard_entry_failed") from root
            except ControlledFillError as cause:
                try:
                    raise ControlledFillError("field_mutation_result_unknown") from cause
                except ControlledFillError as failure:
                    report = {}
                    record_failure(report, failure, None)
        self.assertEqual(report["failure_cause_category"], "keyboard_entry_failed")
        self.assertEqual(report["failure_root_category"], "element_detached")
        self.assertNotIn("private-value", json.dumps(report))

    def test_old_and_new_one_session_launchers_both_run_headless(self):
        self.assertEqual(runner_mode(["--advance-one-stage"]), (False, True, True))
        self.assertEqual(runner_mode(["--advance-one-stage", "--headless"]), (False, True, True))
        self.assertEqual(runner_mode(["--inspect-fields"]), (True, False, True))
        with self.assertRaisesRegex(ControlledFillError, "unsupported_mode"):
            runner_mode(["--headed"])

    def test_prior_ambiguous_fill_blocks_another_attempt(self):
        previous = {
            "exact_origin": ORIGIN, "job_requisition_id": "R04871",
            "continue_clicked": False, "personal_data_entered": False,
            "fields_changed": 0,
        }
        def check(report):
            require_safe_fill_retry(
                report, exact_origin=ORIGIN, job_requisition_id="R04871"
            )
        check(previous)
        for changes in (
            {"personal_data_entered": True, "fields_changed": "unknown_after_failure"},
            {"personal_data_entered": True, "fields_changed": 0},
            {"personal_data_entered": False, "fields_changed": 1},
            {"personal_data_entered": False, "fields_changed": "unknown_after_failure"},
            {"personal_data_entered": None},
        ):
            with self.subTest(changes=changes), self.assertRaisesRegex(
                ControlledFillError, "fill_attempt_requires_reconciliation"
            ):
                check(previous | changes)
        with self.assertRaisesRegex(ControlledFillError, "continue_attempt_requires_reconciliation"):
            check(previous | {"continue_clicked": True})
        with self.assertRaisesRegex(ControlledFillError, "previous_pilot_binding_mismatch"):
            check(previous | {"job_requisition_id": "different"})

    def test_reconcile_report_cannot_run_live_or_emit_values(self):
        from scripts import phase5_workday_cdpq_controlled_fill as runner

        secret = "private-form-value-must-not-appear"
        report = {
            "status": "FAIL", "failure_category": secret,
            "failure_step": secret, "workflow_stage": "my_information",
            "browser_headless": False, "personal_data_entered": True,
            "fields_changed": "unknown_after_failure", "fields_verified": 0,
            "continue_clicked": False, "new_field_metadata": [{"value": secret}],
        }
        summary = summarize_ambiguous_fill_report(report)
        self.assertEqual(summary["mutation_outcome"], "unknown")
        self.assertNotIn(secret, json.dumps(summary))
        output = StringIO()
        with patch.object(runner, "_load_json", return_value=report), \
                patch.object(runner, "run_gate") as live_runner, \
                patch.object(runner, "_write_safe_report") as report_writer, \
                patch.object(runner.sys, "argv", ["runner", "--reconcile-report"]), \
                redirect_stdout(output):
            self.assertEqual(runner.main(), 0)
        live_runner.assert_not_called()
        report_writer.assert_not_called()
        self.assertNotIn(secret, output.getvalue())


if __name__ == "__main__":
    unittest.main()
