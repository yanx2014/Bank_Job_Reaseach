from __future__ import annotations

import csv
import json
import os
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from scripts import job_tracking, post_application_capture
from scripts.github_capture_sync import GitHubCaptureSynchronizer, GitHubSyncError


class PostApplicationCaptureTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        (self.root / "config").mkdir(parents=True)
        (self.root / "data/job_tracking").mkdir(parents=True)
        (self.root / "config/job_tracking_contract.json").write_text(
            job_tracking.CONTRACT_PATH.read_text(encoding="utf-8"), encoding="utf-8"
        )
        contract = job_tracking.load_contract(self.root / "config/job_tracking_contract.json")
        for spec in contract["files"].values():
            target = self.root / spec["path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("w", encoding="utf-8", newline="") as handle:
                csv.writer(handle, lineterminator="\n").writerow(spec["headers"])

    def tearDown(self) -> None:
        self.directory.cleanup()

    @staticmethod
    def receipt() -> dict[str, object]:
        return {
            "schema_version": "1.0.0",
            "identity_basis": "ats_requisition_id",
            "source_platform": "company_site",
            "source_job_id": "",
            "ats_requisition_id": "R-TEST-1",
            "canonical_job_url": "https://jobs.example.com/job/R-TEST-1",
            "application_url": "https://jobs.example.com/job/R-TEST-1",
            "company_name": "Example Bank",
            "legal_entity": "Example Bank",
            "job_title": "Analyst",
            "location_city": "Paris",
            "location_country": "France",
            "posting_language": "en",
            "employee_band": "unknown",
            "workplace_type": "unknown",
            "employment_type": "full_time",
            "experience_level": "entry_level",
            "salary_disclosed": False,
            "salary_period": "unknown",
            "listing_status": "active",
            "application_method": "company_ats",
            "ats_origin": "https://jobs.example.com",
            "account_state": "authenticated",
            "verification_status": "not_required",
            "submitted_at": "2026-10-08T10:00:00Z",
            "submission_confirmation_status": "confirmed",
            "submission_reference_hash": "b" * 64,
            "documents": [{
                "document_type": "resume",
                "language": "en",
                "filename": "Resume.pdf",
                "sha256": "a" * 64,
                "source_version": "test",
                "linkedin_match_status": "matched",
                "verified_at": "2026-10-08T09:59:00Z",
                "storage_reference": "documents/Resume.pdf",
                "document_status": "uploaded",
            }],
        }

    def _rows(self, name: str) -> list[dict[str, str]]:
        contract = job_tracking.load_contract(self.root / "config/job_tracking_contract.json")
        spec = contract["files"][name]
        with (self.root / spec["path"]).open(encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    def test_confirmed_receipt_updates_required_csvs_idempotently(self) -> None:
        first = post_application_capture.capture_receipt(self.receipt(), self.root, sync_github=False)
        first_contents = {
            path.relative_to(self.root): path.read_bytes()
            for path in (self.root / "data/job_tracking").glob("*.csv")
        }
        second = post_application_capture.capture_receipt(self.receipt(), self.root, sync_github=False)

        self.assertEqual(first["application_id"], second["application_id"])
        self.assertEqual(len(self._rows("job_offers")), 1)
        self.assertEqual(len(self._rows("applications")), 1)
        self.assertEqual(len(self._rows("application_events")), 1)
        self.assertEqual(len(self._rows("application_documents")), 1)
        application = self._rows("applications")[0]
        self.assertEqual(application["post_application_capture_status"], "complete")
        self.assertEqual(application["application_status"], "SUBMITTED")
        self.assertTrue(application["post_application_capture_at"])
        self.assertEqual(
            first_contents,
            {
                path.relative_to(self.root): path.read_bytes()
                for path in (self.root / "data/job_tracking").glob("*.csv")
            },
        )
        job_tracking.validate_all(self.root)

    def _prepare_isolated_git(self):
        def git(root, *args):
            return subprocess.run(["git", *args], cwd=root, capture_output=True,
                                  text=True, check=True, env=dict(os.environ)).stdout.strip()
        remote = Path(self.directory.name) / "remote.git"
        git(self.root, "init", "--bare", str(remote))
        git(self.root, "init", "-b", "main")
        git(self.root, "config", "user.name", "Capture Test")
        git(self.root, "config", "user.email", "capture@example.invalid")
        git(self.root, "remote", "add", "origin", str(remote))
        contract = json.loads((post_application_capture.REPO_ROOT / post_application_capture.CAPTURE_CONTRACT).read_text(encoding="utf-8"))
        contract["github_sync"].update(branch="current", expected_remote_url=str(remote), isolate_capture=True)
        (self.root / post_application_capture.CAPTURE_CONTRACT).write_text(json.dumps(contract), encoding="utf-8")
        (self.root / ".gitignore").write_text("runtime/\nremote.git/\n", encoding="utf-8")
        git(self.root, "add", ".")
        git(self.root, "commit", "-m", "initial")
        git(self.root, "push", "-u", "origin", "main")
        return git

    def test_default_capture_syncs_an_isolated_clone_and_preserves_user_edits(self):
        git = self._prepare_isolated_git()
        unrelated = self.root / "user_work.txt"
        unrelated.write_text("preserve this work", encoding="utf-8")
        result = post_application_capture.capture_receipt(self.receipt(), self.root)
        self.assertEqual(result["github_sync_status"], "complete")
        self.assertEqual(result["github_branch"], "main")
        self.assertEqual(unrelated.read_text(encoding="utf-8"), "preserve this work")
        remote_text = git(self.root, "show", "origin/main:data/job_tracking/applications.csv")
        # Refresh remote ref explicitly because dirty caller is intentionally untouched.
        git(self.root, "fetch", "origin", "main")
        remote_text = git(self.root, "show", "origin/main:data/job_tracking/applications.csv")
        self.assertIn("complete", remote_text)
        self.assertEqual(git(self.root, "rev-parse", "origin/main"), result["github_commit_sha"])
        first_sha = result["github_commit_sha"]
        second = post_application_capture.capture_receipt(self.receipt(), self.root)
        self.assertEqual(first_sha, second["github_commit_sha"])
        self.assertFalse(list((self.root / "runtime/private/capture_outbox").glob("*.json")))

    def test_failed_push_retains_receipt_and_replay_does_not_resubmit(self):
        self._prepare_isolated_git()
        with patch.object(GitHubCaptureSynchronizer, "_push_and_verify", side_effect=GitHubSyncError("network_failure")):
            with self.assertRaises(GitHubSyncError):
                post_application_capture.capture_receipt(self.receipt(), self.root)
        self.assertEqual(len(list((self.root / "runtime/private/capture_outbox").glob("*.json"))), 1)
        result = post_application_capture.reconcile_pending(self.root)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["github_sync_status"], "complete")
        self.assertEqual(len(self._rows("applications")), 1)
        self.assertEqual(len(self._rows("application_events")), 1)

    def test_recruiter_status_is_projected_without_private_identity(self):
        receipt = self.receipt()
        receipt["recruiter_actions"] = [{"action_id": "r1", "action_type": "invitation", "status": "planned"}]
        post_application_capture.capture_receipt(receipt, self.root, sync_github=False)
        self.assertEqual(len(self._rows("application_events")), 2)
        receipt["recruiter_actions"][0]["recruiter_name"] = "Private name"
        with self.assertRaisesRegex(post_application_capture.PostApplicationCaptureError, "unapproved data"):
            post_application_capture.capture_receipt(receipt, self.root, sync_github=False)

    def test_cdpq_reconciliation_preserves_historical_document_hash(self):
        source = post_application_capture.REPO_ROOT
        (self.root / "config/workday_pilots.json").write_bytes(
            (source / "config/workday_pilots.json").read_bytes())
        report = {"exact_origin": "https://cdpq.wd10.myworkdayjobs.com",
                  "job_requisition_id": "R04871", "application_submitted": True,
                  "submission_confirmation_observed": True, "workflow_stage": "submitted",
                  "submitted_at_utc": "2026-10-08T10:00:00Z", "resume_sha256": "c" * 64}
        first = post_application_capture.build_cdpq_receipt(self.root, report)
        post_application_capture.capture_receipt(first, self.root, sync_github=False)
        replacement = self.root / "recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf"
        replacement.parent.mkdir(parents=True)
        replacement.write_bytes(b"%PDF-a newer document")
        report.pop("resume_sha256")
        historical = post_application_capture.build_cdpq_receipt(self.root, report)
        self.assertEqual(historical["documents"][0]["sha256"], "c" * 64)
        report["resume_sha256"] = "d" * 64
        with self.assertRaisesRegex(post_application_capture.PostApplicationCaptureError, "evidence conflicts"):
            post_application_capture.build_cdpq_receipt(self.root, report)
        report.pop("resume_sha256")
        report["submitted_at_utc"] = "2026-10-09T10:00:00Z"
        with self.assertRaisesRegex(post_application_capture.PostApplicationCaptureError, "fingerprint is unavailable"):
            post_application_capture.build_cdpq_receipt(self.root, report)

    def test_unconfirmed_receipt_is_rejected_without_writes(self) -> None:
        receipt = self.receipt()
        receipt["submission_confirmation_status"] = "unknown"
        with self.assertRaisesRegex(
            post_application_capture.PostApplicationCaptureError, "confirmed submission"
        ):
            post_application_capture.capture_receipt(receipt, self.root, sync_github=False)
        self.assertEqual(self._rows("applications"), [])

    def test_optional_reusable_answer_and_queue_item_are_updated_atomically(self) -> None:
        reusable_path = self.root / "profile/job_application/reusable_form_answers.csv"
        reusable_path.parent.mkdir(parents=True)
        reusable_headers = [
            "schema_version", "normalized_question_key", "original_question_label",
            "answer_type", "answer", "scope", "source", "user_validated", "verified_at",
        ]
        with reusable_path.open("w", encoding="utf-8", newline="") as handle:
            csv.writer(handle, lineterminator="\n").writerow(reusable_headers)
        queue_path = self.root / "recherche_emploi/offres/offres_a_postuler.csv"
        queue_path.parent.mkdir(parents=True)
        queue_headers = [
            "added_date", "priority", "employer", "entity", "reference", "title",
            "canonical_url", "source", "source_date", "contract", "location",
            "active_verified_at", "queue_status", "qualification_status",
            "qualification_context", "next_action",
        ]
        with queue_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=queue_headers, lineterminator="\n")
            writer.writeheader()
            writer.writerow({"reference": "R-TEST-1", "queue_status": "VALIDATION_REQUISE"})
        receipt = self.receipt()
        receipt["queue_reference"] = "R-TEST-1"
        receipt["reusable_answers"] = [{
            "normalized_question_key": "preference.example",
            "original_question_label": "Example preference",
            "answer_type": "boolean",
            "answer": "false",
            "scope": "all_application_forms",
            "source": "user_confirmation",
            "user_validated": "true",
        }]

        post_application_capture.capture_receipt(receipt, self.root, sync_github=False)

        with reusable_path.open(encoding="utf-8", newline="") as handle:
            answers = list(csv.DictReader(handle))
        with queue_path.open(encoding="utf-8", newline="") as handle:
            queue = list(csv.DictReader(handle))
        self.assertEqual(answers[0]["normalized_question_key"], "preference.example")
        self.assertEqual(queue[0]["queue_status"], "SOUMISE")

    def test_capture_contract_inventories_every_versioned_csv(self) -> None:
        result = subprocess.run(
            ["git", "ls-files", "*.csv"],
            cwd=job_tracking.REPO_ROOT,
            env=dict(os.environ),
            check=True,
            capture_output=True,
            text=True,
        )
        tracked = {line.replace("\\", "/") for line in result.stdout.splitlines() if line}
        configured = {
            item["path"] for item in post_application_capture.inventory(job_tracking.REPO_ROOT)
        }
        self.assertEqual(configured, tracked)

    def test_cdpq_safe_report_builds_a_secret_free_confirmed_receipt(self) -> None:
        receipt = post_application_capture.build_cdpq_receipt(
            job_tracking.REPO_ROOT,
            {
                "exact_origin": "https://cdpq.wd10.myworkdayjobs.com",
                "job_requisition_id": "R04871",
                "application_submitted": True,
                "submission_confirmation_observed": True,
                "workflow_stage": "submitted",
                "submitted_at_utc": "2026-10-08T10:00:00Z",
                "resume_sha256": "a" * 64,
            },
        )
        self.assertEqual(receipt["application_method"], "company_ats")
        self.assertEqual(receipt["employment_type"], "unknown")
        self.assertEqual(receipt["first_seen_at"], "2026-10-07")
        self.assertEqual(receipt["documents"][0]["document_status"], "uploaded")
        post_application_capture.validate_receipt(receipt, job_tracking.REPO_ROOT)


if __name__ == "__main__":
    unittest.main()
