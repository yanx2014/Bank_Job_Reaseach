"""Synthetic lifecycle observations; no external MCP server or storage used."""
from __future__ import annotations

import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from ats_automation.search.account_mcp_client import AccountMcpError
from ats_automation.search.adapters.authenticated_search_session import (
    AuthenticatedSearchSession, observe_search_target,
)
from ats_automation.search.adapters.base import DiscoveryResult


class AuthenticatedSearchSessionTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.target = {"id": "linkedin-123", "catalog_id": "linkedin", "provider": "linkedin",
                       "url": "https://www.linkedin.com/jobs/", "market": "US", "company": "LinkedIn"}
        self.access = Mock()
        self.access.authorize.return_value = SimpleNamespace(allowed=True, mcp_platform="linkedin.com",
                                                              revision="r1")
        self.client = Mock()
        self.client.list_accounts = AsyncMock(return_value={"count": 1, "accounts": [{"account_alias": "a"}]})
        self.client.open_session = AsyncMock(return_value={
            "status": "ok", "session_id": "s", "destination_verified": True,
            "authentication_verified": False, "coverage": "partial",
        })
        self.client.session_status = AsyncMock(return_value={
            "status": "ok", "session_id": "s", "platform": "linkedin.com",
            "closed": False, "closed_by": None, "lifecycle_verified": True,
            "authentication_verified": False, "coverage": "partial",
        })
        self.client.session_navigate = AsyncMock(return_value={
            "status": "ok", "session_id": "s", "destination_verified": True,
            "coverage": "partial",
        })
        self.client.close_session = AsyncMock()
        self.receipts = Mock()
        self.receipts.discover.return_value = DiscoveryResult()

    async def test_unambiguous_inventory_reused_and_closed(self):
        result = await observe_search_target(self.client, self.access, self.target, self.receipts)
        self.client.open_session.assert_awaited_once()
        self.client.session_status.assert_awaited_once_with("s")
        self.client.close_session.assert_awaited_once_with("s", reconciliation=True)
        self.assertEqual(result["status"], "partial")
        self.assertTrue(result["destination_verified"])
        self.assertTrue(result["lifecycle_verified"])
        self.assertFalse(result["authentication_verified"])
        self.assertEqual(result["reason"], "mcp_job_content_unavailable")
        self.assertEqual(result["listings"], 0)
        self.assertEqual(result["pages"], 0)
        self.assertEqual(result["job_evidence_source"], "unavailable")

    async def test_multiple_or_missing_accounts_do_not_trigger_login(self):
        for count, reason in [(0, "account_connection_required"), (2, "account_selection_required")]:
            self.client.list_accounts.return_value = {"count": count, "accounts": []}
            result = await observe_search_target(self.client, self.access, self.target, self.receipts)
            self.assertEqual(result["reason"], reason)
        self.client.open_session.assert_not_awaited()
        self.client.close_session.assert_not_awaited()

    async def test_complete_receipt_does_not_verify_authentication(self):
        self.receipts.discover.return_value = DiscoveryResult([{"title": "Engineer"}], True, "fixture", 1)
        result = await observe_search_target(self.client, self.access, self.target, self.receipts)
        self.assertEqual(result["status"], "partial")
        self.assertFalse(result["authentication_verified"])
        self.assertTrue(result["receipt_coverage_complete"])
        self.assertEqual(result["job_evidence_source"], "independent_source_receipt")
        self.assertEqual(result["pages"], 1)

    async def test_failure_after_open_still_closes(self):
        self.client.session_status.side_effect = AccountMcpError("session_unavailable")
        result = await observe_search_target(self.client, self.access, self.target, self.receipts)
        self.client.close_session.assert_awaited_once_with("s", reconciliation=True)
        self.assertEqual(result["status"], "blocked")

    async def test_cleanup_failure_is_reported(self):
        self.client.close_session.side_effect = AccountMcpError("session_cleanup_unverified")
        result = await observe_search_target(self.client, self.access, self.target, self.receipts)
        self.assertEqual(result["cleanup"], "unverified")

    async def test_verified_closed_session_is_not_closed_again(self):
        self.client.session_status.return_value.update(closed=True, closed_by="user")
        result = await observe_search_target(self.client, self.access, self.target, self.receipts)
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["reason"], "mcp_session_closed")
        self.client.close_session.assert_not_awaited()
        self.receipts.discover.assert_not_called()

    async def test_unverified_or_mismatched_status_still_closes_owned_handle(self):
        self.client.session_status.return_value.update(session_id="wrong")
        result = await observe_search_target(self.client, self.access, self.target, self.receipts)
        self.assertEqual(result["reason"], "mcp_session_lifecycle_unverified")
        self.assertFalse(result["destination_verified"])
        self.client.close_session.assert_awaited_once_with("s", reconciliation=True)
        self.receipts.discover.assert_not_called()

    async def test_status_cannot_replace_missing_open_destination_evidence(self):
        self.client.open_session.return_value["destination_verified"] = False
        self.client.session_status.return_value["destination_verified"] = True
        result = await observe_search_target(self.client, self.access, self.target, self.receipts)
        self.assertEqual(result["reason"], "mcp_destination_unverified")
        self.assertFalse(result["destination_verified"])
        self.client.session_status.assert_not_awaited()
        self.client.close_session.assert_awaited_once_with("s", reconciliation=True)

    async def test_new_destination_requires_navigation_evidence(self):
        session = AuthenticatedSearchSession(self.client, self.access, "linkedin", self.target["url"])
        await session.open()
        different = "https://www.linkedin.com/jobs/view/123"
        observation = await session.observe(different)
        self.client.session_navigate.assert_awaited_once_with("s", different)
        self.assertTrue(observation["destination_verified"])
        self.assertEqual(observation["destination_evidence"], "prior_open_or_navigation")
        self.assertFalse(observation["authentication_verified"])
        self.client.session_navigate.return_value["destination_verified"] = False
        with self.assertRaises(AccountMcpError):
            await session.observe("https://www.linkedin.com/jobs/view/999")
        self.assertFalse(session.destination_verified)
        await session.close()


if __name__ == "__main__":
    unittest.main()
