# Repository instructions

## Status and scope

The approved programme is defined in docs/PRODUCTION_ROADMAP.md. Apply these
instructions throughout the repository and enforce runtime behavior with code,
versioned contracts, state transitions and executable tests.

## Current priority

Follow the phase order and acceptance gates in the production roadmap.
The previous ATS Phase 5 has a confirmed CDPQ Workday submission (R04871) and
post-application capture; other live ATS acceptance gates remain open.
Do not start a live application during a repository-only update.

Use the current AI engineering search policy in
recherche_emploi/config/linkedin_search_criteria.yaml and the generated
docs/JOB_SEARCH_STRATEGY.md. Candidate-source precedence is latest explicit user
validation, canonical validated document, then LinkedIn comparison. Use
scripts/candidate_sources.py before filling and scripts/select_cover_letter_evidence.py
for claims. Confirmed applications require common post-application capture;
pending sync never authorizes another submit.

The repository is public. New personal answers, account/session material,
mail bodies and generated applicant artifacts must remain in approved private
local storage. Existing tracked historical artifacts and application history
are preserved during Phase 0. Phase 1/2 must migrate private answer sources
and adjust the capture projection before live automated application use.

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
- Each programme phase requires independently reviewed plan and completion, focused and full regression checks, CI, scoped commit, push and reviewed pull request. Preserve the legacy live ATS acceptance requirements.

## Change discipline

- Inspect the current branch, working tree, relevant policy, implementation, and
  tests before editing.
- Preserve unrelated user changes. Do not overwrite, discard, or normalize them
  silently.
- Make the smallest change that satisfies the current gate.
- Add a regression test for every corrected failure mode.
- Keep safe audit records free of secret values and sensitive URLs.
- Preserve historical records and acceptance reports; do not delete or archive them without an approved reviewed scope.
