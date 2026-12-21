import sqlite3
from contextlib import closing
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ats_automation.database import WorkflowDatabase
from scripts.private_backup import allowed, backup, restore
from scripts.project_health import documentation_links, verify_release


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.runtime = self.root / "runtime"
        self.db = self.runtime / "ats_automation.db"
        WorkflowDatabase(self.db).initialize()
        with closing(sqlite3.connect(self.db)) as connection, connection:
            connection.execute(
                "INSERT INTO campaign_authorizations "
                "(authorization_id,label,status,allowed_actions_json,allowed_countries_json,"
                "allowed_platforms_json,created_at,expires_at) VALUES (?,?,?,?,?,?,?,?)",
                ("test", "synthetic", "active", "[]", "[]", "[]", "2026-01-01", "2027-01-01"),
            )
            connection.execute(
                "INSERT INTO jobs (job_key,source,employer,title,country,state,created_at,updated_at) "
                "VALUES ('synthetic','fixture','Example','Engineer','FR','eligible','2026','2026')"
            )
            connection.execute(
                "INSERT INTO ats_accounts (account_key,ats_platform,exact_origin,employer,"
                "account_identifier_hint,credential_alias,state,verification_channel,updated_at) "
                "VALUES ('synthetic','workday','https://example.invalid','Example','hint','alias','active','outlook','2026')"
            )
            for status in ("pending", "approved", "consumed"):
                connection.execute(
                    "INSERT INTO approvals (approval_id,job_key,action,status,created_at,expires_at) "
                    "VALUES (?,?,?,?,?,?)", (status,'synthetic','submit',status,'2026','2027')
                )
                connection.execute(
                    "INSERT INTO auth_action_approvals (approval_id,job_key,account_key,exact_origin,"
                    "action,status,created_at,expires_at) VALUES (?,?,?,?,?,?,?,?)",
                    (status,'synthetic','synthetic','https://example.invalid','create',status,'2026','2027')
                )
        private = self.runtime / "private"
        private.mkdir()
        (private / "mailbox_sync.json").write_text('{"synthetic": true}', encoding="utf-8")
        (private / "excluded-session.json").write_text("synthetic-secret", encoding="utf-8")
        self.output = self.root / "snapshot.aib"
        self.password = "synthetic-test-password"

    def test_roundtrip_excludes_unapproved_files_and_revokes_campaign(self):
        result = backup(self.runtime, self.output, "test-release", self.password)
        self.assertEqual(result["file_count"], 2)
        self.assertNotIn(b"synthetic", self.output.read_bytes())
        destination = self.root / "recovery"
        restored = restore(self.output, destination, self.password)
        self.assertEqual(restored["status"], "RECONCILIATION_REQUIRED")
        self.assertFalse((destination / "ats_automation.db").exists())
        quarantine = destination / "quarantine"
        self.assertTrue((destination / "RECOVERY_REQUIRED.json").is_file())
        self.assertEqual((quarantine / "private/mailbox_sync.json").read_text(), '{"synthetic": true}')
        self.assertFalse((quarantine / "private/excluded-session.json").exists())
        with closing(sqlite3.connect(quarantine / self.db.name)) as connection:
            self.assertEqual(connection.execute("SELECT status FROM campaign_authorizations").fetchone()[0], "revoked")
            for table in ("approvals", "auth_action_approvals"):
                self.assertEqual(dict(connection.execute(f"SELECT approval_id,status FROM {table}")),
                                 {"pending": "expired", "approved": "expired", "consumed": "consumed"})
        with closing(sqlite3.connect(self.db)) as connection, connection:
            self.assertEqual(connection.execute("SELECT status FROM campaign_authorizations").fetchone()[0], "active")

    def test_wrong_password_tampering_and_existing_destination(self):
        backup(self.runtime, self.output, "test-release", self.password)
        destination = self.root / "recovery"
        with self.assertRaises(ValueError):
            restore(self.output, destination, "wrong")
        self.assertFalse(destination.exists())
        with self.assertRaises(ValueError):
            restore(self.output, self.runtime, self.password)
        with self.assertRaises(ValueError):
            backup(self.runtime, self.output, "test-release", self.password)
        data = bytearray(self.output.read_bytes())
        data[-8] ^= 1
        self.output.write_bytes(data)
        with self.assertRaises(ValueError):
            restore(self.output, destination, self.password)
        self.assertFalse(destination.exists())

    def test_unsupported_schema_and_missing_database(self):
        with closing(sqlite3.connect(self.db)) as connection, connection:
            connection.execute("UPDATE schema_metadata SET schema_version=999")
        with self.assertRaises(ValueError):
            backup(self.runtime, self.output, "test-release", self.password)
        self.assertFalse(self.output.exists())
        with self.assertRaises(ValueError):
            backup(self.root / "missing", self.output, "test-release", self.password)

    def test_wal_snapshot_recovers_committed_data(self):
        with closing(sqlite3.connect(self.db)) as connection:
            connection.execute("PRAGMA journal_mode=WAL")
            with connection:
                connection.execute("UPDATE campaign_authorizations SET label='wal committed'")
            backup(self.runtime, self.output, "test-release", self.password)
            destination = self.root / "recovery"
            restore(self.output, destination, self.password)
        with closing(sqlite3.connect(destination / "quarantine" / self.db.name)) as recovered:
            self.assertEqual(recovered.execute("SELECT label,status FROM campaign_authorizations").fetchone(),
                             ("wal committed", "revoked"))

    def test_search_and_plan_history_backup_excludes_media(self):
        from ats_automation.search.store import SearchStore

        search = self.runtime / "private/search"
        plan = self.runtime / "private/plan_history/2026-12-20-test-plan-123"
        visual = self.runtime / "private/verification/visual/test-run/screenshots"
        search.mkdir(parents=True)
        plan.mkdir(parents=True)
        visual.mkdir(parents=True)
        store = SearchStore(search / "search.sqlite3")
        run = store.create_run({"source": "fixture"}, [{"id": "fixture"}])
        (search / "tracked_companies.csv").write_text("id\nfixture\n", encoding="utf-8")
        (search / "tracked_companies.approvals.json").write_text("{}", encoding="utf-8")
        (search / "approved_job_boards.approvals.json").write_text("{}", encoding="utf-8")
        (search / "browser_selectors.json").write_text("{}", encoding="utf-8")
        with closing(sqlite3.connect(search / "search.sqlite3")) as connection, connection:
            connection.execute("INSERT INTO run_leases VALUES (?, ?, ?)", (run, "fixture", "2030-01-01"))
        (plan / "approval.json").write_text('{"fixture":true}', encoding="utf-8")
        (plan / "visual-evidence-test-run.json").write_text("{}", encoding="utf-8")
        (visual / "proof.png").write_bytes(b"not-backed-up")
        backup(self.runtime, self.output, "test-ref", self.password)
        destination = self.root / "search-recovery"
        restore(self.output, destination, self.password)
        recovered = destination / "quarantine"
        with closing(sqlite3.connect(recovered / "private/search/search.sqlite3")) as connection:
            self.assertEqual(connection.execute("SELECT id FROM runs").fetchone()[0], run)
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM run_leases").fetchone()[0], 0)
        self.assertTrue((recovered / "private/search/tracked_companies.csv").is_file())
        for name in ("tracked_companies.approvals.json", "approved_job_boards.approvals.json", "browser_selectors.json"):
            self.assertTrue((recovered / "private/search" / name).is_file())
        self.assertTrue((recovered / "private/plan_history/2026-12-20-test-plan-123/approval.json").is_file())
        self.assertTrue((recovered / "private/plan_history/2026-12-20-test-plan-123/visual-evidence-test-run.json").is_file())
        self.assertFalse((recovered / "private/verification").exists())

    def test_invalid_archive_paths(self):
        for name in ("../escape.json", "private/capture_outbox/receipt-x\\..\\escape.json",
                     "private/capture_outbox/receipt-x:ads.json", "private/browser-profile/cookies.json"):
            self.assertFalse(allowed(name))
        self.assertTrue(allowed("private/capture_outbox/receipt-abc123.json"))

    def test_documentation_links(self):
        documentation_links()

    def test_release_mismatch_and_dirty_checkout(self):
        with patch("scripts.project_health.git", side_effect=["expected", "different"]):
            with self.assertRaises(ValueError):
                verify_release("v-test")
        with patch("scripts.project_health.git", side_effect=["same", "same", " M README.md"]):
            with self.assertRaises(ValueError):
                verify_release("v-test")
        with patch("scripts.project_health.git", side_effect=["same", "same", ""]):
            self.assertEqual(verify_release("v-test"), "same")


if __name__ == "__main__":
    unittest.main()
