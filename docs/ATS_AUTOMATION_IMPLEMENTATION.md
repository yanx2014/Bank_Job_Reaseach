# ATS Automation Implementation

## Current milestone

Phases 1 through 4 are implemented as a Python 3.12 package. Phase 5 browser
hardening is now implemented for local validation. The system has
a persistent workflow model, deterministic qualification, duplicate-aware
preflight checks and a Playwright browser-preparation runtime. Password-manager,
an origin-scoped credential broker, restricted Outlook verification broker and
safe ChatGPT MCP control plane. Live provider enrollment and ATS pilots remain.

Phase 5 browser hardening adds:

- SeleniumBase `sb_cdp` browser startup with synchronous Playwright attached over CDP;
- a dedicated persistent headed browser profile for manual challenge handoff;
- CAPTCHA detection across the main document and child frames;
- high-priority, secret-free terminal and Windows notifications;
- a 30-minute manual CAPTCHA wait followed by detection-based resume;
- an explicit prohibition on automatic CAPTCHA solving or challenge clicking; and
- the exact username sequence `yannebrou`, `yannebrou_`, `yannebrou__`,
  `yannebrou___`, followed by stop-and-notify.

Implemented capabilities:

- deterministic job keys compatible with the existing CSV and JSON registry;
- idempotent import of the existing JSON registry into local SQLite state;
- append-only application events and explicit application states;
- reusable ATS account metadata that stores only a password-manager alias;
- reusable field-pattern statistics keyed by ATS, employer domain, label, type and
  the complete option-list hash;
- recursive secret detection before JSON payloads reach SQLite;
- short-lived, job-specific and single-use submission approvals;
- a conservative ATS adapter protocol that separates inspect, fill, validate,
  submit and reconcile;
- a CLI and standard-library test suite suitable for CI.

Phase 2 adds:

- a machine-readable eligibility policy bound to the five-country search rules;
- deterministic country, recency, contract, internship, skill, experience,
  mandatory-language, indispensable-requirement and work-authorization gates;
- country-specific sponsorship behavior for France, Luxembourg, Switzerland, the
  United Kingdom and the United States;
- posting-language selection of the canonical French or English CV;
- duplicate preflight actions that block submitted jobs and resume unfinished jobs;
- audited persistence of eligible, rejected and review-required decisions;
- fixture-driven Greenhouse and SuccessFactors form planning;
- complete option-list enforcement before selecting combo-boxes, dropdowns,
  radio groups or checkbox groups;
- validation of the approved Outlook address, CV language, required fields,
  email confirmation and disabled marketing consent;
- an explicit refusal to perform live browser submission during Phase 2.

Phase 3 adds:

- a schema-v2 browser checkpoint store containing field identifiers and answer
  fingerprints, but no plaintext answers or secrets;
- a persistent Chromium context in the ignored `runtime/browser-profile` path;
- HTTPS origin allowlisting before navigation results can mutate workflow state;
- live inventory of text fields, native selects, ARIA combo boxes, radio groups,
  checkbox groups, file inputs and the final action;
- complete option-list enforcement before a selectable answer is accepted;
- non-secret field filling, CV upload and per-field readback validation;
- deterministic pauses for sign-in, password, CAPTCHA, MFA and verification-code
  pages;
- read-only form, challenge, authentication and confirmation reconciliation;
- safe completed-tab cleanup that preserves explicitly retained search pages;
- automatic browser-context shutdown on every CLI exit; and
- a real Chromium smoke test in CI in addition to the standard unit suite.

Phase 4 adds:

- a schema-v3 store for origin-bound account-action approvals and secret-free
  verification checkpoints;
- a 1Password CLI injector restricted to `op://Job Applications/` items;
- OS-keyring storage for the 1Password service-account bootstrap token;
- exact ATS-origin checks before every credential lookup or browser handoff;
- a Microsoft Graph delegated mailbox client restricted to the approved Outlook
  address and `Mail.Read`;
- sender-domain, reference-token, time-window and link-host verification filters;
- DMARC, or combined SPF and DKIM, authentication checks on candidate messages;
- local code or magic-link entry without returning message content or verification
  material to the caller;
- separate one-use approvals for account creation and password reset;
- `auth-provider-check`, account registration, sign-in, verification and approval
  CLI commands; and
- an MCP facade exposing only status and approval tools, never the vault, mailbox
  or unrestricted browser.

## Local quick start

Use Python 3.12 or newer from the repository root:

```bash
PYTHONPATH=src python -m ats_automation --db runtime/ats_automation.db init-db
PYTHONPATH=src python -m ats_automation --db runtime/ats_automation.db \
  import-registry --path data/job_application_registry.json
PYTHONPATH=src python -m ats_automation --db runtime/ats_automation.db list
PYTHONPATH=src python -m ats_automation --db runtime/ats_automation.db validate-store
PYTHONPATH=src python -m ats_automation --db runtime/ats_automation.db preflight \
  --input examples/job_preflight.example.json --evaluated-on 2026-09-22 --record
```

Install the local CLI if preferred:

```bash
python -m pip install -e .
ats-automation init-db
```

Install the Phase 3 browser runtime and Chromium:

```bash
python -m pip install -e ".[browser]"
python -m playwright install chromium
```

Inspect a supported ATS form without filling it:

```bash
ats-automation browser-inspect \
  --url "https://boards.greenhouse.io/example/jobs/123" \
  --platform Greenhouse --application-language en --headed
```

Prepare a previously eligible application without submitting it:

```bash
ats-automation browser-prepare \
  --job-key "linkedin:123" \
  --url "https://boards.greenhouse.io/example/jobs/123" \
  --platform Greenhouse --application-language en \
  --answers runtime/answers/linkedin-123.json --headed
```

Answer files are runtime inputs and must remain ignored by Git. They may contain
verified non-secret form values only. Passwords, codes, reset links, cookies and
tokens are rejected.

Run tests without downloading dependencies:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Submission gate

The core deliberately separates four actions:

1. `request-approval` moves a fully prepared job to `approval_pending` and creates
   a short-lived request.
2. `approve` records the user's decision for that exact request.
3. `begin-submission` consumes the approval once and moves the job to `submitting`.
4. `confirm-submission` requires an evidence reference before recording `submitted`.

A generic transition cannot enter `submitting` or `submitted`. An adapter must use
the gated operations and reconcile an ambiguous browser result before retrying.

## Storage boundary

The SQLite file lives under `runtime/` and is ignored by Git. GitHub keeps code,
schemas, policies and the existing sanitized CSV and JSON history. The password
manager will hold login secrets. A future Outlook verification broker will return
only completion status to the workflow core.

Never pass passwords, verification codes, reset links, magic links, cookies or
tokens to the CLI. The secret guard rejects known secret-bearing field names and
common token formats as defense in depth.

## Browser implementation basis

The runtime uses Playwright's documented persistent browser context and locator
operations. See the official
[BrowserType documentation](https://playwright.dev/python/docs/api/class-browsertype)
and [Locator documentation](https://playwright.dev/python/docs/api/class-locator).

## Next milestone

Complete the one-time provider enrollment in
[`PHASE_4_SETUP.md`](PHASE_4_SETUP.md). Phase 5 must then run live Greenhouse and
SuccessFactors pilots and a security review before one-use submission can be
enabled. CAPTCHA and MFA will continue to require user handoff.
