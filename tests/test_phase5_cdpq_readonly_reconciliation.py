from __future__ import annotations

import inspect
import unittest

from scripts.phase5_cdpq_controlled_fill_core import ControlledFillError, PlannedField
from scripts.phase5_workday_cdpq_readonly_reconciliation import (
    POST_RETRY_REPORT_NAME, POST_SECOND_RETRY_REPORT_NAME, REPORT_NAME,
    POST_KEYBOARD_RETRY_REPORT_NAME, KEYBOARD_RETRY_REPORT_NAME,
    POST_BOUND_RETRY_REPORT_NAME, BOUND_RETRY_REPORT_NAME,
    POST_ORIGIN_RETRY_REPORT_NAME, ORIGIN_RETRY_REPORT_NAME,
    REVIEWED_RETRY_REPORT_NAME, SECOND_RETRY_REPORT_NAME,
    classify_values, require_ambiguous_pilot, run_reconciliation,
)


ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"


class ReadonlyReconciliationTests(unittest.TestCase):
    def test_post_retry_uses_distinct_failure_and_observation_reports(self):
        self.assertNotEqual(POST_RETRY_REPORT_NAME, REPORT_NAME)
        self.assertNotEqual(REVIEWED_RETRY_REPORT_NAME, REPORT_NAME)
        self.assertNotEqual(POST_RETRY_REPORT_NAME, REVIEWED_RETRY_REPORT_NAME)
        self.assertEqual(len({REPORT_NAME, POST_RETRY_REPORT_NAME,
                              POST_SECOND_RETRY_REPORT_NAME,
                              POST_KEYBOARD_RETRY_REPORT_NAME,
                              KEYBOARD_RETRY_REPORT_NAME,
                              POST_BOUND_RETRY_REPORT_NAME,
                              BOUND_RETRY_REPORT_NAME,
                              POST_ORIGIN_RETRY_REPORT_NAME,
                              ORIGIN_RETRY_REPORT_NAME,
                              REVIEWED_RETRY_REPORT_NAME,
                              SECOND_RETRY_REPORT_NAME}), 11)

    def test_only_ambiguous_unadvanced_pilot_is_accepted(self):
        previous = {
            "status": "FAIL", "exact_origin": ORIGIN,
            "job_requisition_id": "R04871", "workflow_stage": "my_information",
            "personal_data_entered": True, "fields_changed": "unknown_after_failure",
            "continue_clicked": False, "application_submitted": False,
        }
        require_ambiguous_pilot(previous, origin=ORIGIN, requisition="R04871")
        for key, value in (("continue_clicked", True), ("application_submitted", True),
                           ("exact_origin", "https://other.example"),
                           ("fields_changed", 0)):
            changed = {**previous, key: value}
            with self.subTest(key=key), self.assertRaises(ControlledFillError):
                require_ambiguous_pilot(changed, origin=ORIGIN, requisition="R04871")

    def test_counts_only_and_never_calls_a_write_method(self):
        plan = [
            PlannedField("1", "a", "text", "private-approved"),
            PlannedField("2", "b", "text", "private-approved"),
            PlannedField("3", "c", "text", "private-approved"),
            PlannedField("4", "", "radio", None, True),
            PlannedField("5", "", "text", None, True),
        ]
        current = {"1": "private-approved", "2": "", "3": "private-other",
                   "4": True, "5": ""}
        counts = classify_values(plan, lambda field: current[field.fingerprint])
        self.assertEqual(counts, {"approved_matches": 1, "empty": 1,
                                  "conflicts": 1, "omitted_empty": 1,
                                  "omitted_populated": 1})
        self.assertNotIn("private", repr(counts))

    def test_runner_has_no_application_write_or_advance_call(self):
        source = inspect.getsource(run_reconciliation)
        for forbidden in (".fill(", ".check(", ".uncheck(",
                          "_advance_to_my_experience(", "apply_plan(",
                          "set_input_files(", "upload_file("):
            self.assertNotIn(forbidden, source)
        # Only the two sign-in buttons are clicked; no application-stage button is.
        self.assertEqual(source.count(".click()"), 2)


if __name__ == "__main__":
    unittest.main()
