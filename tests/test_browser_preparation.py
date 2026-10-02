from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

from ats_automation.adapters.base import FieldInspection, FormSnapshot
from ats_automation.browser import (
    BrowserPageState,
    BrowserPreparationError,
    BrowserPreparationService,
    BrowserPreparationStatus,
    OriginPolicy,
    close_completed_tabs,
    reconcile_page,
)
from ats_automation.database import SCHEMA_VERSION, WorkflowDatabase
from ats_automation.enums import ApplicationState
from ats_automation.models import JobOffer
from ats_automation.security import SecretDetectedError


EMAIL = "yann.brou222@outlook.com"
CV = "recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf"


class FakePage:
    def __init__(
        self,
        *,
        url: str = "https://boards.greenhouse.io/example/jobs/123",
        challenge: str | None = None,
        page_text: str = "Submit Application",
        mismatch_field: str = "",
    ) -> None:
        self._url = url
        self.challenge = challenge
        self.text = page_text
        self.values: dict[str, object] = {}
        self.fill_calls: list[str] = []
        self.mismatch_field = mismatch_field
        self.is_closed = False

    @property
    def url(self) -> str:
        return self._url

    @property
    def closed(self) -> bool:
        return self.is_closed

    def navigate(self, url: str) -> None:
        self._url = url

    def inventory(
        self,
        *,
        platform: str,
        application_language: str,
        cv_path: str,
        candidate_email: str,
    ) -> FormSnapshot:
        return FormSnapshot(
            origin="https://boards.greenhouse.io",
            platform=platform,
            fields=(
                FieldInspection("email", "Email", "email", True, semantic="email"),
                FieldInspection(
                    "country",
                    "Country",
                    "select",
                    True,
                    options=("France", "Luxembourg"),
                    options_complete=True,
                    semantic="country",
                ),
                FieldInspection("resume", "Resume", "file", True, semantic="resume"),
                FieldInspection(
                    "alerts",
                    "Job alerts",
                    "checkbox",
                    False,
                    semantic="marketing_opt_in",
                ),
                FieldInspection(
                    "submit",
                    "Submit Application",
                    "button",
                    False,
                    semantic="final_submit",
                ),
            ),
            final_action_label="Submit Application",
            application_language=application_language,
            cv_path=cv_path,
            candidate_email=candidate_email,
        )

    def challenge_category(self) -> str | None:
        return self.challenge

    def fill_field(self, field_id: str, value: object) -> None:
        if field_id == "submit":
            raise AssertionError("submit must never be called")
        self.values[field_id] = value
        self.fill_calls.append(field_id)

    def read_field(self, field_id: str) -> object:
        if field_id == self.mismatch_field:
            return "unexpected"
        return self.values[field_id]

    def page_text(self) -> str:
        return self.text

    def close(self) -> None:
        self.is_closed = True


class FakeWorkdayPage(FakePage):
    ORIGIN = "https://cdpq.wd10.myworkdayjobs.com"

    def __init__(self, stage: str = "my_information") -> None:
        super().__init__(url=self.ORIGIN + "/en-US/CDPQ/job/R04871/apply/applyManually")
        self.stage = stage

    def inventory(
        self,
        *,
        platform: str,
        application_language: str,
        cv_path: str,
        candidate_email: str,
    ) -> FormSnapshot:
        if self.stage == "review":
            fields = (
                FieldInspection(
                    "submit",
                    "Submit",
                    "button",
                    False,
                    semantic="final_submit",
                ),
            )
            return FormSnapshot(
                origin=self.ORIGIN,
                platform=platform,
                fields=fields,
                final_action_label="Submit",
                application_language=application_language,
                cv_path=cv_path,
                candidate_email=candidate_email,
                workflow_stage="review",
                workflow_step=5,
                workflow_step_count=5,
            )
        fields = (
            FieldInspection("first_name", "First Name", "text", True),
            FieldInspection(
                "next",
                "Save and Continue",
                "button",
                False,
                semantic="stage_continue",
            ),
        )
        return FormSnapshot(
            origin=self.ORIGIN,
            platform=platform,
            fields=fields,
            final_action_label="",
            application_language=application_language,
            cv_path=cv_path,
            candidate_email=candidate_email,
            workflow_stage="my_information",
            workflow_step=2,
            workflow_step_count=5,
            continue_action_label="Save and Continue",
        )


class BrowserPreparationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = WorkflowDatabase(Path(self.temporary_directory.name) / "workflow.db")
        self.database.initialize()
        self.database.insert_job(
            "linkedin:browser-001",
            JobOffer(
                source="LinkedIn",
                source_job_id="browser-001",
                employer="Example",
                title="Analyst",
                country="France",
            ),
            initial_state=ApplicationState.ELIGIBLE,
        )
        self.service = BrowserPreparationService(
            self.database,
            OriginPolicy(
                allowed_origins=("https://boards.greenhouse.io",),
                allowed_host_suffixes=("greenhouse.io", "successfactors.eu"),
            ),
        )
        self.answers = {
            "email": EMAIL,
            "country": "France",
            "resume": CV,
            "alerts": False,
        }

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def prepare(self, page: FakePage):
        return self.service.prepare(
            job_key="linkedin:browser-001",
            page=page,
            platform="Greenhouse",
            answers=self.answers,
            application_language="en",
            cv_path=CV,
            candidate_email=EMAIL,
        )

    def test_prepares_without_clicking_submit_and_saves_safe_checkpoint(self) -> None:
        page = FakePage()
        result = self.prepare(page)
        self.assertEqual(result.status, BrowserPreparationStatus.PREPARED)
        self.assertNotIn("submit", page.values)
        self.assertEqual(
            self.database.get_job("linkedin:browser-001").state,
            ApplicationState.PREPARED,
        )
        checkpoint = self.database.get_browser_checkpoint("linkedin:browser-001")
        self.assertEqual(checkpoint.state, "prepared")
        self.assertEqual(set(checkpoint.completed_fields), set(self.answers))
        self.assertNotIn(EMAIL, str(checkpoint.answer_fingerprints))

    def test_authentication_pauses_before_inventory(self) -> None:
        result = self.prepare(FakePage(challenge="authentication_required"))
        self.assertEqual(result.status, BrowserPreparationStatus.AUTHENTICATION_REQUIRED)
        self.assertEqual(
            self.database.get_job("linkedin:browser-001").state,
            ApplicationState.AUTH_PENDING,
        )
        checkpoint = self.database.get_browser_checkpoint("linkedin:browser-001")
        self.assertEqual(checkpoint.last_error_category, "authentication_required")

    def test_captcha_pauses_without_filling(self) -> None:
        page = FakePage(challenge="captcha")
        result = self.prepare(page)
        self.assertEqual(result.status, BrowserPreparationStatus.CHALLENGE_REQUIRED)
        self.assertEqual(page.values, {})

    def test_unapproved_origin_is_blocked_before_state_change(self) -> None:
        page = FakePage(url="https://malicious.example/apply")
        with self.assertRaises(BrowserPreparationError):
            self.prepare(page)
        self.assertEqual(
            self.database.get_job("linkedin:browser-001").state,
            ApplicationState.ELIGIBLE,
        )

    def test_secret_bearing_answer_is_rejected(self) -> None:
        self.answers["password"] = "must-not-enter-model-state"
        with self.assertRaises(SecretDetectedError):
            self.prepare(FakePage())

    def test_readback_mismatch_blocks_and_checkpoints(self) -> None:
        result = self.prepare(FakePage(mismatch_field="country"))
        self.assertEqual(result.status, BrowserPreparationStatus.BLOCKED)
        self.assertEqual(result.issues[0].code, "readback_mismatch")
        checkpoint = self.database.get_browser_checkpoint("linkedin:browser-001")
        self.assertEqual(checkpoint.last_error_category, "readback_mismatch")

    def test_restart_reuses_only_matching_readback_fields(self) -> None:
        self.database.transition_job(
            "linkedin:browser-001",
            ApplicationState.ELIGIBLE,
            ApplicationState.PREPARING,
        )
        self.database.save_browser_checkpoint(
            job_key="linkedin:browser-001",
            adapter="Greenhouse",
            origin="https://boards.greenhouse.io",
            page_url="https://boards.greenhouse.io/example/jobs/123",
            phase="fill",
            form_fingerprint="safe-form-hash",
            completed_fields=("email",),
            answer_fingerprints={
                "email": self.service._answer_fingerprint(EMAIL),
            },
            state="in_progress",
        )
        page = FakePage()
        page.values["email"] = EMAIL

        result = self.prepare(page)

        self.assertEqual(result.status, BrowserPreparationStatus.PREPARED)
        self.assertNotIn("email", page.fill_calls)
        self.assertEqual(
            page.fill_calls,
            ["country", "resume", "alerts"],
        )

    def test_restart_refills_checkpointed_field_when_readback_is_missing(self) -> None:
        self.database.transition_job(
            "linkedin:browser-001",
            ApplicationState.ELIGIBLE,
            ApplicationState.PREPARING,
        )
        self.database.save_browser_checkpoint(
            job_key="linkedin:browser-001",
            adapter="Greenhouse",
            origin="https://boards.greenhouse.io",
            page_url="https://boards.greenhouse.io/example/jobs/123",
            phase="fill",
            form_fingerprint="safe-form-hash",
            completed_fields=("email",),
            answer_fingerprints={
                "email": self.service._answer_fingerprint(EMAIL),
            },
            state="in_progress",
        )
        page = FakePage()

        result = self.prepare(page)

        self.assertEqual(result.status, BrowserPreparationStatus.PREPARED)
        self.assertEqual(page.fill_calls[0], "email")


class WorkdayBrowserPreparationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = WorkflowDatabase(Path(self.temporary_directory.name) / "workday.db")
        self.database.initialize()
        self.job_key = "linkedin:cdpq-r04871"
        self.database.insert_job(
            self.job_key,
            JobOffer(
                source="LinkedIn",
                source_job_id="R04871",
                employer="La Caisse",
                title="Analyst, Private Equity Infrastructure",
                country="France",
                application_url=(
                    "https://cdpq.wd10.myworkdayjobs.com/en-US/CDPQ/job/Paris/"
                    "Analyste--Infrastructures---Private-Equity_R04871"
                ),
                ats_platform="Workday",
                language="en",
            ),
            initial_state=ApplicationState.ELIGIBLE,
        )
        self.service = BrowserPreparationService(
            self.database,
            OriginPolicy(allowed_origins=(FakeWorkdayPage.ORIGIN,)),
        )

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_intermediate_workday_stage_cannot_mark_application_prepared(self) -> None:
        page = FakeWorkdayPage()
        result = self.service.prepare(
            job_key=self.job_key,
            page=page,
            platform="Workday",
            answers={"first_name": "Yann-Emmanuel"},
            application_language="en",
            cv_path=CV,
            candidate_email=EMAIL,
        )

        self.assertEqual(result.status, BrowserPreparationStatus.STAGE_READY)
        self.assertEqual(result.workflow_stage, "my_information")
        self.assertEqual(result.continue_action_label, "Save and Continue")
        self.assertEqual(
            self.database.get_job(self.job_key).state,
            ApplicationState.PREPARING,
        )
        checkpoint = self.database.get_browser_checkpoint(self.job_key)
        self.assertEqual(checkpoint.phase, "workday:my_information:ready")

    def test_only_workday_review_can_create_final_prepared_checkpoint(self) -> None:
        page = FakeWorkdayPage()
        first = self.service.prepare(
            job_key=self.job_key,
            page=page,
            platform="Workday",
            answers={"first_name": "Yann-Emmanuel"},
            application_language="en",
            cv_path=CV,
            candidate_email=EMAIL,
        )
        self.assertEqual(first.status, BrowserPreparationStatus.STAGE_READY)

        page.stage = "review"
        reviewed = self.service.prepare(
            job_key=self.job_key,
            page=page,
            platform="Workday",
            answers={},
            application_language="en",
            cv_path=CV,
            candidate_email=EMAIL,
        )

        self.assertEqual(reviewed.status, BrowserPreparationStatus.PREPARED)
        self.assertEqual(
            self.database.get_job(self.job_key).state,
            ApplicationState.PREPARED,
        )
        checkpoint = self.database.get_browser_checkpoint(self.job_key)
        self.assertEqual(checkpoint.phase, "prepared")
        self.assertEqual(checkpoint.adapter, "Workday")


class ReconciliationAndTabTests(unittest.TestCase):
    def test_confirmation_is_classified_without_mutating_state(self) -> None:
        page = FakePage(page_text="Thank you for applying. Application received.")
        result = reconcile_page(page)
        self.assertEqual(result.state, BrowserPageState.CONFIRMATION)

    def test_completed_tabs_close_but_active_search_stays_open(self) -> None:
        completed = FakePage(url="https://boards.greenhouse.io/example/jobs/123")
        search = FakePage(url="https://www.linkedin.com/jobs/search/?keywords=analyst")
        closed = close_completed_tabs(
            (completed, search),
            completed_url_prefixes=("https://boards.greenhouse.io/example/jobs/123",),
            keep_urls=(search.url,),
        )
        self.assertEqual(closed, (completed.url,))
        self.assertTrue(completed.closed)
        self.assertFalse(search.closed)


class DatabaseMigrationTests(unittest.TestCase):
    def test_schema_one_database_migrates_to_schema_two(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.db"
            connection = sqlite3.connect(path)
            connection.execute(
                "CREATE TABLE schema_metadata(schema_version INTEGER, applied_at TEXT)"
            )
            connection.execute(
                "INSERT INTO schema_metadata(schema_version, applied_at) VALUES (1, 'earlier')"
            )
            connection.commit()
            connection.close()
            database = WorkflowDatabase(path)
            database.initialize()
            with database.connection() as migrated:
                version = migrated.execute(
                    "SELECT MAX(schema_version) FROM schema_metadata"
                ).fetchone()[0]
                table = migrated.execute(
                    "SELECT name FROM sqlite_master WHERE name = 'browser_checkpoints'"
                ).fetchone()
            self.assertEqual(version, SCHEMA_VERSION)
            self.assertIsNotNone(table)


if __name__ == "__main__":
    unittest.main()
