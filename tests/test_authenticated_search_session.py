"""Synthetic existing-account search observations; no external server used."""
from __future__ import annotations

import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from ats_automation.search.account_mcp_client import AccountMcpError
from ats_automation.search.adapters.authenticated_search_session import observe_search_target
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
        self.client.open_session = AsyncMock(return_value={"session_id": "s", "authentication_verified": False,
                                                            "coverage": "partial"})
        self.client.session_read_page = AsyncMock(return_value={"status": "ok", "destination_verified": True,
                                                                 "truncated": False})
        self.client.session_navigate = AsyncMock()
        self.client.close_session = AsyncMock()
        self.receipts = Mock()
        self.receipts.discover.return_value = DiscoveryResult()

    async def test_unambiguous_inventory_reused_and_closed(self):
        result = await observe_search_target(self.client, self.access, self.target, self.receipts)
        self.client.open_session.assert_awaited_once()
        self.client.close_session.assert_awaited_once_with("s")
        self.assertEqual(result["status"], "partial")
        self.assertTrue(result["destination_verified"])
        self.assertFalse(result["authentication_verified"])
        self.assertEqual(result["listings"], 0)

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

    async def test_failure_after_open_still_closes(self):
        self.client.session_read_page.side_effect = AccountMcpError("session_unavailable")
        result = await observe_search_target(self.client, self.access, self.target, self.receipts)
        self.client.close_session.assert_awaited_once_with("s")
        self.assertEqual(result["status"], "blocked")

    async def test_cleanup_failure_is_reported(self):
        self.client.close_session.side_effect = AccountMcpError("session_cleanup_unverified")
        result = await observe_search_target(self.client, self.access, self.target, self.receipts)
        self.assertEqual(result["cleanup"], "unverified")


if __name__ == "__main__":
    unittest.main()