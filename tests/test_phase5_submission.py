from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ats_automation.browser.preparation import OriginPolicy
from ats_automation.browser.playwright_runtime import PlaywrightPagePort, _FieldReference
from ats_automation.database import WorkflowDatabase
from ats_automation.enums import ApplicationState, EventType
from ats_automation.models import JobOffer
from ats_automation.service import WorkflowService
from ats_automation.submission import (
    Phase5SubmissionCoordinator,
    Phase5SubmissionError,
    SubmissionStatus,
)


class FakeSubmissionPage:
    def __init__(
        self,
        *,
        url: str = "https://boards.greenhouse.io/example/jobs/123",
        challenge: str | None = None,
        evidence: str | None = "confirmation-page:fixture-001",
        post_submit_url: str = "",
        fail_submit: bool = False,
    ) -> None:
        self._url = url
        self.challenge = challenge
        self.evidence = evidence
        self.post_submit_url = post_submit_url
        self.fail_submit = fail_submit
        self.submit_calls = 0

    @property
    def url(self) -> str:
        return self._url

    def challenge_category(self) -> str | None:
        return self.challenge

    def submit_final_action(self) -> None:
        self.submit_calls += 1
        if self.fail_submit:
            raise RuntimeError("simulated browser failure")
        if self.post_submit_url:
            self._url = self.post_submit_url

    def submission_evidence(self) -> str | None:
        return self.evidence


class FakeLocator:
    def __init__(self, *, text: str = "", count: int = 0) -> None:
        self.text = text
        self._count = count
        self.clicks = 0

    def count(self) -> int:
        return self._count

    def inner_text(self, timeout: int = 0) -> str:
        return self.text

    def click(self) -> None:
        self.clicks += 1


class FakeNativePage:
    def __init__(self, text: str = "Thank you for applying") -> None:
        self.url = "https://boards.greenhouse.io/example/confirmation"
        self.body = FakeLocator(text=text)
        self.empty = FakeLocator(count=0)

    def locator(self, selector: str) -> FakeLocator:
        return self.body if selector == "body" else self.empty


class PlaywrightSubmissionBridgeTests(unittest.TestCase):
    def test_bridge_clicks_only_one_inspected_final_action(self) -> None:
        port = PlaywrightPagePort(FakeNativePage())
        button = FakeLocator()
        port._field_refs["submit"] = _FieldReference(kind="button", locator=button)
        port._final_submit_field_ids.append("submit")

        port.submit_final_action()

        self.assertEqual(button.clicks, 1)
        evidence = port.submission_evidence()
        self.assertTrue(evidence.startswith("confirmation-page:sha256:"))
        self.assertNotIn("Thank you", evidence)

    def test_bridge_rejects_ambiguous_final_actions(self) -> None:
        port = PlaywrightPagePort(FakeNativePage())
        first = FakeLocator()
        second = FakeLocator()
        port._field_refs.update(
            {
                "submit-1": _FieldReference(kind="button", locator=first),
                "submit-2": _FieldReference(kind="button", locator=second),
            }
        )
        port._final_submit_field_ids.extend(("submit-1", "submit-2"))

        with self.assertRaises(Exception):
            port.submit_final_action()
        self.assertEqual(first.clicks + second.clicks, 0)

    def test_bridge_distinguishes_workday_continue_from_final_submit(self) -> None:
        self.assertEqual(
            PlaywrightPagePort._semantic("Save and Continue", "", "", "button"),
            "stage_continue",
        )
        self.assertEqual(
            PlaywrightPagePort._semantic("Submit", "", "", "button"),
            "final_submit",
        )
        port = PlaywrightPagePort(FakeNativePage())
        button = FakeLocator()
        port._field_refs["next"] = _FieldReference(kind="button", locator=button)
        port._continue_field_ids.append("next")

        port.advance_workflow_stage()

        self.assertEqual(button.clicks, 1)


