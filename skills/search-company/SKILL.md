---
name: search-company
description: Find matching jobs on one to three named companies' official career websites using the project's read-only search engine.
---
# Search company
Work in the canonical AI_Application project. Read AGENTS.md and docs/JOB_SEARCH_RUNBOOK.md. Resolve the requested company to a verified official career URL and ATS tenant if needed. No automatic catalog enrollment. Use `python -m ats_automation.search.cli company <verified-url> [<url> ...]` with the project's Python environment. For name-only requests, determine the official site first; never guess an employer URL. Monitor the run and report its artifact paths and incomplete coverage. Use the shared analyst contract in skills/search-common/references/job-offer-analyst.md and the deterministic hook through the engine.

Use Markdown reports, actual execution logs and structured manifests as evidence; do not generate visual proof artifacts.


When an approved source requires authentication, invoke the platform-authentication-agent contract and the conditional authentication skills in AGENTS.md. Require the authenticated-search client access contract and the current approved platform CSV. If unavailable, report partial coverage; never access the protected authentication storage directly.


The current MCP session tools provide navigation and lifecycle information only. Use independently authorized read-only browser observations and verified source receipts for complete job content, filter evidence and result coverage. Keep MCP-only search results partial and screenshots disabled.
