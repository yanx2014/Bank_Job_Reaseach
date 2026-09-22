# Phase 4 Implementation Report

Date: 2026-09-22

## Outcome

Phase 4 code is complete. The repository now has a local secret plane for
1Password and Outlook verification plus a separate ChatGPT-visible control plane.
Passwords, verification codes, reset links, mailbox bodies, cookies and provider
tokens are excluded from MCP results, SQLite events and GitHub artifacts.

The live accounts are not enrolled from this workspace. The user must complete the
one-time local setup in `docs/PHASE_4_SETUP.md` before Phase 5 pilots can run.

## Implemented components

### 1Password credential broker

- Restricts credential aliases to the dedicated `Job Applications` vault.
- Reads only the standard username and password fields with `op read`.
- Injects both values directly into the local Playwright sink and returns no value.
- Requires an exact match between the browser origin and ATS account metadata.
- Stores the service-account bootstrap token in the OS keyring through a hidden
  local prompt.

### Outlook verification broker

- Uses delegated Microsoft Graph authorization for the approved Outlook account.
- Stores the MSAL token cache in the OS keyring.
- Searches only the inbox and selects only the required message properties.
- Requires one matching sender domain, reference token and narrow time window.
- Requires DMARC pass, or both SPF and DKIM pass, before automatic use.
- Enters one unambiguous six-to-eight-digit code locally.
- Opens one verification link only when its HTTPS hostname is allowlisted.
- Returns only status, a safe reason and a hash of the message identifier.

### Approval and audit controls

- Added schema version 3.
- Added origin-bound, short-lived and single-use approvals for account creation and
  password reset.
- Added secret-free verification checkpoints containing hashes and status only.
- Added audited credential handoff and verification events without secret values.

### ChatGPT control plane

- Added an MCP facade for authentication status and approval operations.
- Excluded credential aliases and all secret material from tool responses.
- Added a minimal MCP server with explicit instructions forbidding secret input or
  output.
- Kept live vault, mailbox and browser secret operations inside the local process.

## Verification

- Python compilation passes for source, tests and MCP server code.
- All 64 tests pass locally.
- JSON policies and schemas parse successfully.
- SQLite integrity and recursive secret scanning pass.
- GitHub Actions include standard tests, real Chromium smoke testing and MCP server
  import testing.

## What remains

### One-time local setup

- Install 1Password CLI and the Phase 4 Python dependencies.
- Create the dedicated vault and least-privilege service account.
- Store the service-account token through the hidden local prompt.
- Register a Microsoft personal-account application with delegated `Mail.Read`.
- Complete Microsoft device authorization once.
- Add transport authentication before connecting the private MCP endpoint to
  ChatGPT developer mode.

### Phase 5

- Run controlled Greenhouse and SuccessFactors sign-in and verification pilots.
- Confirm live selectors, redirects and provider behavior with redacted evidence.
- Test account-not-found, reset, CAPTCHA, MFA and lockout paths.
- Security-review the private MCP deployment and origin allowlists.
- Enable the final application click only behind the existing job-specific,
  short-lived, one-use submission approval.

Phase 4 does not make job applications fully automatic. It provides the secure
authentication and verification infrastructure required for the Phase 5 pilot.
