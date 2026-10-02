from __future__ import annotations

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from ats_automation.auth import (
    AccountExistenceStatus,
    AuthOperationResult,
    AuthOperationStatus,
    CredentialLookupStatus,
    GraphOutlookVerificationResolver,
    GraphOutlookPasswordRecoveryProbe,
    OnePasswordCliInjector,
    OnePasswordError,
    MsalKeyringTokenProvider,
    OutlookGraphError,
    PasswordRecoveryProbeRequest,
    SecureAuthError,
    SecureAuthService,
)
from ats_automation.auth.contracts import VerificationRequest
from ats_automation.database import SCHEMA_VERSION, DatabaseError, WorkflowDatabase
from ats_automation.enums import AccountState, ApplicationState, AuthAction
from ats_automation.models import AccountMetadata, JobOffer
from ats_automation.mcp_facade import SafeMcpFacade


EMAIL = "yann.brou222@outlook.com"
ORIGIN = "https://jobs.example.com"


class FakeSink:
    def __init__(self, url: str = ORIGIN + "/login") -> None:
        self._url = url
        self.username = ""
        self.password = ""
        self.code = ""
        self.link = ""

    @property
    def url(self) -> str:
        return self._url

    def enter_credentials(self, username: str, password: str) -> None:
        self.username = username
        self.password = password

    def enter_generated_credentials(
        self,
        login_identifier: str,
        password: str,
        *,
        identifier_required: bool,
    ) -> None:
        del identifier_required
        self.username = login_identifier
        self.password = password

    def enter_verification_code(self, code: str) -> None:
        self.code = code

    def navigate_verification_link(self, url: str) -> None:
        self.link = url


class FakeInjector:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def inject(self, credential_alias: str, sink: FakeSink) -> None:
        self.calls.append(credential_alias)
        sink.enter_credentials(EMAIL, "test-only-password")


class FakeVerificationResolver:
    def resolve(self, request: VerificationRequest, sink: FakeSink) -> AuthOperationResult:
        sink.enter_verification_code("123456")
        return AuthOperationResult(
            AuthOperationStatus.VERIFICATION_MATERIAL_ENTERED,
            False,
            "one matching verification code was entered locally",
            "a" * 24,
        )


class FakeTokenProvider:
    def acquire_token(self) -> str:
        return "test-access-token"


class FakeHttpResponse:
    def __init__(self, payload: dict[str, object]) -> None:
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        return None

    def read(self) -> bytes:
        return json.dumps(self.payload).encode()


