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

Codex project `.codex/hooks.json` declares UserPromptSubmit. The project and its single cleanup hook were explicitly authorized and trusted in Codex. A real prompt deleted an expired registered fixture and preserved a fresh fixture, with durable deletion evidence. Hook-definition changes require renewed review. The explicit CLI fallback also runs.
Gmail alert bridge: the authorized Codex connector reads alert messages in the 30-day window, paginates results, and stores URL-only `runtime/private/search/gmail_alert_receipt.json` with `version:1`, UTC `captured_at`, `window_days:30`, `pages`, `complete`, `unresolved_count`, and `listings` (`canonical_url`, provider `source_job_id`, `title`, `company`, SHA-256 `alert_reference`, optional `market`, `provider_tenant`, `requisition`, `verified_host`). The receipt must be younger than 24h. Include only direct verified job links; tracking wrappers, credentials and message bodies are prohibited. The CLI routes recognized job-provider detail pages and reports unresolved coverage.

When verified Playwright selectors are unavailable for LinkedIn, Indeed or Workday, use the authorized read-only Codex browser and `SourceReceiptPort` in `adapters/source_receipt.py`. Call `scope_for(provider, target)` and `receipt_path(directory, provider, target)` for the precise target identity. A fresh JSON receipt under `runtime/private/search/source_receipts/` records `version`, `scope`, UTC `captured_at`, `capture_method=authorized_codex_readonly_browser`, `coverage` (complete, pages, terminal, terminal_evidence, terminal_url), exact-result listings with direct URLs/IDs/title/company/page and a snapshot (url, title, text, complete, completeness_evidence, metadata). Capture only observed job text. No account data, contact details, cookies, tracking URLs or synthetic source claims. The receipt is valid for less than 24h and scoped to provider, target and market. Partial receipt is acceptable and will remain partial. The CLI uses the receipt when no verified selector config is active.


## Planned platform queries and coverage

Before browser capture, run `python -m ats_automation.search.cli plan-platforms [names...]`. Use every emitted target ID, URL, market and `query_plan` unchanged with `scope_for` and `receipt_path`. URL seeds identify role and market, while the actual browser must show the expected native filters. LinkedIn uses the common query and related role queries, with Easy Apply and classic tactics at entry-level and unrestricted seniority. The classic filter is unrestricted, so Easy Apply listings may also appear; the canonical ID removes duplicates. Indeed uses the market-specific domain and role query, with a 14-day tactic followed by date order without a date filter. Complete Indeed coverage requires exhaustive verified pagination; the central hook enforces the 30-day cutoff. A claimed date-order boundary alone cannot prove completion.

For each planned receipt, include `coverage.observed_scope={keywords,location,native_filters}` and `coverage.page_observations=[{number,url,fingerprint,exact_count}]`. Record one distinct, lowercase SHA-256 digest of the actual observed result content per sequential page, canonical actual URL and count of exact listings. Full coverage requires observed filters matching the plan, per-page counts matching stored rows, the exact query term and approved localized market on every page URL (LinkedIn requires its verified geography ID), and the final observation URL equal to `terminal_url`. Mark a source partial when actual native controls or exhaustion cannot be verified. Do not invent page fingerprints or observed filter values. The receipt contract binds coverage to the target, but independent browser evidence remains necessary for live acceptance.

For configured selector browsers, `scope_observation_selectors` must map each of `keywords`, `location` and the tactic's native-filter fields to a unique visible DOM control. Each rule has `selector`, `read` (`text`, `input_value`, `aria-checked`, `aria-pressed` or `aria-selected`) and optional `values` translating actual control values to normalized policy values. Every observed page must match the target scope before a terminal marker can establish completion. Unsupported selectors are partial coverage. The selector port does not assert that a URL query parameter proves a native filter. Older unscoped receipts cannot prove planned platform runs complete.


## Adaptive workers and reviewed rules

The default initial worker limit is three, with a maximum of six. Use `--workers` and `--max-workers` to configure the bounds for company, tracked, platform and resumed runs. `--workers 1` stays single-worker unless an explicit larger maximum is supplied. Transient transport failures reduce admission, sustained queued demand increases it, and each worker retains its own analyst session. Inspect `concurrency_started` and `concurrency_adjustment` events in the run trace.

After a run, inspect `rule-proposals.json` for actual refusal evidence. Stage approved supported-handler changes with `python -m ats_automation.search.rule_promotion --proposal <proposal.json> --review <receipt.json> --fixtures <historical-replay.json>`. The review must bind the proposal, fixture corpus and active baseline hashes. Replay of actual refusals and negative counterexamples must pass. Candidate output is inactive and requires the ordinary independent QA, review and release process. Newly discovered syntax or layouts still require reviewed code and fixtures.

The verified LinkedIn UI may discard a text-only location seed and default to the current account location. Its visible country selections use geography identifiers. The planner includes those observed IDs, and the receipt verifies them alongside the actual selected controls. Native search filters can rewrite the displayed query with filter wording.

For manual receipts the observed native-filter map represents the captured tactic. Independently inspect filter persistence on each page; an unverified or changed native filter leaves the receipt partial.
