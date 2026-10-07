from __future__ import annotations

import unittest
from pathlib import Path

from ats_automation.adapters import (
    AdapterError,
    BrowserIntegrationRequired,
    FieldInspection,
    FormSnapshot,
    GreenhouseAdapter,
    SuccessFactorsAdapter,
    WorkdayAdapter,
    WorkdayStage,
)


FIXTURES = Path(__file__).parent / "fixtures"
EMAIL = "yann.brou222@outlook.com"


class GreenhouseAdapterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.adapter = GreenhouseAdapter.from_fixture(FIXTURES / "greenhouse_application.json")

    def test_detects_greenhouse(self) -> None:
        self.assertTrue(self.adapter.detect(self.adapter.inspect().origin, ""))

    def test_other_is_used_only_after_exact_school_search(self) -> None:
        choice = self.adapter.choose_option(
            "school",
            "ECE Paris",
            aliases=("ECE - École d'ingénieurs",),
            allow_other=True,
        )
        self.assertEqual(choice, "Other")
        self.assertNotEqual(choice, "University of Paris")

    def test_verified_disciplines_are_selected_from_complete_options(self) -> None:
        self.adapter.fill(
            {
                "first_name": "Yann-Emmanuel",
                "email": EMAIL,
                "school": "Other",
                "undergraduate_disciplines": ["Cybersecurity", "Entrepreneurship"],
                "resume": "recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf",
                "job_alerts": False,
            }
        )
        self.assertEqual(self.adapter.validate(), ())

    def test_adapter_cannot_submit_during_phase_two(self) -> None:
        with self.assertRaises(BrowserIntegrationRequired):
            self.adapter.submit("approval-id")

    def test_wrong_language_cv_is_blocked(self) -> None:
        self.adapter.fill({"resume": "recherche_emploi/cv/pdf/CV_Yann-Emmanuel_BROU.pdf"})
        self.assertIn(
            "wrong_cv_language_or_path",
            {issue.code for issue in self.adapter.validate()},
        )


class SuccessFactorsAdapterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.adapter = SuccessFactorsAdapter.from_fixture(
            FIXTURES / "successfactors_application.json"
        )

    def test_detects_successfactors(self) -> None:
        self.assertTrue(self.adapter.detect(self.adapter.inspect().origin, ""))

    def test_email_confirmation_is_allowed_but_must_match(self) -> None:
        self.adapter.fill(
            {
                "email": EMAIL,
                "email_confirmation": "wrong@example.test",
                "country": "Luxembourg",
                "work_authorization": "Yes",
                "privacy": True,
                "talent_community": False,
                "resume": "recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf",
            }
        )
        self.assertIn(
            "email_confirmation_mismatch",
            {issue.code for issue in self.adapter.validate()},
        )

    def test_valid_successfactors_plan(self) -> None:
        self.adapter.fill(
            {
                "email": EMAIL,
                "email_confirmation": EMAIL,
                "country": "Luxembourg",
                "work_authorization": "Yes",
                "privacy": True,
                "talent_community": False,
                "resume": "recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf",
            }
        )
        self.assertEqual(self.adapter.validate(), ())

    def test_unapproved_email_is_blocked(self) -> None:
        self.adapter.fill(
            {"email": "another@example.test", "email_confirmation": "another@example.test"}
        )
        self.assertIn(
            "unapproved_candidate_email",
            {issue.code for issue in self.adapter.validate()},
        )

    def test_marketing_opt_in_is_blocking(self) -> None:
        self.adapter.fill({"talent_community": True})
        self.assertIn("marketing_opt_in", {issue.code for issue in self.adapter.validate()})