class Phase5SubmissionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = WorkflowDatabase(Path(self.temporary_directory.name) / "workflow.db")
        self.database.initialize()
        self.job_key = "linkedin:phase5-001"
        self._insert_prepared_job()
        self.coordinator = Phase5SubmissionCoordinator(
            self.database,
            OriginPolicy(
                allowed_origins=("https://boards.greenhouse.io",),
                allowed_host_suffixes=("greenhouse.io", "successfactors.eu"),
            ),
        )

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def _insert_prepared_job(
        self,
        *,
        platform: str = "Greenhouse",
        application_url: str = "https://boards.greenhouse.io/example/jobs/123",
        origin: str = "https://boards.greenhouse.io",
    ) -> None:
        self.database.insert_job(
            self.job_key,
            JobOffer(
                source="LinkedIn",
                source_job_id="phase5-001",
                employer="Example Bank",
                title="Analyst",
                country="France",
                application_url=application_url,
                ats_platform=platform,
                language="en",
            ),
            initial_state=ApplicationState.PREPARED,
        )
        self.database.save_browser_checkpoint(
            job_key=self.job_key,
            adapter=platform,
            origin=origin,
            page_url=application_url,
            phase="prepared",
            form_fingerprint="fixture-form",
            completed_fields=("email", "resume"),
            answer_fingerprints={"email": "hash-1", "resume": "hash-2"},
            state="prepared",
        )

    def _approve(self) -> str:
        workflow = WorkflowService(self.database)
        approval_id = workflow.request_submission_approval(self.job_key)
        workflow.approve_submission(approval_id)
        return approval_id

    def test_confirmed_submission_clicks_once_and_records_evidence(self) -> None:
        approval_id = self._approve()
        page = FakeSubmissionPage()

        result = self.coordinator.submit(
            job_key=self.job_key,
            approval_id=approval_id,
            page=page,
        )

        self.assertEqual(result.status, SubmissionStatus.CONFIRMED)
        self.assertEqual(page.submit_calls, 1)
        self.assertEqual(
            self.database.get_job(self.job_key).state,
            ApplicationState.SUBMITTED,
        )
        attempts = [
            event
            for event in self.database.events_for(self.job_key)
            if event["event_type"] == EventType.SUBMISSION_ATTEMPTED.value
        ]
        self.assertEqual(len(attempts), 1)

    def test_submission_without_approval_is_rejected_before_click(self) -> None:
        page = FakeSubmissionPage()
        with self.assertRaises(Phase5SubmissionError):
            self.coordinator.submit(
                job_key=self.job_key,
                approval_id="not-approved",
                page=page,
            )
        self.assertEqual(page.submit_calls, 0)

    def test_wrong_origin_is_rejected_before_approval_consumption(self) -> None:
        approval_id = self._approve()
        page = FakeSubmissionPage(url="https://malicious.example/apply")
        with self.assertRaises(Phase5SubmissionError):
            self.coordinator.submit(
                job_key=self.job_key,
                approval_id=approval_id,
                page=page,
            )
        self.assertEqual(page.submit_calls, 0)
        self.assertEqual(
            self.database.get_job(self.job_key).state,
            ApplicationState.APPROVAL_PENDING,
        )

    def test_challenge_preserves_approval_and_allows_user_resumption(self) -> None:
        approval_id = self._approve()
        page = FakeSubmissionPage(challenge="captcha")

        paused = self.coordinator.submit(
            job_key=self.job_key,
            approval_id=approval_id,
            page=page,
        )
        self.assertEqual(paused.status, SubmissionStatus.CHALLENGE_REQUIRED)
        self.assertEqual(page.submit_calls, 0)
        self.assertEqual(
            self.database.get_job(self.job_key).state,
            ApplicationState.APPROVAL_PENDING,
        )

        page.challenge = None
        resumed = self.coordinator.submit(
            job_key=self.job_key,
            approval_id=approval_id,
            page=page,
        )
        self.assertEqual(resumed.status, SubmissionStatus.CONFIRMED)
        self.assertEqual(page.submit_calls, 1)

    def test_missing_confirmation_enters_terminal_manual_review_without_retry(self) -> None:
        approval_id = self._approve()
        page = FakeSubmissionPage(evidence=None)

        result = self.coordinator.submit(
            job_key=self.job_key,
            approval_id=approval_id,
            page=page,
        )
        self.assertEqual(result.status, SubmissionStatus.MANUAL_REVIEW_REQUIRED)
        self.assertEqual(
            self.database.get_job(self.job_key).state,
            ApplicationState.SUBMISSION_UNKNOWN,
        )

        with self.assertRaises(Phase5SubmissionError):
            self.coordinator.submit(
                job_key=self.job_key,
                approval_id=approval_id,
                page=page,
            )
        self.assertEqual(page.submit_calls, 1)

    def test_manual_reconciliation_can_confirm_an_unknown_submission(self) -> None:
        approval_id = self._approve()
        page = FakeSubmissionPage(evidence=None)
        self.coordinator.submit(
            job_key=self.job_key,
            approval_id=approval_id,
            page=page,
        )

        WorkflowService(self.database).confirm_submission(
            self.job_key, "confirmation-page:manual-review-001"
        )
        self.assertEqual(
            self.database.get_job(self.job_key).state,
            ApplicationState.SUBMITTED,
        )
        self.assertEqual(page.submit_calls, 1)

    def test_browser_failure_enters_manual_review_without_error_details(self) -> None:
        approval_id = self._approve()
        page = FakeSubmissionPage(fail_submit=True)
        result = self.coordinator.submit(
            job_key=self.job_key,
            approval_id=approval_id,
            page=page,
        )
        self.assertEqual(result.status, SubmissionStatus.MANUAL_REVIEW_REQUIRED)
        self.assertEqual(result.issue, "submission_outcome_ambiguous")
        self.assertNotIn("simulated", str(self.database.events_for(self.job_key)))

    def test_secret_like_confirmation_is_not_persisted(self) -> None:
        approval_id = self._approve()
        page = FakeSubmissionPage(evidence="password=must-not-be-persisted")
        result = self.coordinator.submit(
            job_key=self.job_key,
            approval_id=approval_id,
            page=page,
        )
        self.assertEqual(result.status, SubmissionStatus.MANUAL_REVIEW_REQUIRED)
        self.assertNotIn("must-not-be-persisted", str(self.database.events_for(self.job_key)))
        self.assertEqual(self.database.integrity_check(), "ok")

    def test_post_submit_cross_origin_redirect_is_ambiguous(self) -> None:
        approval_id = self._approve()
        page = FakeSubmissionPage(
            post_submit_url="https://malicious.example/confirmation"
        )
        result = self.coordinator.submit(
            job_key=self.job_key,
            approval_id=approval_id,
            page=page,
        )
        self.assertEqual(result.status, SubmissionStatus.MANUAL_REVIEW_REQUIRED)
        self.assertEqual(result.issue, "unexpected_post_submit_origin")

    def test_workday_review_can_submit_once_for_the_exact_cdpq_origin(self) -> None:
        self.database = WorkflowDatabase(Path(self.temporary_directory.name) / "workday.db")
        self.database.initialize()
        self.job_key = "linkedin:phase5-workday"
        self._insert_prepared_job(
            platform="Workday",
            application_url=(
                "https://cdpq.wd10.myworkdayjobs.com/en-US/CDPQ/job/Paris/"
                "Analyste--Infrastructures---Private-Equity_R04871"
            ),
            origin="https://cdpq.wd10.myworkdayjobs.com",
        )
        coordinator = Phase5SubmissionCoordinator(
            self.database,
            OriginPolicy(
                allowed_origins=("https://cdpq.wd10.myworkdayjobs.com",),
            ),
        )
        approval_id = self._approve()
        page = FakeSubmissionPage(
            url=(
                "https://cdpq.wd10.myworkdayjobs.com/en-US/CDPQ/job/Paris/"
                "Analyste--Infrastructures---Private-Equity_R04871/apply/applyManually"
            )
        )

        result = coordinator.submit(
            job_key=self.job_key,
            approval_id=approval_id,
            page=page,
        )

        self.assertEqual(result.status, SubmissionStatus.CONFIRMED)
        self.assertEqual(page.submit_calls, 1)

    def test_workday_rejects_another_tenant_before_consuming_approval(self) -> None:
        self.database = WorkflowDatabase(Path(self.temporary_directory.name) / "workday-origin.db")
        self.database.initialize()
        self.job_key = "linkedin:phase5-workday-origin"
        self._insert_prepared_job(
            platform="Workday",
            application_url="https://cdpq.wd10.myworkdayjobs.com/en-US/CDPQ/job/R04871",
            origin="https://cdpq.wd10.myworkdayjobs.com",
        )
        coordinator = Phase5SubmissionCoordinator(
            self.database,
            OriginPolicy(allowed_origins=("https://cdpq.wd10.myworkdayjobs.com",)),
        )
        approval_id = self._approve()
        page = FakeSubmissionPage(
            url="https://another.wd10.myworkdayjobs.com/en-US/OTHER/job/R04871"
        )

        with self.assertRaises(Phase5SubmissionError):
            coordinator.submit(job_key=self.job_key, approval_id=approval_id, page=page)
        self.assertEqual(page.submit_calls, 0)
        self.assertEqual(
            self.database.get_job(self.job_key).state,
            ApplicationState.APPROVAL_PENDING,
        )


if __name__ == "__main__":
    unittest.main()
