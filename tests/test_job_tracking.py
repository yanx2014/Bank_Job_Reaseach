from __future__ import annotations

import csv
import json
import re
import tempfile
import unittest
from pathlib import Path

from scripts import job_tracking


class JobTrackingContractTests(unittest.TestCase):
    def test_empty_repository_templates_validate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "config").mkdir(parents=True)
            contract = json.loads(job_tracking.CONTRACT_PATH.read_text(encoding="utf-8"))
            (root / "config/job_tracking_contract.json").write_text(
                json.dumps(contract), encoding="utf-8"
            )
            for spec in contract["files"].values():
                path = root / spec["path"]
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("w", newline="", encoding="utf-8") as handle:
                    csv.writer(handle, lineterminator="\n").writerow(spec["headers"])
            counts = job_tracking.validate_all(root)
        self.assertEqual(
            counts,
            {
                "application_documents": 0,
                "application_events": 0,
                "applications": 0,
                "job_offers": 0,
                "offer_evaluations": 0,
                "search_runs": 0,
            },
        )

    def test_tracking_parameters_do_not_change_dedup_key(self) -> None:
        common = {
            "identity_basis": "canonical_url",
            "source_platform": "linkedin",
            "source_job_id": "",
            "ats_requisition_id": "",
            "company_domain": "",
            "legal_entity": "",
            "job_title": "",
            "location_country": "",
            "location_city": "",
        }
        first = job_tracking.make_dedup_key(
            canonical_job_url="https://example.com/jobs/123?utm_source=LinkedIn", **common
        )
        second = job_tracking.make_dedup_key(
            canonical_job_url="https://example.com/jobs/123", **common
        )
        self.assertEqual(first, second)

    def test_low_linkedin_fit_must_be_skipped(self) -> None:
        row = {
            "linkedin_fit_level": "low",
            "decision": "apply",
            "rejection_reason_code": "",
            "company_size_gate": "pass",
        }
        with self.assertRaisesRegex(job_tracking.TrackingError, "low fit must be skipped"):
            job_tracking.validate_evaluations([row])

    def test_submission_unknown_is_fail_closed(self) -> None:
        row = {
            "is_applied": "false",
            "retry_allowed": "true",
            "submission_confirmation_status": "unknown",
            "application_status": "SUBMISSION_UNKNOWN",
            "submitted_at": "",
            "blocker_type": "ambiguous_state",
        }
        with self.assertRaisesRegex(job_tracking.TrackingError, "ambiguous submission"):
            job_tracking.validate_applications([row])

    def test_confirmed_submission_is_the_only_applied_state(self) -> None:
        row = {
            "is_applied": "true",
            "retry_allowed": "false",
            "submission_confirmation_status": "confirmed",
            "application_status": "SUBMITTED",
            "submitted_at": "2026-10-07T10:00:00Z",
            "blocker_type": "none",
            "post_application_capture_status": "complete",
            "post_application_capture_at": "2026-10-07T10:00:01Z",
            "post_application_capture_version": "1.0.0",
        }
        job_tracking.validate_applications([row])

    def test_confirmed_submission_requires_post_application_capture(self) -> None:
        row = {
            "is_applied": "true",
            "retry_allowed": "false",
            "submission_confirmation_status": "confirmed",
            "application_status": "SUBMITTED",
            "submitted_at": "2026-10-07T10:00:00Z",
            "blocker_type": "none",
            "post_application_capture_status": "pending",
            "post_application_capture_at": "",
            "post_application_capture_version": "",
        }
        with self.assertRaisesRegex(job_tracking.TrackingError, "post-application capture"):
            job_tracking.validate_applications([row])

    def test_country_priority_is_fixed(self) -> None:
        row = {
            "target_market": "London",
            "market_priority": "1",
            "boundary_detected": "false",
            "run_status": "running",
        }
        with self.assertRaisesRegex(job_tracking.TrackingError, "must have priority 2"):
            job_tracking.validate_search_runs([row])

    def test_current_markets_and_company_size_review(self):
        for market, priority in (("United States", "1"), ("France", "2"), ("United Kingdom", "3")):
            job_tracking.validate_search_runs([{"target_market": market, "market_priority": priority,
                                                "boundary_detected": "false", "run_status": "running"}])
        row = {"policy_version": "10", "linkedin_fit_level": "high", "decision": "apply",
               "rejection_reason_code": "", "company_size_gate": "unknown"}
        with self.assertRaisesRegex(job_tracking.TrackingError, "confirmed company-size"):
            job_tracking.validate_evaluations([row])
        job_tracking.validate_evaluations([{**row, "decision": "review"}])

    def test_policy_11_requires_confirmed_experience_gate(self):
        row = {"policy_version": "11", "linkedin_fit_level": "high", "decision": "apply",
               "rejection_reason_code": "", "company_size_gate": "pass", "experience_gate": "review"}
        with self.assertRaisesRegex(job_tracking.TrackingError, "confirmed experience"):
            job_tracking.validate_evaluations([row])
        job_tracking.validate_evaluations([{**row, "decision": "review"}])
        job_tracking.validate_evaluations([{**row, "experience_gate": "pass"}])
        job_tracking.validate_evaluations([{**row, "policy_version": "10"}])

    def test_recruiter_send_requires_confirmed_application(self) -> None:
        actions = [{"action_status": "sent", "application_id": "app-1", "sent_at": "now"}]
        applications = {"app-1": {"is_applied": "false"}}
        with self.assertRaisesRegex(job_tracking.TrackingError, "confirmed application"):
            job_tracking.validate_recruiter_actions(actions, applications)

    def test_secret_like_value_is_rejected(self) -> None:
        contract = json.loads(job_tracking.CONTRACT_PATH.read_text(encoding="utf-8"))
        patterns = [
            re.compile(value) for value in contract["security"]["forbidden_value_patterns"]
        ]
        with self.assertRaisesRegex(job_tracking.TrackingError, "secret-like value"):
            job_tracking.scan_for_secrets(
                "applications", 2, {"safe_notes": "Bearer abcdefghijklmnop"}, patterns
            )

    def test_linkedin_policy_contains_the_approved_search_and_order(self) -> None:
        policy = (
            job_tracking.REPO_ROOT
            / "recherche_emploi"
            / "config"
            / "linkedin_search_criteria.yaml"
        ).read_text(encoding="utf-8")
        query = (
            "Forward Deployed Engineer OR Applied AI Engineer OR Software Engineer"
        )
        self.assertIn(f'common_query: "{query}"', policy)
        self.assertIn('value: "past_month"', policy)
        self.assertIn("linkedin_easy_apply:", policy)
        self.assertIn("linkedin_classic:", policy)
        positions = [
            policy.index('key: "United States"'),
            policy.index('key: "France"'),
            policy.index('key: "United Kingdom"'),
        ]
        self.assertEqual(positions, sorted(positions))

    def test_validated_english_invitation_template_is_preserved(self) -> None:
        policy = (
            job_tracking.REPO_ROOT
            / "recherche_emploi"
            / "config"
            / "linkedin_search_criteria.yaml"
        ).read_text(encoding="utf-8")
        self.assertIn(
            "After discovering your journey at [Company], I wanted to reach out.",
            policy,
        )

    def test_legacy_submitted_offer_remains_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            data.mkdir()
            path = data / "job_application_registry.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=[
                        "canonical_key", "source", "source_job_id", "company", "title",
                        "country", "application_status",
                    ],
                )
                writer.writeheader()
                writer.writerow(
                    {
                        "canonical_key": "linkedin:123",
                        "source": "LinkedIn",
                        "source_job_id": "123",
                        "company": "Example",
                        "title": "Analyst",
                        "country": "France",
                        "application_status": "submitted",
                    }
                )
            result = job_tracking.legacy_match(
                source_platform="linkedin",
                source_job_id="123",
                company_name="",
                job_title="",
                location_country="",
                root=root,
            )
        self.assertEqual(result, ("BLOCK_ALREADY_SUBMITTED", "linkedin:123"))


if __name__ == "__main__":
    unittest.main()
