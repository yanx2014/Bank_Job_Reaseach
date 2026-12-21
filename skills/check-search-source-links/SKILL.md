---
name: check-search-source-links
description: Validate tracked company career links and approved job-board URLs using deterministic HTTPS health checks, recording unusable sources and recovery.
---
# Check source links
From canonical project, run `python -m ats_automation.search.cli health --catalog both`, or select companies or boards. Read the resulting status and reason. A successful 200 requires appropriate page usability; report challenge, wrong origin, transient status or missing authorized connector separately. Do not enroll new catalog entries based on health alone. Use approved catalog edits to correct links and recheck.

Use Markdown reports, actual execution logs and structured manifests as evidence; do not generate visual proof artifacts.
