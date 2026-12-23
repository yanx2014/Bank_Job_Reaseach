# Repository instructions

## Status and scope

Apply these instructions throughout the repository and enforce runtime behavior with code,
versioned contracts, state transitions and executable tests.

## Current priority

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
are preserved. Before live automated application use, private answer sources
and capture projections must satisfy the privacy requirements.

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
- Follow the risk-based [engineering workflow](docs/ENGINEERING_WORKFLOW.md). Every change needs a scoped branch, linked issue/PR and relevant verification. Substantial changes require independent plan, QA and completion reviews. Preserve the legacy live ATS acceptance requirements.

## Change discipline

- Inspect the current branch, working tree, relevant policy, implementation, and
  tests before editing.
- Preserve unrelated user changes. Do not overwrite, discard, or normalize them
  silently.
- Make the smallest change that satisfies the current gate.
- Add a regression test for every corrected failure mode.
- Keep safe audit records free of secret values and sensitive URLs.
- Preserve historical records and acceptance reports; do not delete or archive them without an approved reviewed scope.


## Project-scoped plans and naming

- Store every Plan-mode draft and approved plan for this repository in the canonical AI_Application checkout, under `runtime/private/plan_history/<plan_id>/`. The project-local Markdown file is the authoritative planning document. Do not use a user-wide plan store as the canonical source.
- Give every plan an explicit descriptive title in English unless requested otherwise. Use a stable plan ID with format `YYYY-MM-DD-<descriptive-kebab-case-topic>-<short-unique-id>` and the filename `PLAN_<plan_id>.md`. Store the plan title, ID, state, scope, baseline and approval revision in the document. Maintain supporting documents beside it.
- Update the existing project-local draft while planning. Record explicit approval and freeze the approved revision; archive amendments with their own revision and approval evidence. Keep public-safe plan summaries and artifact manifests under `docs/plans/<plan_id>/` and link them from `docs/plans/README.md`. Full plans and private evidence remain in the ignored runtime area.
- On completion, record created, modified, deleted and renamed artifacts, actual QA results, commits/PRs, release and recovery references. Preserve the existing risk-based engineering workflow and private backup strategy. Once the planned `record-approved-plan` skill is implemented and accepted, register its conditional invocation link in this file.

## Verification evidence

Use Markdown reports, actual test-output logs and structured evidence/manifests for verification and final results. Do not create image, screenshot, video, recording or gallery proofs unless the user explicitly changes this requirement. Browser automation remains available for real verification and authorized read-only discovery. Distinguish fixture results from observed live outcomes, preserve exact tested revision and source coverage, and keep private information in project-local storage. Existing historical media and its durable manifest remain governed by the existing cleanup rule.
## Search skill invocation

At each project coding request, execute `python scripts/cleanup_visual_evidence.py --repo <canonical-project-root>` if a trusted native run-start hook did not execute. Search CLI entry points invoke the same deterministic cleanup. Report limitations if the native hook is not active.

| Request or workflow condition | Skill |
| --- | --- |
| Search one to three chosen company career websites | [search-company](skills/search-company/SKILL.md) |
| Search or resume tracked companies by priority, count, names or all | [search-tracked-companies](skills/search-tracked-companies/SKILL.md) |
| Search approved job platforms | [search-job-platforms](skills/search-job-platforms/SKILL.md) |
| Validate or refresh company or job-board links | [check-search-source-links](skills/check-search-source-links/SKILL.md) |

Gmail job-alert discovery is deferred from the current search plan.

Use the shared deterministic engine. Every distinct surviving offer invokes the [Job Offer Analyst](skills/search-common/references/job-offer-analyst.md) contract; the qualification hook controls promotion. Rotate sessions after ten analyses and preserve traces. The search-only workflow must be read-only externally; low LinkedIn fit is rejected locally. Keep source sessions and evidence private, report incomplete coverage and verify approved provider access before claiming live acceptance.

## Authenticated search development gate

Use the canonical approved platform CSV and approval ledger for every account MCP operation. The account MCP server is externally maintained. Use only its existing tools through the project-owned client. Native hook acceptance and live authenticated provider coverage remain separate verification gates. The agent must never directly access the two protected authentication roots. Account registration is outside this search workflow.

| Request or workflow condition | Skill |
| --- | --- |
| Check account or session authorization for a platform | [check-platform-access](skills/check-platform-access/SKILL.md) |
| Connect an existing platform account | [connect-platform-account](skills/connect-platform-account/SKILL.md) |
| Open or recover an authenticated browsing session | [open-authenticated-session](skills/open-authenticated-session/SKILL.md) |
| Inspect or close a scoped session | [manage-platform-sessions](skills/manage-platform-sessions/SKILL.md) |

For Codex account MCP calls, discover and invoke the reviewed application_accounts facade exclusively through Code Mode. Require tool discovery and the existing native pre/post hooks; stop with partial coverage if unavailable. The explicitly scoped client-only verification command has separate CSV checks and is not evidence of native hook delivery.

Before authenticated account tools, require the [client access contract](docs/AUTHENTICATED_SEARCH_RUNBOOK.md), applicable trusted hooks and the [Platform Authentication Agent](skills/search-common/references/platform-authentication-agent.md) contract. Use a single approved platform per inventory request, enforce matching pre/post invocation context, and retain only opaque scoped account aliases. Never persist raw account inventory. If deployment is unavailable, report partial source coverage.


Current external account tool contract: validate session_status for lifecycle only, and use only owned handles when managing machine-wide inventory. Do not call removed page-read operations or session_screenshot. Never access protected authentication files. Require independently verified job observations for complete search coverage.
