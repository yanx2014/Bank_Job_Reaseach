---
name: search-job-platforms
description: Search approved job-board and job-alert sources for jobs matching the candidate policy, with read-only source adapters.
---
# Search job platforms
Read AGENTS.md, docs/JOB_SEARCH_RUNBOOK.md and the private approved board catalog. Run `python -m ats_automation.search.cli platforms [names...]` with the project Python. Respect US, France, UK priority, source coverage, LinkedIn exact-result boundaries, and source access. Use only a verified browser/connector/adapter; record partial coverage when unavailable. Do not dismiss jobs, submit applications, or send messages. Report run artifacts and explicit unavailable sources.


For Gmail, use the authorized Codex Gmail connector within the coordinator task to search job alerts over the previous 30 days, paginate and inspect applicable messages. Save only verified direct vacancy URLs and title/company/provider IDs with a SHA-256 opaque alert reference to `runtime/private/search/gmail_alert_receipt.json`. Follow the receipt contract in the runbook. Do not retain email bodies, recipients, personalized tracking URLs or credentials. If canonical links cannot be resolved through allowed access, report partial coverage; never fabricate job URLs. The CLI imports the fresh receipt through the Gmail adapter.

If no verified selector/session route exists for LinkedIn, Indeed or Workday, use authorized browser tooling to open the corresponding source and apply the observed role, market, recency and contract filters. Enumerate permitted pages and stop at verified terminal or LinkedIn broadened-result boundary. Read expanded direct job descriptions and verify canonical URL, title, source job ID and employer. Use SourceReceiptPort's private receipt schema and receipt_path to persist observations for the exact target. Partial coverage is explicit; never claim an incomplete posting is expanded or a page budget is exhaustion. Exclude credentials, cookies, account information and tracking links. See the runbook for receipt fields. Run the existing CLI to process, qualify and report the captured offers.
