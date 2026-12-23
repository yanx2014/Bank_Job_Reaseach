---
name: manage-platform-sessions
description: Inspect and close scoped authenticated sessions belonging to the current authorized job-search worker.
---

# Manage platform sessions

Read AGENTS.md and docs/AUTHENTICATED_SEARCH_RUNBOOK.md. Require the verified project client connection and applicable hook trust. Use current CSV approval and a broker-verified owner/run binding to inspect lifecycle, list only authorized session metadata, and close owned sessions. Only internal teardown may reconcile or close already owned sessions after revocation. Never access authentication files, inspect unrelated accounts, save credentials or capture screenshots. Report unavailable operations and safe failure reasons.


Use the existing session_status tool for owned session lifecycle and terminal closure reasons. Filter machine-wide list_sessions to locally owned session references. Never act on external sessions. A missing status after the 60-second retention window is unknown, and an ambiguous close may only be reconciled by verified terminal status.
