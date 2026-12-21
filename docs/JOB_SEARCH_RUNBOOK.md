# Running the job search

Use the canonical AI_Application checkout and Python 3.12 environment. The daily search schedule stays paused until explicit activation.

```powershell
.\.venv\Scripts\python.exe -m ats_automation.search.cli init
.\.venv\Scripts\python.exe -m ats_automation.search.cli company https://example.com/careers
.\.venv\Scripts\python.exe -m ats_automation.search.cli tracked --count 100
.\.venv\Scripts\python.exe -m ats_automation.search.cli platforms LinkedIn Indeed
.\.venv\Scripts\python.exe -m ats_automation.search.cli status <run-id>
.\.venv\Scripts\python.exe -m ats_automation.search.cli resume <run-id>
.\.venv\Scripts\python.exe -m ats_automation.search.cli health --catalog both
```

The example URL is illustrative. Resolve and verify a real company domain before invoking the skill. Explicit names or all can override the 100-company default. Background mode returns a run ID. Catalog inputs are CSVs under runtime/private/search; maintain approvals and priorities there, or use propose and approve commands. Only activate a proposal on explicit user designation. Health is not approval.

Inspect runtime/private/search/runs/<run-id>/manifest.json, report.md, trace.jsonl, rule-proposals.json and eligible/refused/needs-review exports. Use policy/version evidence to decide revalidation. Source failures are partial coverage. Browser and Gmail connectors require authorized, verified access. Do not claim that a fixture or a browser port alone establishes live-provider acceptance.

Run `python scripts/cleanup_visual_evidence.py` at each project request start if a trusted native UserPromptSubmit hook is not active. The search CLI invokes it directly. Temporary visual evidence is under runtime/private/verification/visual; durable manifests and test output survive expired media deletion. Plan history uses scripts/plan_history.py with explicit approval.

Run `python -m unittest discover -s tests -v` for regression. Use the visual fixture test harness to create a local gallery. Verify real live coverage separately and never represent a rendered test report as a live-provider recording.


## Live configuration and known limitations

Direct company discovery supports verified Greenhouse, Lever and Ashby board URLs; generic career JSON-LD traversal reports incomplete when no verified terminal indicator/full description exists. Configure actual read-only browser selectors in `runtime/private/search/browser_selectors.json` for supported provider/origin pairs. A fresh Playwright context is unauthenticated; caller-owned authenticated contexts are supported by the browser port API with service workers blocked. Validate actual LinkedIn/Indeed/Workday selectors, session and allowed hosts before claiming live coverage. The user must review newly proposed catalog sources and reapprove identity changes. Approved data scope for the Codex analyst is tracked locally in `analyst_data_authorization.json`.

Codex project `.codex/hooks.json` declares UserPromptSubmit. The installed CLI reported untrusted project configuration, so native execution is not proven. The startup script passed a synthetic event and the explicit CLI cleanup fallback runs. Review and trust this specific project hook through Codex before relying on native prompt-triggered cleanup.
Gmail alert bridge: the authorized Codex connector reads alert messages in the 30-day window, paginates results, and stores URL-only `runtime/private/search/gmail_alert_receipt.json` with `version:1`, UTC `captured_at`, `window_days:30`, `pages`, `complete`, `unresolved_count`, and `listings` (`canonical_url`, provider `source_job_id`, `title`, `company`, SHA-256 `alert_reference`, optional `market`, `provider_tenant`, `requisition`, `verified_host`). The receipt must be younger than 24h. Include only direct verified job links; tracking wrappers, credentials and message bodies are prohibited. The CLI routes recognized job-provider detail pages and reports unresolved coverage.

When verified Playwright selectors are unavailable for LinkedIn, Indeed or Workday, use the authorized read-only Codex browser and `SourceReceiptPort` in `adapters/source_receipt.py`. Call `scope_for(provider, target)` and `receipt_path(directory, provider, target)` for the precise target identity. A fresh JSON receipt under `runtime/private/search/source_receipts/` records `version`, `scope`, UTC `captured_at`, `capture_method=authorized_codex_readonly_browser`, `coverage` (complete, pages, terminal, terminal_evidence, terminal_url), exact-result listings with direct URLs/IDs/title/company/page and a snapshot (url, title, text, complete, completeness_evidence, metadata). Capture only observed job text. No account data, contact details, cookies, tracking URLs or synthetic source claims. The receipt is valid for less than 24h and scoped to provider, target and market. Partial receipt is acceptable and will remain partial. The CLI uses the receipt when no verified selector config is active.
