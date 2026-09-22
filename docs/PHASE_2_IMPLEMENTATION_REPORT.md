# Phase 2 Implementation Report

Date: 2026-09-22

## Outcome

Phase 2 is complete. The repository can now evaluate a structured job posting
deterministically, check the existing local application state before opening an ATS,
and produce a safe form-filling plan for Greenhouse and SAP SuccessFactors fixtures.
It does not yet control a live browser or authenticate to an ATS.

## Changes made

### Eligibility engine

- Added `config/eligibility_policy.json` as the machine-readable implementation of
  `config/JOB_QUALIFICATION_POLICY.md` and the verified candidate knowledge base.
- Enforced the five target countries and a maximum posting age of seven days.
- Rejected internships based on both title and description.
- Required at least two explicit skills verified in the candidate knowledge base.
- Enforced mandatory years of relevant experience while passing offers that state
  no duration.
- Rejected unsupported mandatory languages and retained optional-language gaps as
  warnings.
- Added mandatory requirement tri-state handling: met, absent or needs review.
- Implemented France, Luxembourg, Switzerland, United Kingdom and United States
  work-authorization and sponsorship decisions.
- Locked the application language and canonical CV path to the posting language.

### Duplicate-aware preflight

- Added `apply`, `skip`, `manual_review`, `resume_existing` and
  `block_already_submitted` actions.
- Blocked submitted job IDs before eligibility processing.
- Resumed unfinished records instead of inserting duplicates.
- Persisted complete gate evidence in SQLite when `--record` is used.
- Moved new eligible records to `eligible`, rejected records to `withdrawn`, and
  review-required records to `screened`.

### ATS planning adapters

- Added structured Greenhouse and SAP SuccessFactors adapters.
- Required complete enumeration of dropdown, combo-box, radio and checkbox options
  before a value can be selected.
- Preserved the verified ECE Paris fallback rule and the Cybersecurity and
  Entrepreneurship discipline selections in tests.
- Enforced the sole approved email address and allowed repetition only in a true
  email-confirmation field.
- Checked canonical CV language and path, required fields and consent state.
- Blocked optional marketing and job-alert enrollment.
- Disabled `submit` until the live browser phase and one-use approval are present.

### Interfaces and validation

- Added the `preflight` CLI command and an example input.
- Added a JSON Schema for preflight inputs.
- Expanded CI coverage from 17 to 44 tests.

## Verification performed

- Python compilation completed successfully.
- All unit and integration-style fixture tests passed.
- The existing eight-record application registry imported without duplication.
- A submitted job was blocked before eligibility processing.
- A valid new example produced `apply` and the correct English CV.
- SQLite integrity and recursive secret scanning passed.

## Remaining work

### Phase 3

- Add Playwright and live browser session management.
- Extract real Greenhouse and SuccessFactors controls and complete option lists.
- Fill non-secret fields and upload documents on live pages.
- Save resumable checkpoints across navigation and authentication boundaries.
- Reconcile confirmations and ambiguous states without blind retries.
- Close completed offer and ATS tabs while retaining active search results.

### Phase 4

- Integrate a dedicated 1Password vault through an origin-scoped credential broker.
- Add secure credential entry without exposing plaintext to chat, GitHub or logs.
- Connect Outlook with sender, employer-domain, job-reference and time-window
  restrictions, returning only verification outcomes.

### Phase 5

- Pilot account lookup, recovery and form preparation on live ATS sites.
- Security-review origin allowlists, mailbox isolation and credential operations.
- Test CAPTCHA, MFA, lockout and unexpected-question handoff behavior.
- Enable final submission only through short-lived, one-use approval.

### Phase 6

- Schedule the five country queues using fresh result counts and process the
  smallest queue first.
- Add monitoring, recovery and reconciliation for interrupted application runs.
- Close completed offer and ATS tabs while retaining only active search results
  and applications.
- Export sanitized application outcomes back to the GitHub audit registry.

Full automatic application is not available after Phase 3. At that point, supported
forms can be prepared automatically, but authentication and verification still need
Phases 4 and 5. CAPTCHA and MFA will always require user handoff.
