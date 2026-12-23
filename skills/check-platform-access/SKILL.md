---
name: check-platform-access
description: Validate one platform and requested account or browser operation against the approved job-board CSV before using account MCP tools.
---

# Check platform access

Use the canonical AI_Application project and its project Python. Read AGENTS.md and docs/AUTHENTICATED_SEARCH_RUNBOOK.md. Run:

```powershell
.\.venv\Scripts\python.exe -m ats_automation.search.platform_access --root . <platform-id> <operation> --url <approved-url>
```

Omit --url only for operations with no destination. The input authority is runtime/private/search/approved_job_boards.csv and its approval ledger. Return the safe decision, exact MCP platform mapping, operation and catalog revision. Reject missed approvals, unknown operations, unapproved destinations and stale revisions. Existing public-discovery approval alone does not grant account access. Never access protected authentication storage. If the client connection or required authorization is unavailable, report that limitation.


Validate session_status for owned scoped handles. Reject removed page-read operations and screenshot capture. The existing CSV governs derived-domain authorization.
