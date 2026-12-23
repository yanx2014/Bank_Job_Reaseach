---
name: search-tracked-companies
description: Search explicitly approved tracked company career sites asynchronously by priority, count, names, or all, and resume a prior company search run.
---
# Search tracked companies
Read AGENTS.md and docs/JOB_SEARCH_RUNBOOK.md in the canonical project. Run `python -m ats_automation.search.cli tracked --count 100`, pass names or `--all` for explicitly requested scope; use `--background` for a durable run ID. Approve AI proposals only after user approval. Report outcomes and trace/manifest links; use status/resume for partial runs. The shared engine invokes the analyst and mandatory hook.

Use Markdown reports, actual execution logs and structured manifests as evidence; do not generate visual proof artifacts.


When an approved source requires authentication, invoke the platform-authentication-agent contract and the conditional authentication skills in AGENTS.md. Require the authenticated-search client access contract and the current approved platform CSV. If unavailable, report partial coverage; never access the protected authentication storage directly.


The current MCP session tools provide navigation and lifecycle information only. Use independently authorized read-only browser observations and verified source receipts for complete job content, filter evidence and result coverage. Keep MCP-only search results partial and screenshots disabled.