class WorkdayAdapterTests(unittest.TestCase):
    ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"

    def test_detects_workday_and_classifies_all_observed_stages(self) -> None:
        adapter = WorkdayAdapter(
            FormSnapshot(
                self.ORIGIN,
                "Workday",
                (),
                "",
                workflow_stage="account",
                workflow_step_count=5,
            )
        )
        self.assertTrue(adapter.detect(self.ORIGIN + "/en-US/CDPQ/job/123", ""))
        self.assertEqual(WorkdayAdapter.classify_stage("Create Account"), WorkdayStage.ACCOUNT)
        self.assertEqual(
            WorkdayAdapter.classify_stage("My Information"),
            WorkdayStage.MY_INFORMATION,
        )
        self.assertEqual(WorkdayAdapter.classify_stage("My Experience"), WorkdayStage.MY_EXPERIENCE)
        self.assertEqual(
            WorkdayAdapter.classify_stage("Application Questions"),
            WorkdayStage.APPLICATION_QUESTIONS,
        )
        self.assertEqual(WorkdayAdapter.classify_stage("Review"), WorkdayStage.REVIEW)

    def test_intermediate_stage_requires_one_continue_and_forbids_submit(self) -> None:
        snapshot = FormSnapshot(
            origin=self.ORIGIN,
            platform="Workday",
            fields=(
                FieldInspection("first_name", "First Name", "text", True),
                FieldInspection(
                    "next",
                    "Save and Continue",
                    "button",
                    False,
                    semantic="stage_continue",
                ),
            ),
            final_action_label="",
            workflow_stage="my_information",
            workflow_step=2,
            workflow_step_count=5,
            continue_action_label="Save and Continue",
        )
        adapter = WorkdayAdapter(snapshot)
        adapter.fill({"first_name": "Yann-Emmanuel"})
        self.assertEqual(adapter.validate(), ())

    def test_authenticated_progress_may_hide_completed_account_stage(self) -> None:
        snapshot = FormSnapshot(
            origin=self.ORIGIN,
            platform="Workday",
            fields=(
                FieldInspection("first_name", "First Name", "text", True),
                FieldInspection(
                    "next",
                    "Save and Continue",
                    "button",
                    False,
                    semantic="stage_continue",
                ),
            ),
            final_action_label="",
            workflow_stage="my_information",
            workflow_step=1,
            workflow_step_count=4,
            continue_action_label="Save and Continue",
        )
        adapter = WorkdayAdapter(snapshot)
        adapter.fill({"first_name": "Yann-Emmanuel"})
        self.assertEqual(adapter.validate(), ())

    def test_review_requires_exactly_one_final_action(self) -> None:
        snapshot = FormSnapshot(
            origin=self.ORIGIN,
            platform="Workday",
            fields=(
                FieldInspection(
                    "submit",
                    "Submit",
                    "button",
                    False,
                    semantic="final_submit",
                ),
            ),
            final_action_label="Submit",
            workflow_stage="review",
            workflow_step=5,
            workflow_step_count=5,
        )
        self.assertEqual(WorkdayAdapter(snapshot).validate(), ())

    def test_wrong_origin_and_unknown_stage_fail_closed(self) -> None:
        snapshot = FormSnapshot(
            origin="https://malicious.example",
            platform="Workday",
            fields=(),
            final_action_label="",
            workflow_stage="unknown",
            workflow_step=0,
            workflow_step_count=5,
        )
        codes = {issue.code for issue in WorkdayAdapter(snapshot).validate()}
        self.assertIn("invalid_workday_origin", codes)
        self.assertIn("unknown_workday_stage", codes)


class OptionInspectionTests(unittest.TestCase):
    def test_incomplete_combo_box_options_block_inspection(self) -> None:
        snapshot = FormSnapshot(
            origin="https://boards.greenhouse.io/example",
            platform="Greenhouse",
            fields=(
                FieldInspection(
                    field_id="school",
                    label="School",
                    input_type="combobox",
                    required=True,
                    options=("Other",),
                    options_complete=False,
                ),
            ),
            final_action_label="Submit",
        )
        adapter = GreenhouseAdapter(snapshot)
        with self.assertRaises(AdapterError):
            adapter.inspect()


if __name__ == "__main__":
    unittest.main()
