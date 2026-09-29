from __future__ import annotations

import ast
import json
import tempfile
import unittest
from pathlib import Path

from ats_automation.database import DatabaseError, WorkflowDatabase
from ats_automation.enums import ApplicationState, ApprovalStatus
from ats_automation.models import JobOffer
from ats_automation.mcp_facade import SafeMcpFacade


class Phase5McpContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.database = WorkflowDatabase(Path(self.directory.name) / "workflow.db")
        self.database.initialize()
        self.job_key = "linkedin:phase5-mcp"
        self.database.insert_job(
            self.job_key,
            JobOffer(
                source="LinkedIn",
                source_job_id="phase5-mcp",
                employer="Example",
                title="Analyst",
                country="France",
                application_url="https://boards.greenhouse.io/example/jobs/123",
                ats_platform="Greenhouse",
            ),
            initial_state=ApplicationState.PREPARED,
        )
        self.database.save_browser_checkpoint(
            job_key=self.job_key,
            adapter="Greenhouse",
            origin="https://boards.greenhouse.io",
            page_url="https://boards.greenhouse.io/example/jobs/123",
            phase="prepared",
            form_fingerprint="safe-form-hash",
            completed_fields=("email", "resume"),
            answer_fingerprints={"email": "a" * 64, "resume": "b" * 64},
            state="prepared",
        )
        self.facade = SafeMcpFacade(self.database)

    def tearDown(self) -> None:
        self.directory.cleanup()

    def test_status_returns_checkpoint_counts_without_values_or_urls(self) -> None:
        payload = self.facade.application_status(self.job_key).as_dict()
        serialized = json.dumps(payload)
        self.assertEqual(payload["state"], "prepared")
        self.assertEqual(payload["safe_details"]["completed_field_count"], 2)
        self.assertNotIn("yann.brou222", serialized)
        self.assertNotIn("boards.greenhouse.io", serialized)
        self.assertNotIn("answer_fingerprints", serialized)

    def test_submission_approval_is_job_bound_and_mcp_does_not_execute_it(self) -> None:
        requested = self.facade.request_submission_action(job_key=self.job_key).as_dict()
        approval_id = requested["safe_details"]["approval_id"]
        approved = self.facade.approve_submission_action(
            job_key=self.job_key,
            approval_id=approval_id,
        ).as_dict()

        self.assertEqual(approved["state"], "approved")
        self.assertEqual(
            self.database.get_submission_approval(approval_id).status,
            ApprovalStatus.APPROVED,
        )
        self.assertEqual(
            self.database.get_job(self.job_key).state,
            ApplicationState.APPROVAL_PENDING,
        )

    def test_submission_approval_cannot_be_approved_for_another_job(self) -> None:
        approval_id = self.facade.request_submission_action(
            job_key=self.job_key
        ).safe_details["approval_id"]
        with self.assertRaises(DatabaseError):
            self.facade.approve_submission_action(
                job_key="linkedin:different-job",
                approval_id=approval_id,
            )
        self.assertEqual(
            self.database.get_submission_approval(approval_id).status,
            ApprovalStatus.PENDING,
        )

    def test_mcp_exposes_only_status_and_approval_controls(self) -> None:
        source = Path("apps/mcp_server/server.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        tools = {
            node.name: tuple(argument.arg for argument in node.args.args)
            for node in tree.body
            if isinstance(node, ast.FunctionDef)
            and any(
                isinstance(decorator, ast.Call)
                and isinstance(decorator.func, ast.Attribute)
                and decorator.func.attr == "tool"
                for decorator in node.decorator_list
            )
        }
        self.assertEqual(
            set(tools),
            {
                "application_status",
                "request_submission_action",
                "approve_submission_action",
                "auth_status",
                "request_auth_action",
                "approve_auth_action",
                "request_campaign_authorization",
                "approve_campaign_authorization",
                "authorize_auth_action",
                "authorize_submission_action",
            },
        )
        forbidden = {"password", "token", "cookie", "code", "reset_link", "secret"}
        for parameters in tools.values():
            self.assertTrue(forbidden.isdisjoint(parameters))


if __name__ == "__main__":
    unittest.main()
