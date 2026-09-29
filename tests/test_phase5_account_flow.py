from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ats_automation.auth import (
    AccountAlreadyExistsError,
    AccountLifecycleCoordinator,
    AccountLifecycleStatus,
    SecureAuthError,
    SecureAuthService,
)
from ats_automation.database import DatabaseError, WorkflowDatabase
from ats_automation.enums import (
    AccountState,
    ApplicationState,
    ApprovalStatus,
    AuthAction,
    VerificationState,
)
from ats_automation.models import AccountMetadata, JobOffer


EMAIL = "yann.brou222@outlook.com"
ORIGIN = "https://jobs.example.com"
SECRET = "test-only-generated-secret"


class FakeProvisioner:
    def __init__(
        self,
        *,
        ready: bool = True,
        fail: bool = False,
        fail_finalize: bool = False,
        fail_discard: bool = False,
        state_observer=None,
    ) -> None:
        self.ready = ready
        self.fail = fail
        self.fail_finalize = fail_finalize
        self.fail_discard = fail_discard
        self.state_observer = state_observer
        self.observed_creation_state = None
        self.create_calls = 0
        self.finalize_calls = 0
        self.discard_calls = 0
        self.rotate_calls = 0

    def readiness(self) -> tuple[bool, str]:
        return self.ready, "ready" if self.ready else "unavailable"

    def create_and_inject(
        self,
        *,
        credential_alias: str,
        exact_origin: str,
        login_identifier: str,
        sink,
    ) -> None:
        del credential_alias, exact_origin
        self.create_calls += 1
        if self.state_observer is not None:
            self.observed_creation_state = self.state_observer()
        if self.fail:
            raise RuntimeError("simulated provider failure")
        sink.enter_generated_credentials(
            login_identifier,
            SECRET,
            identifier_required=True,
        )

    def finalize_created_credential(
        self,
        *,
        credential_alias: str,
        exact_origin: str,
    ) -> None:
        del credential_alias, exact_origin
        self.finalize_calls += 1
        if self.fail_finalize:
            raise RuntimeError("simulated credential finalization failure")

    def discard_created_credential(self, *, credential_alias: str) -> None:
        del credential_alias
        self.discard_calls += 1
        if self.fail_discard:
            raise RuntimeError("simulated credential discard failure")

    def rotate_and_inject(self, *, credential_alias: str, sink) -> None:
        del credential_alias
        self.rotate_calls += 1
        if self.fail:
            raise RuntimeError("simulated provider failure")
        sink.enter_generated_credentials(
            EMAIL,
            SECRET,
            identifier_required=False,
        )


class FakeAccountPage:
    def __init__(
        self,
        *,
        url: str = ORIGIN + "/account",
        require_username: bool = True,
        available: tuple[str, ...] = ("yannebrou",),
        challenge: str | None = None,
        evidence: str | None = "sha256:safe-account-evidence",
        existing_account: bool = False,
    ) -> None:
        self._url = url
        self.require_username = require_username
        self.available = available
        self.challenge = challenge
        self.evidence = evidence
        self.existing_account = existing_account
        self.checked: list[str] = []
        self.selected_username = ""
        self.login_identifier = ""
        self.password = ""
        self.actions: list[AuthAction] = []

    @property
    def url(self) -> str:
        return self._url

    def challenge_category(self) -> str | None:
        return self.challenge

    def username_required(self) -> bool:
        return self.require_username

    def username_available(self, candidate: str) -> bool:
        self.checked.append(candidate)
        return candidate in self.available

    def enter_account_username(self, username: str) -> None:
        self.selected_username = username

    def enter_generated_credentials(
        self,
        login_identifier: str,
        password: str,
        *,
        identifier_required: bool,
    ) -> None:
        del identifier_required
        self.login_identifier = login_identifier
        self.password = password

    def submit_account_action(self, action: AuthAction) -> str | None:
        self.actions.append(action)
        if self.existing_account:
            raise AccountAlreadyExistsError("sha256:existing-account-evidence")
        return self.evidence