class OnePasswordTests(unittest.TestCase):
    def test_injects_two_fields_without_returning_credentials(self) -> None:
        def runner(command, **kwargs):
            del kwargs
            value = EMAIL if command[-1].endswith("/username") else "test-only-password"
            return type("Result", (), {"returncode": 0, "stdout": value})()

        injector = OnePasswordCliInjector(runner=runner)
        sink = FakeSink()
        with patch("shutil.which", return_value="/usr/bin/op"), patch.dict(
            os.environ, {"OP_SERVICE_ACCOUNT_TOKEN": "test-only-token"}
        ):
            self.assertIsNone(injector.inject("op://Job Applications/Example ATS", sink))
        self.assertEqual(sink.username, EMAIL)
        self.assertEqual(sink.password, "test-only-password")

    def test_rejects_alias_outside_dedicated_vault(self) -> None:
        injector = OnePasswordCliInjector()
        with self.assertRaises(OnePasswordError):
            injector.inject("op://Personal/Example", FakeSink())

    def test_creates_strong_generated_credential_without_password_argument(self) -> None:
        commands: list[list[str]] = []

        def runner(command, **kwargs):
            del kwargs
            commands.append(command)
            stdout = ""
            if command[:2] == ["op", "read"]:
                stdout = EMAIL if command[-1].endswith("/username") else "test-only-password"
            return type("Result", (), {"returncode": 0, "stdout": stdout})()

        injector = OnePasswordCliInjector(runner=runner)
        sink = FakeSink()
        with patch("shutil.which", return_value="/usr/bin/op"), patch.dict(
            os.environ, {"OP_SERVICE_ACCOUNT_TOKEN": "test-only-token"}
        ):
            injector.create_and_inject(
                credential_alias="op://Job Applications/Example ATS",
                exact_origin=ORIGIN,
                login_identifier=EMAIL,
                sink=sink,
            )

        create = commands[0]
        self.assertEqual(create[:3], ["op", "item", "create"])
        self.assertIn("--generate-password=letters,digits,symbols,32", create)
        self.assertFalse(any(part.startswith("--url=") for part in create))
        self.assertNotIn("test-only-password", str(create))
        self.assertEqual(sink.password, "test-only-password")

    def test_finalizes_confirmed_credential_with_exact_origin(self) -> None:
        commands: list[list[str]] = []

        def runner(command, **kwargs):
            del kwargs
            commands.append(command)
            return type("Result", (), {"returncode": 0, "stdout": ""})()

        injector = OnePasswordCliInjector(runner=runner)
        with patch("shutil.which", return_value="/usr/bin/op"), patch.dict(
            os.environ, {"OP_SERVICE_ACCOUNT_TOKEN": "test-only-token"}
        ):
            injector.finalize_created_credential(
                credential_alias="op://Job Applications/Example ATS",
                exact_origin=ORIGIN,
            )

        self.assertEqual(commands[0][:3], ["op", "item", "edit"])
        self.assertIn(f"url={ORIGIN}", commands[0])

    def test_archives_provisional_credential_when_account_exists(self) -> None:
        commands: list[list[str]] = []

        def runner(command, **kwargs):
            del kwargs
            commands.append(command)
            return type("Result", (), {"returncode": 0, "stdout": ""})()

        injector = OnePasswordCliInjector(runner=runner)
        with patch("shutil.which", return_value="/usr/bin/op"), patch.dict(
            os.environ, {"OP_SERVICE_ACCOUNT_TOKEN": "test-only-token"}
        ):
            injector.discard_created_credential(
                credential_alias="op://Job Applications/Example ATS",
            )

        self.assertEqual(commands[0][:3], ["op", "item", "delete"])
        self.assertIn("--archive", commands[0])

    def test_rotates_credential_without_password_argument(self) -> None:
        commands: list[list[str]] = []

        def runner(command, **kwargs):
            del kwargs
            commands.append(command)
            stdout = ""
            if command[:2] == ["op", "read"]:
                stdout = EMAIL if command[-1].endswith("/username") else "test-only-password"
            return type("Result", (), {"returncode": 0, "stdout": stdout})()

        injector = OnePasswordCliInjector(runner=runner)
        with patch("shutil.which", return_value="/usr/bin/op"), patch.dict(
            os.environ, {"OP_SERVICE_ACCOUNT_TOKEN": "test-only-token"}
        ):
            injector.rotate_and_inject(
                credential_alias="op://Job Applications/Example ATS",
                sink=FakeSink(),
            )

        edit = commands[0]
        self.assertEqual(edit[:3], ["op", "item", "edit"])
        self.assertIn("--generate-password=letters,digits,symbols,32", edit)
        self.assertNotIn("test-only-password", str(edit))

    def test_write_probe_creates_and_archives_without_returning_generated_output(self) -> None:
        commands: list[list[str]] = []
        kwargs_seen: list[dict[str, object]] = []

        def runner(command, **kwargs):
            commands.append(command)
            kwargs_seen.append(kwargs)
            return type("Result", (), {"returncode": 0})()

        injector = OnePasswordCliInjector(runner=runner)
        with patch("shutil.which", return_value="/usr/bin/op"), patch.dict(
            os.environ, {"OP_SERVICE_ACCOUNT_TOKEN": "test-only-token"}
        ):
            status = injector.probe_write_and_archive()

        self.assertEqual(status, "passed")
        self.assertEqual(commands[0][:3], ["op", "item", "create"])
        self.assertEqual(commands[1][:3], ["op", "item", "delete"])
        self.assertIn("--archive", commands[1])
        self.assertTrue(all(call["stdout"] is subprocess.DEVNULL for call in kwargs_seen))

    def test_write_probe_reports_create_failure_without_archive_attempt(self) -> None:
        commands: list[list[str]] = []

        def runner(command, **kwargs):
            del kwargs
            commands.append(command)
            return type("Result", (), {"returncode": 1})()

        injector = OnePasswordCliInjector(runner=runner)
        with patch("shutil.which", return_value="/usr/bin/op"), patch.dict(
            os.environ, {"OP_SERVICE_ACCOUNT_TOKEN": "test-only-token"}
        ):
            status = injector.probe_write_and_archive()

        self.assertEqual(status, "create_failed")
        self.assertEqual(len(commands), 1)

    def test_counts_provisional_login_by_title_without_reading_fields(self) -> None:
        commands: list[list[str]] = []

        def runner(command, **kwargs):
            del kwargs
            commands.append(command)
            payload = [
                {"id": "item-cdpq", "title": "CDPQ Workday"},
                {"id": "item-other", "title": "Other ATS"},
            ]
            return type(
                "Result",
                (),
                {"returncode": 0, "stdout": json.dumps(payload)},
            )()

        injector = OnePasswordCliInjector(runner=runner)
        with patch("shutil.which", return_value="/usr/bin/op"), patch.dict(
            os.environ, {"OP_SERVICE_ACCOUNT_TOKEN": "test-only-token"}
        ):
            count = injector.count_login_items_by_alias(
                "op://Job Applications/CDPQ Workday"
            )

        self.assertEqual(count, 1)
        self.assertEqual(commands[0][:3], ["op", "item", "list"])
        flattened = " ".join(part for command in commands for part in command)
        self.assertNotIn("item get", flattened)
        self.assertNotIn("--reveal", flattened)
        self.assertNotIn("password", flattened.casefold())
        self.assertNotIn("username", flattened.casefold())

    def test_exact_origin_lookup_reads_metadata_without_secret_fields(self) -> None:
        commands: list[list[str]] = []

        def runner(command, **kwargs):
            del kwargs
            commands.append(command)
            if command[:3] == ["op", "item", "list"]:
                payload = [{"id": "item-cdpq", "title": "CDPQ Workday"}]
            elif command[:3] == ["op", "item", "get"]:
                payload = {
                    "id": "item-cdpq",
                    "title": "CDPQ Workday",
                    "urls": [
                        {
                            "href": "https://cdpq.wd10.myworkdayjobs.com/en-US/CDPQ",
                            "primary": True,
                        }
                    ],
                }
            else:
                raise AssertionError(command)
            return type(
                "Result",
                (),
                {"returncode": 0, "stdout": json.dumps(payload)},
            )()

        injector = OnePasswordCliInjector(runner=runner)
        with patch("shutil.which", return_value="/usr/bin/op"), patch.dict(
            os.environ, {"OP_SERVICE_ACCOUNT_TOKEN": "test-only-token"}
        ):
            result = injector.find_login_for_origin(
                "https://cdpq.wd10.myworkdayjobs.com"
            )

        self.assertEqual(result.status, CredentialLookupStatus.FOUND)
        self.assertEqual(
            result.credential_alias,
            "op://Job Applications/item-cdpq",
        )
        flattened = " ".join(part for command in commands for part in command)
        self.assertNotIn("--reveal", flattened)
        self.assertNotIn("label=password", flattened)
        self.assertNotIn("label=username", flattened)

    def test_exact_origin_lookup_reports_missing_and_ignores_other_origins(self) -> None:
        def runner(command, **kwargs):
            del kwargs
            payload = (
                [{"id": "item-other", "title": "Other"}]
                if command[:3] == ["op", "item", "list"]
                else {
                    "id": "item-other",
                    "urls": [{"href": "https://other.example.com/login"}],
                }
            )
            return type(
                "Result",
                (),
                {"returncode": 0, "stdout": json.dumps(payload)},
            )()

        injector = OnePasswordCliInjector(runner=runner)
        with patch("shutil.which", return_value="/usr/bin/op"), patch.dict(
            os.environ, {"OP_SERVICE_ACCOUNT_TOKEN": "test-only-token"}
        ):
            result = injector.find_login_for_origin(
                "https://cdpq.wd10.myworkdayjobs.com"
            )
        self.assertEqual(result.status, CredentialLookupStatus.NOT_FOUND)

    def test_exact_origin_lookup_reports_multiple_matches_as_ambiguous(self) -> None:
        def runner(command, **kwargs):
            del kwargs
            if command[:3] == ["op", "item", "list"]:
                payload = [{"id": "first"}, {"id": "second"}]
            else:
                payload = {
                    "urls": [{"href": "https://cdpq.wd10.myworkdayjobs.com"}]
                }
            return type(
                "Result",
                (),
                {"returncode": 0, "stdout": json.dumps(payload)},
            )()

        injector = OnePasswordCliInjector(runner=runner)
        with patch("shutil.which", return_value="/usr/bin/op"), patch.dict(
            os.environ, {"OP_SERVICE_ACCOUNT_TOKEN": "test-only-token"}
        ):
            result = injector.find_login_for_origin(
                "https://cdpq.wd10.myworkdayjobs.com"
            )
        self.assertEqual(result.status, CredentialLookupStatus.AMBIGUOUS)
        self.assertEqual(result.match_count, 2)


class SecureAuthServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.database = WorkflowDatabase(Path(self.directory.name) / "workflow.db")
        self.database.initialize()
        self.job_key = "linkedin:auth-001"
        self.account_key = "greenhouse:example"
        self.database.insert_job(
            self.job_key,
            JobOffer(
                source="LinkedIn",
                source_job_id="auth-001",
                employer="Example",
                title="Analyst",
                country="France",
                application_url=ORIGIN + "/apply",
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
        self.service = SecureAuthService(self.database)

    def tearDown(self) -> None:
        self.directory.cleanup()

    def test_sign_in_requires_exact_origin_and_records_only_safe_metadata(self) -> None:
        injector = FakeInjector()
        sink = FakeSink()
        result = self.service.secure_sign_in(
            job_key=self.job_key,
            account_key=self.account_key,
            page_url=sink.url,
            injector=injector,
            sink=sink,
        )
        self.assertEqual(result.status, AuthOperationStatus.CREDENTIALS_ENTERED)
        self.assertEqual(injector.calls, ["op://Job Applications/Example ATS"])
        self.assertNotIn("test-only-password", str(result.as_dict()))
        self.assertNotIn("test-only-password", str(self.database.events_for(self.job_key)))
        self.assertEqual(
            self.database.get_account(self.account_key).state,
            AccountState.SECURE_HANDOFF,
        )

    def test_sign_in_blocks_unreconciled_account_state_before_vault_access(self) -> None:
        self.database.update_account_state(
            self.account_key,
            AccountState.ACCOUNT_CREATION_PENDING,
        )
        injector = FakeInjector()
        with self.assertRaisesRegex(SecureAuthError, "requires reconciliation"):
            self.service.secure_sign_in(
                job_key=self.job_key,
                account_key=self.account_key,
                page_url=ORIGIN + "/login",
                injector=injector,
                sink=FakeSink(ORIGIN + "/login"),
            )
        self.assertEqual(injector.calls, [])

    def test_sign_in_blocks_origin_mismatch_before_vault_access(self) -> None:
        injector = FakeInjector()
        with self.assertRaises(SecureAuthError):
            self.service.secure_sign_in(
                job_key=self.job_key,
                account_key=self.account_key,
                page_url="https://evil.example/login",
                injector=injector,
                sink=FakeSink("https://evil.example/login"),
            )
        self.assertEqual(injector.calls, [])

    def test_account_action_approval_is_origin_bound_and_single_use(self) -> None:
        approval_id = self.service.request_action(
            job_key=self.job_key,
            account_key=self.account_key,
            action=AuthAction.RESET_PASSWORD,
        )
        self.assertEqual(
            self.database.get_account(self.account_key).state,
            AccountState.RESET_REQUESTED,
        )
        self.service.approve_action(approval_id)
        self.service.consume_action(
            approval_id=approval_id,
            job_key=self.job_key,
            account_key=self.account_key,
            action=AuthAction.RESET_PASSWORD,
            page_url=ORIGIN + "/forgot-password",
        )
        with self.assertRaises(DatabaseError):
            self.service.consume_action(
                approval_id=approval_id,
                job_key=self.job_key,
                account_key=self.account_key,
                action=AuthAction.RESET_PASSWORD,
                page_url=ORIGIN + "/forgot-password",
            )

    def test_verification_persists_hashes_but_not_reference_or_code(self) -> None:
        sink = FakeSink(ORIGIN + "/verify")
        request_id, result = self.service.resolve_verification(
            job_key=self.job_key,
            account_key=self.account_key,
            page_url=sink.url,
            mailbox_account=EMAIL,
            sender_domain="example.com",
            reference_token="JOB-SECRET-REFERENCE",
            resolver=FakeVerificationResolver(),
            sink=sink,
        )
        checkpoint = self.database.get_verification_checkpoint(request_id)
        self.assertEqual(result.status, AuthOperationStatus.VERIFICATION_MATERIAL_ENTERED)
        self.assertEqual(checkpoint.state.value, "completed")
        self.assertNotEqual(checkpoint.reference_hash, "JOB-SECRET-REFERENCE")
        persisted = str(checkpoint) + str(self.database.events_for(self.job_key))
        self.assertNotIn("JOB-SECRET-REFERENCE", persisted)
        self.assertNotIn("123456", persisted)

    def test_mcp_facade_returns_only_safe_account_metadata(self) -> None:
        payload = SafeMcpFacade(self.database).auth_status(
            self.job_key, self.account_key
        ).as_dict()
        serialized = json.dumps(payload)
        self.assertEqual(payload["operation"], "auth_status")
        self.assertNotIn("credential_alias", serialized)
        self.assertNotIn("test-only-password", serialized)
        self.assertNotIn("verification_code", serialized.casefold())

    def test_mcp_facade_rejects_cross_origin_status_without_exposing_secrets(self) -> None:
        mismatched_job_key = "linkedin:auth-origin-mismatch"
        self.database.insert_job(
            mismatched_job_key,
            JobOffer(
                source="LinkedIn",
                source_job_id="auth-origin-mismatch",
                employer="Different ATS",
                title="Analyst",
                country="France",
                application_url="https://example.wd3.myworkdayjobs.com/job/123",
            ),
            initial_state=ApplicationState.AUTH_PENDING,
        )

        with self.assertRaisesRegex(
            SecureAuthError, "job origin does not match ATS account origin"
        ) as raised:
            SafeMcpFacade(self.database).auth_status(
                mismatched_job_key, self.account_key
            )

        message = str(raised.exception)
        self.assertNotIn("credential_alias", message)
        self.assertNotIn("test-only-password", message)
        self.assertNotIn("op://", message)

    def test_request_action_rejects_cross_origin_before_state_change(self) -> None:
        mismatched_job_key = "linkedin:auth-request-origin-mismatch"
        self.database.insert_job(
            mismatched_job_key,
            JobOffer(
                source="LinkedIn",
                source_job_id="auth-request-origin-mismatch",
                employer="Different ATS",
                title="Analyst",
                country="France",
                application_url="https://example.wd3.myworkdayjobs.com/job/456",
            ),
            initial_state=ApplicationState.AUTH_PENDING,
        )
        before_state = self.database.get_account(self.account_key).state
        with self.database.connection() as connection:
            before_count = connection.execute(
                "SELECT COUNT(*) FROM auth_action_approvals"
            ).fetchone()[0]

        with self.assertRaisesRegex(
            SecureAuthError, "job origin does not match ATS account origin"
        ):
            self.service.request_action(
                job_key=mismatched_job_key,
                account_key=self.account_key,
                action=AuthAction.CREATE_ACCOUNT,
            )

        self.assertEqual(self.database.get_account(self.account_key).state, before_state)
        with self.database.connection() as connection:
            after_count = connection.execute(
                "SELECT COUNT(*) FROM auth_action_approvals"
            ).fetchone()[0]
        self.assertEqual(after_count, before_count)

    def test_origin_comparison_accepts_paths_case_and_default_https_port(self) -> None:
        normalized_job_key = "linkedin:auth-normalized-origin"
        self.database.insert_job(
            normalized_job_key,
            JobOffer(
                source="LinkedIn",
                source_job_id="auth-normalized-origin",
                employer="Example",
                title="Analyst",
                country="France",
                application_url="HTTPS://JOBS.EXAMPLE.COM:443/company/job/789?source=test",
            ),
            initial_state=ApplicationState.AUTH_PENDING,
        )

        payload = SafeMcpFacade(self.database).auth_status(
            normalized_job_key, self.account_key
        ).as_dict()
        self.assertTrue(payload["ok"])

    def test_origin_comparison_rejects_missing_or_non_https_job_url(self) -> None:
        for suffix, application_url in (
            ("missing", ""),
            ("http", "http://jobs.example.com/apply"),
            ("malformed-port", "https://jobs.example.com:not-a-port/apply"),
        ):
            with self.subTest(application_url=application_url):
                job_key = f"linkedin:auth-{suffix}-origin"
                self.database.insert_job(
                    job_key,
                    JobOffer(
                        source="LinkedIn",
                        source_job_id=f"auth-{suffix}-origin",
                        employer="Example",
                        title="Analyst",
                        country="France",
                        application_url=application_url,
                    ),
                    initial_state=ApplicationState.AUTH_PENDING,
                )
                with self.assertRaisesRegex(
                    SecureAuthError, "job application URL must use HTTPS"
                ):
                    SafeMcpFacade(self.database).auth_status(
                        job_key, self.account_key
                    )


class GraphResolverTests(unittest.TestCase):
    def request(self) -> VerificationRequest:
        now = datetime.now(UTC).replace(microsecond=0)
        return VerificationRequest(
            request_id="request-1",
            job_key="linkedin:1",
            account_key="greenhouse:example",
            exact_origin=ORIGIN,
            mailbox_account=EMAIL,
            sender_domain="example.com",
            reference_token="JOB-123",
            requested_after=(now - timedelta(minutes=5)).isoformat().replace("+00:00", "Z"),
            expires_at=(now + timedelta(minutes=5)).isoformat().replace("+00:00", "Z"),
        )

    def test_enters_one_code_from_one_strictly_matching_message(self) -> None:
        request = self.request()
        payload = {
            "value": [
                {
                    "id": "message-1",
                    "subject": "JOB-123 verification",
                    "receivedDateTime": datetime.now(UTC)
                    .replace(microsecond=0)
                    .isoformat()
                    .replace("+00:00", "Z"),
                    "from": {"emailAddress": {"address": "auth@example.com"}},
                    "body": {"content": "Your verification code is 654321"},
                    "internetMessageHeaders": [
                        {"name": "Authentication-Results", "value": "dmarc=pass"}
                    ],
                }
            ]
        }
        resolver = GraphOutlookVerificationResolver(
            FakeTokenProvider(),
            opener=lambda *args, **kwargs: FakeHttpResponse(payload),
        )
        sink = FakeSink(ORIGIN + "/verify")
        result = resolver.resolve(request, sink)
        self.assertEqual(result.status, AuthOperationStatus.VERIFICATION_MATERIAL_ENTERED)
        self.assertEqual(sink.code, "654321")
        self.assertNotIn("654321", str(result.as_dict()))

    def test_rejects_wrong_sender_domain(self) -> None:
        request = self.request()
        payload = {
            "value": [
                {
                    "id": "message-1",
                    "subject": "JOB-123 verification",
                    "receivedDateTime": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
                    "from": {"emailAddress": {"address": "auth@evil.example"}},
                    "body": {"content": "Your verification code is 654321"},
                    "internetMessageHeaders": [
                        {"name": "Authentication-Results", "value": "dmarc=pass"}
                    ],
                }
            ]
        }
        resolver = GraphOutlookVerificationResolver(
            FakeTokenProvider(),
            opener=lambda *args, **kwargs: FakeHttpResponse(payload),
        )
        result = resolver.resolve(request, FakeSink(ORIGIN + "/verify"))
        self.assertEqual(result.status, AuthOperationStatus.PENDING)

    def test_rejects_message_without_sender_authentication_pass(self) -> None:
        request = self.request()
        payload = {
            "value": [
                {
                    "id": "message-1",
                    "subject": "JOB-123 verification",
                    "receivedDateTime": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
                    "from": {"emailAddress": {"address": "auth@example.com"}},
                    "body": {"content": "Your verification code is 654321"},
                    "internetMessageHeaders": [
                        {"name": "Authentication-Results", "value": "dmarc=fail"}
                    ],
                }
            ]
        }
        resolver = GraphOutlookVerificationResolver(
            FakeTokenProvider(),
            opener=lambda *args, **kwargs: FakeHttpResponse(payload),
        )
        result = resolver.resolve(request, FakeSink(ORIGIN + "/verify"))
        self.assertEqual(result.status, AuthOperationStatus.PENDING)


class MsalMailboxIdentityTests(unittest.TestCase):
    class FakeCache:
        has_state_changed = True

        def deserialize(self, serialized: str) -> None:
            del serialized

        def serialize(self) -> str:
            return "test-cache"

    @staticmethod
    def modules(
        username: str,
        writes: list[tuple[str, str, str]],
        *,
        load_error: bool = False,
    ):
        class FakePersistence:
            is_encrypted = True

            def exists(self) -> bool:
                return load_error

            def load(self) -> str:
                if load_error:
                    raise RuntimeError("test-only unreadable cache")
                return ""

            def save(self, value: str) -> None:
                writes.append(("encrypted-cache", "local", value))

        class FakeApp:
            def __init__(self, *args, **kwargs) -> None:
                del args, kwargs

            def get_accounts(self, username=None):
                del username
                return []

            def acquire_token_silent(self, scopes, account=None):
                del scopes, account
                return None

            def initiate_device_flow(self, scopes):
                del scopes
                return {"user_code": "local-only", "message": "local prompt"}

            def acquire_token_by_device_flow(self, flow, **kwargs):
                del flow, kwargs
                return {
                    "access_token": "test-access-token",
                    "id_token_claims": {"preferred_username": username},
                }

        msal = SimpleNamespace(
            SerializableTokenCache=MsalMailboxIdentityTests.FakeCache,
            PublicClientApplication=FakeApp,
        )
        msal_extensions = SimpleNamespace(
            build_encrypted_persistence=lambda location: FakePersistence()
        )
        return {"msal": msal, "msal_extensions": msal_extensions}

    def test_wrong_microsoft_account_is_rejected_before_cache_write(self) -> None:
        writes: list[tuple[str, str, str]] = []
        provider = MsalKeyringTokenProvider(
            client_id="test-client",
            mailbox_account=EMAIL,
            cache_path="test-token-cache.bin",
            device_prompt=lambda message: None,
        )
        with patch.dict(
            sys.modules,
            self.modules("different-person@outlook.com", writes),
        ):
            with self.assertRaisesRegex(
                OutlookGraphError, "different mailbox; token was rejected"
            ):
                provider.acquire_token()
        self.assertEqual(writes, [])

    def test_exact_microsoft_account_is_accepted_and_cached(self) -> None:
        writes: list[tuple[str, str, str]] = []
        provider = MsalKeyringTokenProvider(
            client_id="test-client",
            mailbox_account=EMAIL,
            cache_path="test-token-cache.bin",
            device_prompt=lambda message: None,
        )
        with patch.dict(sys.modules, self.modules(EMAIL, writes)):
            token = provider.acquire_token()
        self.assertEqual(token, "test-access-token")
        self.assertEqual(len(writes), 1)

    def test_unreadable_encrypted_cache_is_quarantined_before_reauthorization(self) -> None:
        writes: list[tuple[str, str, str]] = []
        with tempfile.TemporaryDirectory() as directory:
            cache_path = Path(directory) / "token-cache.bin"
            cache_path.write_bytes(b"test-only-unreadable-cache")
            provider = MsalKeyringTokenProvider(
                client_id="test-client",
                mailbox_account=EMAIL,
                cache_path=cache_path,
                device_prompt=lambda message: None,
            )
            with patch.dict(
                sys.modules,
                self.modules(EMAIL, writes, load_error=True),
            ):
                token = provider.acquire_token()

            backups = list(cache_path.parent.glob("token-cache.bin.unreadable-*"))
            self.assertEqual(token, "test-access-token")
            self.assertFalse(cache_path.exists())
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_bytes(), b"test-only-unreadable-cache")
            self.assertEqual(len(writes), 1)

    def test_device_flow_timeout_is_reported_without_hanging(self) -> None:
        writes: list[tuple[str, str, str]] = []
        modules = self.modules(EMAIL, writes)
        base_app = modules["msal"].PublicClientApplication

        class PendingApp(base_app):
            def acquire_token_by_device_flow(self, flow, **kwargs):
                del flow
                self.exit_condition = kwargs.get("exit_condition")
                return {"error": "authorization_pending"}

        modules["msal"].PublicClientApplication = PendingApp
        provider = MsalKeyringTokenProvider(
            client_id="test-client",
            mailbox_account=EMAIL,
            cache_path="test-token-cache.bin",
            device_prompt=lambda message: None,
            device_flow_timeout_seconds=0,
        )
        with patch.dict(sys.modules, modules):
            with self.assertRaisesRegex(OutlookGraphError, "timed out"):
                provider.acquire_token()
        self.assertEqual(writes, [])


class PasswordRecoveryProbeTests(unittest.TestCase):
    def request(self) -> PasswordRecoveryProbeRequest:
        now = datetime.now(UTC).replace(microsecond=0)
        return PasswordRecoveryProbeRequest(
            mailbox_account=EMAIL,
            exact_origin="https://cdpq.wd10.myworkdayjobs.com",
            sender_domains=("myworkday.com", "workday.com", "cdpq.com"),
            subject_markers=("password", "mot de passe", "workday"),
            requested_after=(now - timedelta(minutes=1)).isoformat().replace("+00:00", "Z"),
            expires_at=(now + timedelta(minutes=5)).isoformat().replace("+00:00", "Z"),
        )

    @staticmethod
    def message(
        message_id: str = "reset-1",
        *,
        sender: str = "no-reply@myworkday.com",
        subject: str = "Reset your Workday password",
        authenticated: str = "dmarc=pass",
    ) -> dict[str, object]:
        return {
            "id": message_id,
            "subject": subject,
            "receivedDateTime": datetime.now(UTC)
            .replace(microsecond=0)
            .isoformat()
            .replace("+00:00", "Z"),
            "from": {"emailAddress": {"address": sender}},
            "internetMessageHeaders": [
                {"name": "Authentication-Results", "value": authenticated}
            ],
        }

    def probe(self, messages: list[dict[str, object]]) -> GraphOutlookPasswordRecoveryProbe:
        return GraphOutlookPasswordRecoveryProbe(
            FakeTokenProvider(),
            opener=lambda *args, **kwargs: FakeHttpResponse({"value": messages}),
        )

    def test_one_authenticated_reset_message_proves_existing_account(self) -> None:
        result = self.probe([self.message()]).observe(self.request())
        self.assertEqual(result.status, AccountExistenceStatus.EXISTING_ACCOUNT)
        self.assertTrue(result.evidence_hash)
        self.assertNotIn("yann.brou222", str(result.as_dict()))

    def test_no_matching_message_is_not_treated_as_account_absence(self) -> None:
        result = self.probe(
            [self.message(sender="no-reply@evil.example")]
        ).observe(self.request())
        self.assertEqual(result.status, AccountExistenceStatus.NOT_PROVEN)

    def test_multiple_matching_messages_are_ambiguous(self) -> None:
        result = self.probe(
            [self.message("reset-1"), self.message("reset-2")]
        ).observe(self.request())
        self.assertEqual(result.status, AccountExistenceStatus.AMBIGUOUS)
        self.assertTrue(result.requires_user_action)

    def test_unauthenticated_message_does_not_prove_account(self) -> None:
        result = self.probe(
            [self.message(authenticated="dmarc=fail")]
        ).observe(self.request())
        self.assertEqual(result.status, AccountExistenceStatus.NOT_PROVEN)


class SchemaMigrationTests(unittest.TestCase):
    def test_schema_three_database_migrates_to_schema_four(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.db"
            connection = sqlite3.connect(path)
            connection.execute(
                "CREATE TABLE schema_metadata(schema_version INTEGER, applied_at TEXT)"
            )
            connection.execute(
                "INSERT INTO schema_metadata(schema_version, applied_at) VALUES (3, 'earlier')"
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
                    "SELECT name FROM sqlite_master WHERE name = 'campaign_authorizations'"
                ).fetchone()
            self.assertEqual(version, SCHEMA_VERSION)
            self.assertIsNotNone(table)


if __name__ == "__main__":
    unittest.main()
