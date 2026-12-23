---
name: search-job-platforms
description: Search approved job-board sources for jobs matching the candidate policy, with read-only source adapters.
---
# Search job platforms
Read AGENTS.md, docs/JOB_SEARCH_RUNBOOK.md and the private approved board catalog. Run `python -m ats_automation.search.cli platforms [names...]` with the project Python. Respect US, France, UK priority, source coverage, LinkedIn exact-result boundaries, and source access. Use only a verified browser/connector/adapter; record partial coverage when unavailable. Do not dismiss jobs, submit applications, or send messages. Report run artifacts and explicit unavailable sources.


Gmail job-alert discovery is deferred from the current plan; do not invoke the Gmail connector or consume alert receipts during search.

If no verified selector/session route exists for LinkedIn, Indeed or Workday, use authorized browser tooling to open the corresponding source and apply the observed role, market, recency and contract filters. Enumerate permitted pages and stop at verified terminal or LinkedIn broadened-result boundary. Read expanded direct job descriptions and verify canonical URL, title, source job ID and employer. Use SourceReceiptPort's private receipt schema and receipt_path to persist observations for the exact target. Partial coverage is explicit; never claim an incomplete posting is expanded or a page budget is exhaustion. Exclude credentials, cookies, account information and tracking links. See the runbook for receipt fields. Run the existing CLI to process, qualify and report the captured offers.

Run `python -m ats_automation.search.cli plan-platforms [names...]` before capture. Follow each distinct planned query/market/filter target; observe actual native filter values and page counts. Use the planned source receipt coverage fields in the runbook. Require verified exhaustive Indeed pagination and the actual LinkedIn exact-result boundary or exhaustion. Keep incomplete coverage partial.

Use Markdown reports, actual execution logs and structured manifests as evidence; do not generate visual proof artifacts.


When an approved source requires authentication, invoke the platform-authentication-agent contract and the conditional authentication skills in AGENTS.md. Require the authenticated-search client access contract and the current approved platform CSV. If unavailable, report partial coverage; never access the protected authentication storage directly.

For an explicit authenticated observation, invoke the scoped client via the existing search CLI command observe-authenticated-target with one approved platform, market and optional planned target ID. If authentication is unavailable, the result must remain partial. Use the existing receipt contract to verify complete discovery; do not infer native filter coverage from the session status or navigation response.


The current MCP session tools provide navigation and lifecycle information only. Use independently authorized read-only browser observations and verified source receipts for complete job content, filter evidence and result coverage. Keep MCP-only search results partial and screenshots disabled.