class Phase5AccountLifecycleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.database = WorkflowDatabase(Path(self.directory.name) / "workflow.db")
        self.database.initialize()
        self.job_key = "linkedin:phase5-account"
        self.account_key = "greenhouse:example"
        self.database.insert_job(
            self.job_key,
            JobOffer(
                source="LinkedIn",
                source_job_id="phase5-account",
                employer="Example",
                title="Analyst",
                country="France",
                application_url=ORIGIN + "/jobs/123",
                ats_platform="Greenhouse",
            ),
            initial_state=ApplicationState.AUTH_PENDING,
        )
        self.database.upsert_account(
            self.account_key,
            AccountMetadata(
                ats_platform="Greenhouse",
                exact_origin=ORIGIN,
                employer="Example",
                account_identifier_hint=EMAIL,
                credential_alias="op://Job Applications/Example ATS",
            ),
        )
        self.auth = SecureAuthService(self.database)
        self.coordinator = AccountLifecycleCoordinator(self.database)

    def tearDown(self) -> None:
        self.directory.cleanup()

    def _approval(self, action: AuthAction) -> str:
        approval_id = self.auth.request_action(
            job_key=self.job_key,
            account_key=self.account_key,
            action=action,
        )
        self.auth.approve_action(approval_id)
        return approval_id

    def _completed_verification(self) -> str:
        request_id = "verification-phase5-reset"
        self.database.save_verification_checkpoint(
            request_id=request_id,
            job_key=self.job_key,
            account_key=self.account_key,
            exact_origin=ORIGIN,
            sender_domain="example.com",
            reference_hash="a" * 64,
            requested_after="2026-09-29T10:00:00Z",
            expires_at="2026-09-29T10:30:00Z",
            state=VerificationState.COMPLETED,
            evidence_hash="b" * 64,
        )
        return request_id

    def test_create_uses_only_approved_username_variants_and_no_secret_persistence(self) -> None:
        approval_id = self._approval(AuthAction.CREATE_ACCOUNT)
        provisioner = FakeProvisioner()
        page = FakeAccountPage(available=("yannebrou__",))

        result = self.coordinator.create_account(
            job_key=self.job_key,
            account_key=self.account_key,
            approval_id=approval_id,
            login_identifier=EMAIL,
            provisioner=provisioner,
            page=page,
        )

        self.assertEqual(result.status, AccountLifecycleStatus.VERIFICATION_REQUIRED)
        self.assertEqual(
            page.checked,
            ["yannebrou", "yannebrou_", "yannebrou__"],
        )
        self.assertEqual(page.selected_username, "yannebrou__")
        self.assertEqual(page.actions, [AuthAction.CREATE_ACCOUNT])
        self.assertEqual(provisioner.create_calls, 1)
        self.assertEqual(provisioner.finalize_calls, 1)
        self.assertEqual(provisioner.discard_calls, 0)
        self.assertEqual(
            self.database.get_account(self.account_key).state,
            AccountState.SECURE_HANDOFF,
        )
        persisted = json.dumps(self.database.events_for(self.job_key))
        self.assertNotIn(SECRET, persisted)

    def test_existing_account_archives_provisional_credential_and_requests_reset(self) -> None:
        approval_id = self._approval(AuthAction.CREATE_ACCOUNT)
        provisioner = FakeProvisioner()
        page = FakeAccountPage(require_username=False, existing_account=True)

        result = self.coordinator.create_account(
            job_key=self.job_key,
            account_key=self.account_key,
            approval_id=approval_id,
            login_identifier=EMAIL,
            provisioner=provisioner,
            page=page,
        )

        self.assertEqual(result.status, AccountLifecycleStatus.EXISTING_ACCOUNT)
        self.assertEqual(provisioner.create_calls, 1)
        self.assertEqual(provisioner.finalize_calls, 0)
        self.assertEqual(provisioner.discard_calls, 1)
        self.assertEqual(
            self.database.get_account(self.account_key).state,
            AccountState.RESET_REQUESTED,
        )
        self.assertEqual(
            self.database.get_auth_action_approval(approval_id).status,
            ApprovalStatus.CONSUMED.value,
        )
        persisted = json.dumps(self.database.events_for(self.job_key))
        self.assertNotIn(SECRET, persisted)

    def test_existing_account_cleanup_failure_locks_without_retry(self) -> None:
        approval_id = self._approval(AuthAction.CREATE_ACCOUNT)
        provisioner = FakeProvisioner(fail_discard=True)

        result = self.coordinator.create_account(
            job_key=self.job_key,
            account_key=self.account_key,
            approval_id=approval_id,
            login_identifier=EMAIL,
            provisioner=provisioner,
            page=FakeAccountPage(require_username=False, existing_account=True),
        )

        self.assertEqual(result.status, AccountLifecycleStatus.AMBIGUOUS)
        self.assertEqual(
            self.database.get_account(self.account_key).state,
            AccountState.LOCKED_OR_MFA_REQUIRED,
        )

    def test_create_marks_account_pending_before_credential_creation(self) -> None:
        approval_id = self._approval(AuthAction.CREATE_ACCOUNT)
        provisioner = FakeProvisioner(
            state_observer=lambda: self.database.get_account(self.account_key).state
        )

        result = self.coordinator.create_account(
            job_key=self.job_key,
            account_key=self.account_key,
            approval_id=approval_id,
            login_identifier=EMAIL,
            provisioner=provisioner,
            page=FakeAccountPage(),
        )

        self.assertEqual(
            provisioner.observed_creation_state,
            AccountState.ACCOUNT_CREATION_PENDING,
        )
        self.assertEqual(result.status, AccountLifecycleStatus.VERIFICATION_REQUIRED)
        self.assertEqual(
            self.database.get_account(self.account_key).state,
            AccountState.SECURE_HANDOFF,
        )

    def test_create_rejects_any_unapproved_email_before_consuming_approval(self) -> None:
        approval_id = self._approval(AuthAction.CREATE_ACCOUNT)
        provisioner = FakeProvisioner()
        with self.assertRaisesRegex(SecureAuthError, "approved Outlook address"):
            self.coordinator.create_account(
                job_key=self.job_key,
                account_key=self.account_key,
                approval_id=approval_id,
                login_identifier="different@example.com",
                provisioner=provisioner,
                page=FakeAccountPage(),
            )
        self.assertEqual(provisioner.create_calls, 0)
        self.assertEqual(
            self.database.get_auth_action_approval(approval_id).status,
            ApprovalStatus.APPROVED.value,
        )

    def test_create_stops_after_three_underscores_without_consuming_approval(self) -> None:
        approval_id = self._approval(AuthAction.CREATE_ACCOUNT)
        provisioner = FakeProvisioner()
        page = FakeAccountPage(available=())

        result = self.coordinator.create_account(
            job_key=self.job_key,
            account_key=self.account_key,
            approval_id=approval_id,
            login_identifier=EMAIL,
            provisioner=provisioner,
            page=page,
        )

        self.assertEqual(result.status, AccountLifecycleStatus.USER_ACTION_REQUIRED)
        self.assertEqual(
            page.checked,
            ["yannebrou", "yannebrou_", "yannebrou__", "yannebrou___"],
        )
        self.assertEqual(provisioner.create_calls, 0)
        self.assertEqual(
            self.database.get_auth_action_approval(approval_id).status,
            ApprovalStatus.APPROVED.value,
        )

    def test_unavailable_provider_fails_closed_before_approval_consumption(self) -> None:
        approval_id = self._approval(AuthAction.CREATE_ACCOUNT)
        result = self.coordinator.create_account(
            job_key=self.job_key,
            account_key=self.account_key,
            approval_id=approval_id,
            login_identifier=EMAIL,
            provisioner=FakeProvisioner(ready=False),
            page=FakeAccountPage(),
        )

        self.assertEqual(result.status, AccountLifecycleStatus.PROVIDER_UNAVAILABLE)
        self.assertEqual(
            self.database.get_auth_action_approval(approval_id).status,
            ApprovalStatus.APPROVED.value,
        )

    def test_captcha_pauses_before_credential_creation(self) -> None:
        approval_id = self._approval(AuthAction.CREATE_ACCOUNT)
        provisioner = FakeProvisioner()
        result = self.coordinator.create_account(
            job_key=self.job_key,
            account_key=self.account_key,
            approval_id=approval_id,
            login_identifier=EMAIL,
            provisioner=provisioner,
            page=FakeAccountPage(challenge="captcha"),
        )

        self.assertEqual(result.status, AccountLifecycleStatus.USER_ACTION_REQUIRED)
        self.assertEqual(provisioner.create_calls, 0)

    def test_reset_requires_completed_matching_outlook_verification(self) -> None:
        approval_id = self._approval(AuthAction.RESET_PASSWORD)
        provisioner = FakeProvisioner()
        with self.assertRaisesRegex(SecureAuthError, "completed matching Outlook"):
            self.coordinator.reset_password(
                job_key=self.job_key,
                account_key=self.account_key,
                approval_id=approval_id,
                verification_request_id="missing",
                provisioner=provisioner,
                page=FakeAccountPage(require_username=False),
            )
        self.assertEqual(provisioner.rotate_calls, 0)

    def test_reset_rotates_after_verification_and_consumes_approval_once(self) -> None:
        approval_id = self._approval(AuthAction.RESET_PASSWORD)
        request_id = self._completed_verification()
        provisioner = FakeProvisioner()
        page = FakeAccountPage(require_username=False)

        result = self.coordinator.reset_password(
            job_key=self.job_key,
            account_key=self.account_key,
            approval_id=approval_id,
            verification_request_id=request_id,
            provisioner=provisioner,
            page=page,
        )

        self.assertEqual(result.status, AccountLifecycleStatus.COMPLETED)
        self.assertEqual(provisioner.rotate_calls, 1)
        self.assertEqual(page.actions, [AuthAction.RESET_PASSWORD])
        with self.assertRaises(DatabaseError):
            self.coordinator.reset_password(
                job_key=self.job_key,
                account_key=self.account_key,
                approval_id=approval_id,
                verification_request_id=request_id,
                provisioner=provisioner,
                page=FakeAccountPage(require_username=False),
            )

    def test_ambiguous_account_action_is_not_retried_automatically(self) -> None:
        approval_id = self._approval(AuthAction.CREATE_ACCOUNT)
        provisioner = FakeProvisioner(
            fail=True,
            state_observer=lambda: self.database.get_account(self.account_key).state,
        )
        result = self.coordinator.create_account(
            job_key=self.job_key,
            account_key=self.account_key,
            approval_id=approval_id,
            login_identifier=EMAIL,
            provisioner=provisioner,
            page=FakeAccountPage(),
        )
        self.assertEqual(result.status, AccountLifecycleStatus.AMBIGUOUS)
        self.assertEqual(
            provisioner.observed_creation_state,
            AccountState.ACCOUNT_CREATION_PENDING,
        )
        self.assertEqual(
            self.database.get_account(self.account_key).state,
            AccountState.LOCKED_OR_MFA_REQUIRED,
        )
        with self.assertRaises(DatabaseError):
            self.coordinator.create_account(
                job_key=self.job_key,
                account_key=self.account_key,
                approval_id=approval_id,
                login_identifier=EMAIL,
                provisioner=provisioner,
                page=FakeAccountPage(),
            )

    def test_cross_origin_rejected_before_provider_or_browser_mutation(self) -> None:
        approval_id = self._approval(AuthAction.CREATE_ACCOUNT)
        provisioner = FakeProvisioner()
        page = FakeAccountPage(url="https://evil.example/account")
        with self.assertRaises(SecureAuthError):
            self.coordinator.create_account(
                job_key=self.job_key,
                account_key=self.account_key,
                approval_id=approval_id,
                login_identifier=EMAIL,
                provisioner=provisioner,
                page=page,
            )
        self.assertEqual(provisioner.create_calls, 0)


if __name__ == "__main__":
    unittest.main()
