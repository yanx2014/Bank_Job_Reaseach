"""Synthetic bounded account observation entry point; no real authentication."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ats_automation.search.catalog import row, revision, write_catalog
from ats_automation.search.live_account_search import observe_configured_target, configured_paths


class LiveAccountSearchTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        path = self.root / "runtime/private/search/approved_job_boards.csv"
        approved = row("linkedin", "LinkedIn", "https://www.linkedin.com/jobs/", "linkedin",
                       enabled="true", approval="approved")
        write_catalog(path, [approved], revision(path), approve_ids=("linkedin",))
        config = self.root / "recherche_emploi/config/job_search_keywords.json"
        config.parent.mkdir(parents=True)
        config.write_text(json.dumps({"priority_roles": ["Software Engineer"],
                                      "scope": {"maximum_posting_age_days": 30}}))

    async def test_unapproved_auth_never_starts_account_transport(self):
        with patch("ats_automation.search.live_account_search.account_mcp_stdio") as transport:
            result = await observe_configured_target(self.root, "linkedin", "US")
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["reason"], "authentication_not_approved")
        transport.assert_not_called()

    async def test_unknown_target_never_starts_account_transport(self):
        with patch("ats_automation.search.live_account_search.account_mcp_stdio") as transport:
            result = await observe_configured_target(self.root, "linkedin", "US", "bogus")
        self.assertEqual(result["reason"], "approved_search_target_not_found")
        transport.assert_not_called()

    def test_reviewed_launch_configuration_and_rejections(self):
        runtime = Path(sys.executable)
        # Avoid writing outside the isolated fixture by using a nested root.
        root = self.root / "project"
        root.mkdir()
        config_dir = root / ".codex"
        config_dir.mkdir()
        project_python = root / ".venv" / ("Scripts/python.exe" if runtime.suffix == ".exe" else "bin/python")
        project_python.parent.mkdir(parents=True)
        project_python.touch()
        server = self.root / "AI_Application_MCP_Servers/accounts_connection/server.py"
        server.parent.mkdir(parents=True)
        server.touch()
        config = config_dir / "config.toml"
        def write(executable=runtime, script=server, enabled=True):
            args = ["-m", "ats_automation.search.account_mcp_facade", "--root", str(root),
                    "--executable", str(executable), "--server-script", str(script)]
            config.write_text('[mcp_servers.application_accounts]\ncommand = ' + json.dumps(str(project_python))
                              + '\nargs = ' + json.dumps(args) + '\nenabled = ' + str(enabled).lower() + '\n')
        write()
        self.assertEqual(configured_paths(root), (runtime, server))
        write(enabled=False)
        with self.assertRaises(ValueError):
            configured_paths(root)
        write(executable=project_python)
        with self.assertRaises(ValueError):
            configured_paths(root)
        write(script=project_python)
        with self.assertRaises(ValueError):
            configured_paths(root)

    def test_config_rejects_arbitrary_command_arguments(self):
        directory = self.root / ".codex"
        directory.mkdir()
        (directory / "config.toml").write_text('[mcp_servers.application_accounts]\nargs = ["bad"]\n')
        with self.assertRaises(ValueError):
            configured_paths(self.root)


if __name__ == "__main__":
    unittest.main()