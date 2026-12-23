"""Synthetic tests for the shared authenticated-platform admission contract."""
from __future__ import annotations

import csv
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest

from ats_automation.search.catalog import (
    LEGACY_FIELDS, identity, load_catalog, revision, row, write_catalog,
)
from ats_automation.search.platform_access import PlatformAccess, matches_scope


class PlatformAccessTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.access = PlatformAccess(self.root)
        self.path = self.access.catalog_path
        self.linkedin = self.platform()
        self.publish([self.linkedin], ("linkedin",))

    def platform(self, **overrides):
        values = dict(
            enabled="true", approval="approved",
            mcp_platform="linkedin.com", auth_mode="preferred",
            search_scopes=json.dumps({"https://www.linkedin.com": ["/jobs"]}),
            login_scopes=json.dumps({"https://www.linkedin.com": ["/login", "/jobs"]}),
            sso_scopes=json.dumps({"https://accounts.google.com": ["/o/oauth2"]}),
            auth_operations=json.dumps(["list_accounts", "connect_account", "login_redirect",
                "open_session", "session_navigate", "session_status",
                "list_sessions", "close_session"]),
        )
        values.update(overrides)
        return row("linkedin", "LinkedIn", "https://www.linkedin.com/jobs", "linkedin", **values)

    def publish(self, rows, approved=()):
        write_catalog(self.path, rows, revision(self.path), approve_ids=approved)

    def authorize(self, *args, **kwargs):
        return self.access.authorize(*args, **kwargs)

    def test_exact_platform_and_operation_scope(self):
        decision = self.authorize("linkedin", "list_accounts")
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.mcp_platform, "linkedin.com")
        self.assertEqual(decision.platform_id, "linkedin")
        self.assertTrue(self.authorize("linkedin.com", "open_session",
                                       "https://www.linkedin.com/jobs/search?q=engineer").allowed)
        for platform in ("", "*", "linkedin,indeed", "LINKEDIN", "other", None, ["linkedin"]):
            self.assertFalse(self.authorize(platform, "list_accounts").allowed)
        self.assertFalse(self.authorize("linkedin", "session_screenshot").allowed)
        self.assertFalse(self.authorize("linkedin", "open_session").allowed)

    def test_search_scope_rejects_host_and_path_confusion(self):
        rejected = (
            "https://www.linkedin.com.evil.example/jobs",
            "https://www.linkedin.com@evil.example/jobs",
            "https://evil.example@www.linkedin.com/jobs",
            "http://www.linkedin.com/jobs",
            "https://www.linkedin.com:444/jobs",
            "https://linkedin.com.evil.example/jobs",
            "https://otherlinkedin.com/jobs",
            "https://www.linkedin.co.uk/jobs",
            "https://www.linkedin.com./jobs",
            "https://www.linkedin.com/jobs-other",
            "https://www.linkedin.com/jobs/../messages",
            "https://www.linkedin.com/jobs/%2e%2e/messages",
            "https://www.linkedin.com/jobs/%252e%252e",
            "https://www.linkedin.com/jobs/%2fmessages",
            "https://www.linkedin.com/jobs/%00",
            "https://www.linkedin.com/jobs/\\messages",
            "https://127.0.0.1/jobs",
            "https://0x7f.0x0.0x0.0x1/jobs",
        )
        for url in rejected:
            with self.subTest(url=url):
                self.assertFalse(self.authorize("linkedin", "session_navigate", url).allowed)
        self.assertTrue(matches_scope("https://www.linkedin.com/jobs/view/42",
                                      {"https://www.linkedin.com": ("/jobs",)}))

    def test_derived_subdomain_inherits_only_parent_paths_and_operations(self):
        for host in ("linkedin.com", "fr.linkedin.com", "jobs.fr.linkedin.com"):
            self.assertTrue(self.authorize("linkedin", "session_navigate",
                                           f"https://{host}/jobs/view/1").allowed)
            self.assertFalse(self.authorize("linkedin", "session_navigate",
                                            f"https://{host}/login").allowed)
            self.assertTrue(self.authorize("linkedin", "connect_account",
                                           f"https://{host}/login").allowed)
        self.assertFalse(self.authorize("linkedin", "login_redirect",
                                        "https://nested.accounts.google.com/o/oauth2/start").allowed)

    def test_indeed_fr_derived_host_but_not_sibling_country_domain(self):
        board = row("indeed", "Indeed", "https://www.indeed.com/jobs", "indeed",
                    enabled="true", approval="approved", mcp_platform="indeed.com",
                    auth_mode="preferred",
                    search_scopes='{"https://www.indeed.com":["/jobs","/viewjob"]}',
                    login_scopes='{"https://secure.indeed.com":["/auth"]}',
                    sso_scopes="{}", auth_operations='["open_session","connect_account"]')
        self.publish([board], ("indeed",))
        self.assertTrue(self.authorize("indeed", "open_session",
                                       "https://fr.indeed.com/jobs?q=engineer").allowed)
        self.assertTrue(self.authorize("indeed", "open_session",
                                       "https://uk.indeed.com/viewjob?jk=abc").allowed)
        self.assertFalse(self.authorize("indeed", "open_session",
                                        "https://www.indeed.co.uk/jobs").allowed)
        self.assertFalse(self.authorize("indeed", "open_session",
                                        "https://www.indeed.fr/jobs").allowed)
        self.assertFalse(self.authorize("indeed", "connect_account",
                                        "https://secure.indeed.co.uk/auth").allowed)

    def test_external_exact_scope_and_public_suffix_do_not_expand(self):
        data = dict(self.linkedin, search_scopes='{"https://www.linkedin.com":["/jobs"],'
                                                  '"https://external.example":["/details"]}')
        self.publish([data], ("linkedin",))
        self.assertTrue(self.authorize("linkedin", "open_session",
                                       "https://external.example/details/1").allowed)
        for url in ("https://sub.external.example/details/1",
                    "https://fr.linkedin.com/details/1"):
            self.assertFalse(self.authorize("linkedin", "open_session", url).allowed)
        data = dict(self.linkedin, mcp_platform="co.uk",
                    search_scopes='{"https://owner.co.uk":["/jobs"]}')
        self.publish([data], ("linkedin",))
        self.assertTrue(self.authorize("linkedin", "open_session",
                                       "https://owner.co.uk/jobs").allowed)
        self.assertFalse(self.authorize("linkedin", "open_session",
                                        "https://another.co.uk/jobs").allowed)

    def test_login_sso_scopes_are_separate(self):
        self.assertTrue(self.authorize("linkedin", "connect_account",
                                       "https://www.linkedin.com/login",
                                       extra_origins=("https://accounts.google.com",)).allowed)
        self.assertTrue(self.authorize("linkedin", "login_redirect",
                                       "https://accounts.google.com/o/oauth2/start").allowed)
        self.assertFalse(self.authorize("linkedin", "connect_account",
                                        "https://accounts.google.com/o/oauth2/start").allowed)
        self.assertFalse(self.authorize("linkedin", "connect_account",
                                        "https://www.linkedin.com/login",
                                        extra_origins=("https://google.com",)).allowed)
        self.assertFalse(self.authorize("linkedin", "session_navigate",
                                        "https://accounts.google.com/o/oauth2/start").allowed)

    def test_login_url_resolves_unique_approved_platform(self):
        target = "https://www.linkedin.com/login"
        decision = self.access.authorize_url("connect_account", target,
                                             extra_origins=("https://accounts.google.com",))
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.platform_id, "linkedin")
        self.assertEqual(decision.mcp_platform, "linkedin.com")
        self.assertFalse(self.access.authorize_url("open_session", target).allowed)
        self.assertFalse(self.access.authorize_url("connect_account",
                                                  "https://example.com/login").allowed)
        self.assertFalse(self.access.authorize_url("connect_account", target,
                                                  extra_origins=("https://google.com",)).allowed)
        self.assertEqual(self.access.authorize_url("connect_account", target,
                                                   expected_revision="stale").reason,
                         "stale_catalog_revision")

    def test_shared_login_url_does_not_resolve_ambiguous_platform(self):
        second = row("indeed", "Indeed", "https://www.indeed.com/jobs", "indeed",
                     **{field: value for field, value in self.linkedin.items() if field not in LEGACY_FIELDS},
                     enabled="true", approval="approved")
        second["mcp_platform"] = "indeed.com"
        self.publish([self.linkedin, second], ("linkedin", "indeed"))
        self.assertEqual(self.access.authorize_url("connect_account",
                                                   "https://www.linkedin.com/login").reason,
                         "unknown_or_ambiguous_platform")

    def test_ledger_binds_authorization_fields_and_revision(self):
        decision = self.authorize("linkedin", "list_accounts")
        changed = dict(self.linkedin, login_scopes='{"https://example.com":["/"]}')
        self.publish([changed])  # New scope requires explicit approval.
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)
        self.publish([changed], ("linkedin",))
        self.assertTrue(self.authorize("linkedin", "list_accounts").allowed)
        self.assertFalse(self.authorize("linkedin", "list_accounts",
                                        expected_revision=decision.revision).allowed)
        self.path.write_bytes(self.path.read_bytes().replace(b"example.com", b"elsewhere.com"))
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)

    def test_revocation_and_fake_catalog_are_denied(self):
        self.assertFalse(self.authorize("linkedin", "list_accounts",
                                        catalog_path=self.root / "other.csv").allowed)
        self.publish([dict(self.linkedin, enabled="false")], ("linkedin",))
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)
        self.publish([dict(self.linkedin, approval="disabled", enabled="false")])
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)

    def test_legacy_rows_preserve_public_search_but_deny_auth(self):
        legacy = {key: self.linkedin[key] for key in LEGACY_FIELDS}
        with self.path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, LEGACY_FIELDS)
            writer.writeheader()
            writer.writerow(legacy)
        ledger = {"linkedin": {"identity": identity(legacy), "approved_at": "2026-01-01T00:00:00Z"}}
        self.path.with_suffix(".approvals.json").write_text(json.dumps(ledger), encoding="utf-8")
        rows = load_catalog(self.path)
        self.assertEqual(rows[0]["approval"], "approved")
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)
        self.publish(rows)
        self.assertEqual(load_catalog(self.path)[0]["approval"], "approved")
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)

    def test_malformed_snapshot_fails_closed(self):
        lock = self.path.with_suffix(".csv.lock")
        lock.touch()
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)
        lock.unlink()
        ledger = self.path.with_suffix(".approvals.json")
        ledger.write_text("[]", encoding="utf-8")
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)

    def test_duplicate_platform_mapping_and_malformed_scope(self):
        second = row("other", "Other", "https://other.example/jobs", "company_site",
                     **{field: value for field, value in self.linkedin.items() if field not in LEGACY_FIELDS},
                     enabled="true", approval="approved")
        self.publish([self.linkedin, second], ("linkedin", "other"))
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)
        self.publish([dict(self.linkedin,
                           search_scopes='{"https://www.linkedin.com":["/jobs"],'
                                         '"https://www.linkedin.com":["/"]}')], ("linkedin",))
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)

    def test_unsupported_tenant_provider_fails_closed(self):
        data = self.platform(
            tenant="example/tenant-a",
            search_scopes='{"https://example.workdayjobs.com":["/tenant-a"]}',
            login_scopes='{"https://example.workdayjobs.com":["/tenant-a/login"]}',
        )
        self.publish([data], ("linkedin",))
        self.assertEqual(self.authorize("linkedin", "open_session",
                                        "https://example.workdayjobs.com/tenant-a/jobs/1").reason,
                         "tenant_mapping_unsupported")
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)
        changed = dict(data, search_scopes='{"https://example.workdayjobs.com":["/tenant-b"]}')
        self.publish([changed], ("linkedin",))
        self.assertEqual(self.authorize("linkedin", "open_session",
                                        "https://example.workdayjobs.com/tenant-b/jobs/1").reason,
                         "tenant_mapping_unsupported")

    def test_workday_rejects_an_approved_but_cross_tenant_scope(self):
        workday = row("workday", "Workday", "https://example.myworkdayjobs.com/tenant-a", "workday",
                      enabled="true", approval="approved", tenant="example.myworkdayjobs.com/tenant-a",
                      mcp_platform="example.myworkdayjobs.com", auth_mode="required",
                      search_scopes='{"https://example.myworkdayjobs.com":["/en-US/tenant-a"]}',
                      login_scopes='{"https://example.myworkdayjobs.com":["/tenant-a/login"]}',
                      sso_scopes="{}", auth_operations='["list_accounts","open_session"]')
        self.publish([workday], ("workday",))
        self.assertTrue(self.authorize("workday", "open_session",
                                       "https://example.myworkdayjobs.com/en-US/tenant-a/job/1").allowed)
        self.assertFalse(self.authorize("workday", "open_session",
                                        "https://other.example.myworkdayjobs.com/en-US/tenant-a/job/1").allowed)
        changed = dict(workday, login_scopes='{"https://another.myworkdayjobs.com":["/tenant-a"]}')
        self.publish([changed], ("workday",))
        self.assertFalse(self.authorize("workday", "list_accounts").allowed)

    def test_proposal_preserves_public_source_approval(self):
        from ats_automation.search.cli import main as search_main
        from ats_automation.search.platform_access import main

        policy = {
            "mcp_platform": "linkedin.com",
            "auth_mode": "required",
            "search_scopes": {"https://www.linkedin.com": ["/jobs"]},
            "login_scopes": {"https://www.linkedin.com": ["/login"]},
            "sso_scopes": {},
            "auth_operations": ["list_accounts", "open_session", "connect_account"],
        }
        policy_file = self.root / "proposal.json"
        policy_file.write_text(json.dumps(policy), encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--root", str(self.root), "linkedin", "propose-auth",
                                   "--policy", str(policy_file)]), 0)
        data = load_catalog(self.path)[0]
        self.assertEqual((data["approval"], data["enabled"]), ("approved", "true"))
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(search_main(["--root", str(self.root), "approve", "boards", "linkedin"]), 0)
        self.assertTrue(self.authorize("linkedin", "list_accounts").allowed)

    def test_status_is_current_scoped_lifecycle_not_content(self):
        target = "https://www.linkedin.com/jobs/view/42"
        self.assertTrue(self.authorize("linkedin", "session_status", target).allowed)
        for operation in ("session_read_page", "session_health", "session_screenshot", "session_search"):
            self.assertFalse(self.authorize("linkedin", operation, target).allowed)
        self.assertFalse(self.authorize("linkedin", "session_status").allowed)
        self.assertFalse(self.authorize("linkedin", "session_status",
                                        "https://www.linkedin.com/login").allowed)

    def test_migration_preserves_public_approval_without_activating_auth(self):
        from ats_automation.search.platform_access import migrate_status_policy

        retired = dict(self.linkedin,
                       auth_operations='["list_accounts","open_session","session_read_page","session_health"]')
        # A proposed CSV can retain public search eligibility without an
        # authentication approval fingerprint.
        self.publish([retired])
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)
        self.assertEqual(migrate_status_policy(self.root), 1)
        migrated = load_catalog(self.path)[0]
        self.assertEqual((migrated["approval"], migrated["enabled"]), ("approved", "true"))
        self.assertEqual(json.loads(migrated["auth_operations"]),
                         ["list_accounts", "open_session", "session_status"])
        self.assertFalse(self.authorize("linkedin", "session_status",
                                        "https://www.linkedin.com/jobs").allowed)
        self.assertEqual(migrate_status_policy(self.root), 0)

    def test_migration_invalidates_changed_auth_fingerprint_and_deduplicates_rename(self):
        from ats_automation.search.platform_access import migrate_status_policy

        retired = dict(self.linkedin,
                       auth_operations='["list_accounts","session_read_page","session_status"]')
        self.publish([retired], ("linkedin",))
        self.assertEqual(migrate_status_policy(self.root), 1)
        migrated = load_catalog(self.path)[0]
        self.assertEqual(json.loads(migrated["auth_operations"]), ["list_accounts", "session_status"])
        self.assertEqual(migrated["approval"], "approved")
        # A changed operation must not receive implicit auth approval.
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)
        self.assertEqual(migrate_status_policy(self.root), 0)
        malformed = dict(migrated, auth_operations='["list_accounts","list_accounts"]')
        self.publish([malformed])
        before = self.path.read_bytes()
        with self.assertRaises(ValueError):
            migrate_status_policy(self.root)
        self.assertEqual(self.path.read_bytes(), before)

    def test_migration_does_not_edit_legacy_catalog(self):
        from ats_automation.search.platform_access import migrate_status_policy

        legacy = {key: self.linkedin[key] for key in LEGACY_FIELDS}
        with self.path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, LEGACY_FIELDS)
            writer.writeheader()
            writer.writerow(legacy)
        ledger = {"linkedin": {"identity": identity(legacy), "approved_at": "2026-01-01T00:00:00Z"}}
        self.path.with_suffix(".approvals.json").write_text(json.dumps(ledger), encoding="utf-8")
        before = self.path.read_bytes()
        self.assertEqual(migrate_status_policy(self.root), 0)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(load_catalog(self.path)[0]["approval"], "approved")

    def test_removed_approval_does_not_restore_on_reinsert(self):
        self.publish([])
        self.publish([self.linkedin])
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)

    def test_cli_inspection_returns_only_safe_decision(self):
        from ats_automation.search.platform_access import main

        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root), "linkedin", "open_session", "--url",
                         "https://www.linkedin.com/jobs?private=synthetic"])
        self.assertEqual(code, 0)
        self.assertNotIn("synthetic", output.getvalue())
        self.assertTrue(json.loads(output.getvalue())["allowed"])
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root), "not-approved", "list_accounts"])
        self.assertEqual(code, 1)
        self.assertNotIn("not-approved", output.getvalue())

    def test_ledger_cannot_replay_prior_csv(self):
        old = self.path.read_bytes()
        self.publish([dict(self.linkedin, enabled="false")], ("linkedin",))
        self.path.write_bytes(old)
        self.assertFalse(self.authorize("linkedin", "list_accounts").allowed)


if __name__ == "__main__":
    unittest.main()
