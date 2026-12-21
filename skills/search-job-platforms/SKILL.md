---
name: search-job-platforms
description: Search approved job-board and job-alert sources for jobs matching the candidate policy, with read-only source adapters.
---
# Search job platforms
Read AGENTS.md, docs/JOB_SEARCH_RUNBOOK.md and the private approved board catalog. Run `python -m ats_automation.search.cli platforms [names...]` with the project Python. Respect US, France, UK priority, source coverage, LinkedIn exact-result boundaries, and source access. Use only a verified browser/connector/adapter; record partial coverage when unavailable. Do not dismiss jobs, submit applications, or send messages. Report run artifacts and explicit unavailable sources.


For Gmail, use the authorized Codex Gmail connector within the coordinator task to search job alerts over the previous 30 days, paginate and inspect applicable messages. Save only verified direct vacancy URLs and title/company/provider IDs with a SHA-256 opaque alert reference to `runtime/private/search/gmail_alert_receipt.json`. Follow the receipt contract in the runbook. Do not retain email bodies, recipients, personalized tracking URLs or credentials. If canonical links cannot be resolved through allowed access, report partial coverage; never fabricate job URLs. The CLI imports the fresh receipt through the Gmail adapter.
