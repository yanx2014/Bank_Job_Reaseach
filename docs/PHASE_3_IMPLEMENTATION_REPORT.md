# Phase 3 Implementation Report

Date: 2026-09-22

## Outcome

Phase 3 is complete. The repository can open an allowlisted Greenhouse or SAP
SuccessFactors application in Chromium, inventory its controls and selectable
options, fill verified non-secret answers, upload the language-matched CV, read
values back and save resumable checkpoints. It stops before every final submission
and pauses on authentication, CAPTCHA, MFA or verification-code challenges.

This phase does not provide automatic end-to-end application submission. Secure
credential and Outlook verification integration belongs to Phase 4, and live ATS
pilots plus one-use submission activation belong to Phase 5.

## Changes made

### Live browser runtime

- Added an optional Playwright dependency and persistent Chromium context.
- Added `browser-inspect`, `browser-prepare` and `browser-reconcile` CLI commands.
- Restricted live preparation to HTTPS origins in `config/browser_policy.json`.
- Implemented control discovery for text fields, text areas, native selects, ARIA
  combo boxes, radios, checkboxes, file inputs and final-action buttons.
- Enumerated selectable options before allowing mapped answers to be filled.
- Implemented field-by-field fill and readback verification.
- Kept final buttons observable for validation but excluded all click or submit
  operations from the browser port.
- Closed the Playwright context in a `finally` block on every CLI execution to
  avoid retaining unused browser processes.

### Resume and reconciliation

- Migrated the SQLite schema from version 1 to version 2.
- Added one safe checkpoint per application with adapter, origin, URL, workflow
  phase, form fingerprint, completed field identifiers and answer fingerprints.
- Excluded plaintext answers, passwords, codes, reset links, cookies and tokens
  from checkpoint storage.
- Added form, authentication, challenge, confirmation and unknown page
  classification without changing an application to `submitted`.
- Added completed-tab cleanup while preserving explicitly retained LinkedIn search
  or active application URLs.

### Safety controls

- Rejected unapproved origins before changing application state.
- Reused the recursive secret detector for all browser answer payloads.
- Paused before password entry, account sign-in, CAPTCHA, MFA and one-time codes.
- Required the approved Outlook address and the correct French or English CV via
  the existing Phase 2 adapters.
- Preserved the one-use approval workflow while leaving live submission disabled.

### Tests and continuous integration

- Added browser-preparation tests for successful preparation, challenge pauses,
  origin rejection, secret rejection, readback mismatch and safe checkpoints.
- Added reconciliation and completed-tab cleanup tests.
- Added a schema-v1-to-v2 migration test.
- Added a real headless Chromium smoke test for discovery, option enumeration,
  filling and readback without submission.
- Updated GitHub Actions to install Playwright Chromium and run that smoke test in
  a separate job.

## Verification

- Python compilation passes for `src` and `tests`.
- All 53 standard-library tests pass locally.
- All JSON configuration and schema files parse successfully.
- The real Chromium smoke test is configured for GitHub Actions because the local
  workspace does not include a Playwright browser binary.
- SQLite integrity and recursive secret scanning remain part of the test suite.

## Remaining work

### Phase 4

- Select and integrate a proven password-manager provider behind an origin-scoped
  credential broker.
- Add secure credential entry without placing passwords in chat, GitHub, answer
  files or logs.
- Connect Outlook through narrow sender, employer-domain, job-reference and
  time-window filters, returning only verification outcomes.

### Phase 5

- Pilot account lookup, account creation or recovery and form preparation on real
  Greenhouse and SuccessFactors applications.
- Security-review origin allowlists, mailbox isolation and credential operations.
- Exercise CAPTCHA, MFA, account-lockout and unexpected-question handoffs.
- Enable the final click only after a short-lived, job-specific, one-use approval.

### Phase 6

- Schedule the five country queues using current result counts, smallest first.
- Add interruption recovery and periodic reconciliation.
- Export sanitized outcomes to the GitHub CSV and JSON registry.

After Phase 3, form preparation is automated for supported controls. Fully
automatic applications are not yet available. CAPTCHA and MFA will always pause
for the user, and the final application click remains approval-gated.
