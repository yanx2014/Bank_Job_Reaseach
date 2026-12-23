---
name: open-authenticated-session
description: Open an authorized existing-account Playwright session for read-only job search using the account MCP service.
---

# Open authenticated session

Read AGENTS.md, docs/AUTHENTICATED_SEARCH_RUNBOOK.md and the platform-authentication-agent contract. Validate the desired platform and exact search URL against the canonical CSV, require a verified project client connection and trusted authorization hooks, and use only a scoped account alias from list_accounts. Verify the account binding, approved final destination and session ownership before returning an opaque session reference. Establish logged-in identity only with independent authorized evidence. On expiry or challenge, stop and invoke the connection workflow as appropriate. Never transfer browser cookies, storage state or keys into the search process. Use bounded retries and sanitized status evidence.


Verify the current MCP tool contract and use session_status for lifecycle only. An open browser or successful navigation does not establish authenticated account identity. Keep screenshot capture disabled.
