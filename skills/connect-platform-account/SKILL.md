---
name: connect-platform-account
description: Connect an existing account to an approved platform through the authorized account MCP service when authenticated search needs it.
---

# Connect platform account

Read AGENTS.md, docs/AUTHENTICATED_SEARCH_RUNBOOK.md and the platform-authentication-agent contract. Invoke check-platform-access for the exact login URL and operation. Require a verified project client connection and trusted MCP hooks before dispatch. Look up only the approved platform via scoped list_accounts, then connect a verified existing account if needed. The MCP service owns the Playwright browser and session storage. Hand off authentication or terms prompts to the user as required. Use the durable retry broker and stop after at most three total attempts, reconciling uncertain results first. Return a safe account alias or terminal reason. Account registration is outside this skill.


Verify the current MCP tool contract and use session_status for lifecycle only. An open browser or successful navigation does not establish authenticated account identity. Keep screenshot capture disabled.
