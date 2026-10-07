# Provisional repository instructions

## Status and scope

This root file is a temporary guardrail while Phase 5 is completed and accepted.
It applies to the entire repository. Do not expand it into the final multi-file
instruction hierarchy until the missing conversation context has been reconciled.

These instructions guide repository work. Runtime behavior must remain enforced
by code, versioned policy/configuration files, state transitions, and tests.

## Current priority

Finish and accept Phase 5 before starting a later phase or performing repository
cleanup. The current controlled pilot is the CDPQ Workday flow for requisition
`R04871`.

The next planned live gate is the authenticated Workday inventory gate. It may:

- authenticate with the exact-origin 1Password Login;
- verify the expected Workday tenant, requisition, and `my_information` stage;
- inventory visible form controls and safe metadata.

It must not enter personal data, upload a resume, advance the form, create another
account, reset a password, or submit an application.

## Authority and conflict handling

1. Follow the user's latest explicit instruction.
2. Follow the closest applicable `AGENTS.md`.
3. Follow versioned policy/configuration files and executable acceptance tests.
4. Treat narrative documentation as explanatory, not as authority over tested policy.

If two authorities conflict and the latest decision cannot be proven, stop and
report the conflict. Never silently choose a convenient interpretation.

## Non-negotiable safety invariants

- Never commit, print, log, persist in SQLite, or return through MCP any password,
  one-time code, reset or verification link, token, cookie, session material, or
  other secret.
- Bind every account, credential, approval, and browser action to the exact
  allowlisted HTTPS origin. Workday actions must also remain tenant-bound.
- Approvals are scoped and one-use. Never reuse a consumed, expired, revoked, or
  differently scoped approval.
- Make externally mutating actions idempotent wherever possible.
- After an ambiguous external result, lock the affected workflow for read-only
  reconciliation. Never retry the mutation automatically.
- Preserve state and pause on CAPTCHA, MFA, challenge pages, uncertain identity,
  unexpected origin, ambiguous controls, or unverifiable readback.
- Do not bypass CAPTCHA or other anti-abuse controls. Resume only after the
  approved manual handoff or a separately reviewed integration.
- Final submission requires the applicable authorization and exactly one
  inspected final action. Never confuse an intermediate Continue action with
  final Submit.
- Keep credentials in 1Password and verification access in the approved Outlook
  flow. Do not expose either through ChatGPT messages or GitHub artifacts.

## Phase-gate discipline

- Do not advance merely because a script completed. Require the expected safe
  outcome and evidence.
- Run focused tests for the changed behavior, then the complete repository test
  suite.
- A failing or incomplete gate blocks the next gate.
- Live gates must state their allowed mutations before execution and report only
  secret-free evidence afterward.
- Respect each gate's tunnel requirement. Do not assume the MCP tunnel should be
  running or stopped.
- Never merge Phase 5 until all defined acceptance gates pass and the user
  explicitly approves the merge.

## Change discipline

- Inspect the current branch, working tree, relevant policy, implementation, and
  tests before editing.
- Preserve unrelated user changes. Do not overwrite, discard, or normalize them
  silently.
- Make the smallest change that satisfies the current gate.
- Add a regression test for every corrected failure mode.
- Keep safe audit records free of secret values and sensitive URLs.
- Do not delete or archive repository content during Phase 5 unless the user
  separately approves a reviewed inventory.
