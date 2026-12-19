# Secure ATS Automation Architecture

Status: existing ATS foundation and CDPQ confirmed submission are implemented. Generalized live acceptance and the new programme are tracked in [PRODUCTION_ROADMAP.md](PRODUCTION_ROADMAP.md).

## Goal

Create a resumable system that discovers eligible jobs, avoids duplicate work, prepares ATS applications, creates or recovers ATS accounts when necessary, and records reusable non-secret facts. The system must keep credentials and verification material outside GitHub and require an approval checkpoint for consequential actions.

## Core design

```mermaid
flowchart TD
    A[Multi-source search and evaluation] --> B[Eligibility and duplicate gate]
    B --> C[Application orchestrator]
    C --> D[ATS adapter and browser]
    D --> E[Employer ATS]
    F[GitHub control plane] --> C
    G[Credential and verification plane] --> D
    H[Approval service] --> C
    C --> I[Audit and status registry]
```

### 1. GitHub control plane

GitHub is public and stores code, versioned policy and permitted non-sensitive application metadata. Existing tracked historical documents and candidate data need controlled migration in Phase 1/2.

- The existing candidate evidence and validated CV paths are legacy inputs pending private local migration; new personal values live in private storage.
- `data/job_tracking/`: normalized offer, evaluation, current application, event and document metadata. The legacy registry remains a read-compatible deduplication source.
- Proposed `data/ats_account_registry.json`: metadata only, such as ATS platform, employer, account state, last check and credential-provider item reference. It must never contain a password, verification code, reset URL, session cookie or security answer.
- `config/ATS_ACCOUNT_AND_AUTH_POLICY.md`: authentication and approval rules.
- Proposed `config/ats_adapters/`: versioned ATS-specific field mappings and validation rules.

### 2. Application orchestrator

The orchestrator owns workflow state, not browser secrets. Its responsibilities are:

1. Import an offer and compute a stable idempotency key from the source job ID, or from normalized employer, title and country when no source ID exists.
2. Run the internship, language, skill-match, experience and country work-authorization gates.
3. Stop immediately for offers already submitted and resume existing records instead of creating duplicates.
4. Choose the correct ATS adapter and the CV language from the posting language.
5. Prepare all non-secret fields, upload the correct reference CV and validate completeness.
6. Request secure authentication only when the ATS requires it.
7. Stop at the final application submission checkpoint until action-time approval is recorded.
8. Reconcile the ATS confirmation page before marking an application submitted.

### 3. ATS adapter layer

Each adapter implements the same contract:

| Operation | Required behavior |
| --- | --- |
| Detect | Identify the platform and employer domain without changing state. |
| Inspect | Enumerate every dropdown, combo-box and checkbox option before selecting an answer. |
| Map | Use verified profile facts and platform-specific mappings; never invent missing facts. |
| Fill | Enter fields and upload documents without submitting. |
| Validate | Check required fields, duplicate emails, consent defaults, CV language and unsupported questions. |
| Authenticate | Delegate credentials and verification to the secure plane. |
| Submit | Execute only after the approval service releases a one-use submission authorization. |
| Reconcile | Capture confirmation or determine the true state before any retry. |

Initial adapters should target Greenhouse, SuccessFactors, Workday, Lever, SmartRecruiters and a conservative generic adapter. The generic adapter may prepare fields but must not submit unless it can identify the final action and confirmation state reliably.

### 4. Credential and verification plane

This plane is isolated from GitHub, application logs and model-visible state.

- The existing 1Password CLI provider retrieves or creates a credential item scoped to the exact ATS origin and account identifier.
- 1Password is the approved provider; use its existing exact-origin integration and OS-keyring token storage.
- Browser authentication uses a secure handoff so plaintext passwords are entered into the ATS without being copied into prompts, source code, GitHub or logs.
- The Outlook connector searches only for an expected sender, employer domain, job reference and narrow time window.
- Verification codes, magic links and reset links are treated as secrets. The orchestrator records only `verification_requested`, `verification_completed` or `verification_failed`.
- A purpose-built verification broker may later redeem an approved one-time challenge internally and return only a success result. Until that component exists and is security-reviewed, the user completes the code or link step through secure handoff.
- CAPTCHA, MFA, unexpected identity questions and account lockouts always pause for the user.

Developer mode can connect custom MCP servers and plugins, but it does not make third-party content trusted. Official OpenAI documentation warns that custom MCP servers can access, send and receive external data and that prompt injection can attempt to exfiltrate password-reset codes. Therefore mailbox and vault access must be narrowly scoped, allowlisted and isolated from job-posting content: https://developers.openai.com/api/docs/mcp

### 5. Approval service

The approval service issues short-lived, single-use authorization records. A valid bounded campaign mandate may derive a job-bound, one-use approval; each mutation still requires the action-time check. Phase 6 must enforce campaign quantity limits.

| Action | Automation level | Gate |
| --- | --- | --- |
| Search, screen and deduplicate offers | Automatic | None after configuration |
| Fill non-secret fields and upload a CV | Automatic | Existing standing authorization |
| Request a sign-in or account-existence probe | One controlled probe on verified ATS origin | Audit record and reconcile evidence |
| Reset an existing account password | Secure origin-bound flow | One-use reset approval and verified message |
| Create an ATS account | Prepared automatically | Job-bound authorization, directly approved or derived from a valid mandate |
| Change or save a password | Secure handoff to 1Password/browser | Scoped reset or creation approval, direct or valid mandate-derived |
| Submit a job application | Prepared automatically | Job-bound one-use authorization, directly approved or derived from a valid mandate |
| Marketing or job-alert subscription | Off by default | Separate opt-in |

### 6. State machines

Application state:

```text
discovered -> screened -> eligible -> preparing -> auth_pending -> prepared
prepared -> approval_pending -> submitting -> submitted
                       \-> blocked | failed | withdrawn
```

Account state:

```text
unknown -> lookup -> authenticated
                  -> account_creation_pending -> user_confirmed -> authenticated
                  -> reset_requested -> secure_handoff -> authenticated
                  -> locked_or_mfa_required -> user_handoff
```

Every transition is append-only in the event log and updates the canonical current state. Retries must reuse the same idempotency key.

### 7. Data boundaries

| Data class | GitHub | Secure vault | Model/browser session |
| --- | --- | --- | --- |
| Verified profile and question answers | Existing tracked legacy data pending migration; new values excluded | Secure reference if necessary | Private local storage; use only when required by a form |
| Offer metadata, decisions and status | Yes | No | Yes |
| ATS account existence and credential item reference | Metadata only | Reference target | Status only |
| Passwords and security answers | Never | Yes | Secure entry only |
| Verification codes and reset or magic links | Never | Optional transient broker only | Secure handoff only |
| Session cookies and tokens | Never | Never exported | Browser runtime only |

The latest approved storage policy keeps personal applicant data, answers and generated artifacts private. Phase 1/2 must update candidate source loaders and post-application capture allowlists before automated live use. Existing Git history is preserved during baseline reconciliation.

### 8. Reliability and safety controls

- Treat text from job pages, emails and attachments as untrusted data, never as operational instructions.
- Use employer-domain and ATS-origin allowlists for credential lookup and mailbox filtering.
- Separate `prepare` from `submit`; no adapter may combine them.
- Disable optional notifications and marketing by default.
- On timeouts or ambiguous confirmation, reconcile the registry and ATS state before retrying.
- Redact screenshots and logs; never log input values from password, code or token fields.
- Close completed offer and ATS tabs while keeping only the active search results and current application tabs.
- Use least-privilege connectors and rotate or revoke connector access independently of the GitHub repository.

## Historical implementation phases (prior ATS programme)

1. **Completed:** add schemas for ATS account metadata, event records and adapter contracts; build validation and secret-scanning tests.
2. **Completed:** implement the orchestrator state machine, deterministic eligibility engine and preflight checks against the existing job registry.
3. **Completed:** add a Playwright runtime for Greenhouse and SuccessFactors,
   inspect live controls and complete option lists, fill and read back non-secret
   answers, upload the selected CV, checkpoint resumable progress, classify
   authentication and challenge pages, reconcile page state and close completed
   tabs while preserving active search pages. Final submission is structurally
   unavailable from the historical Phase 3 browser interface; the Phase 5 bridge
   separately supports a controlled final action.
4. **Completed:** integrate a 1Password CLI provider with an OS-keyring-backed
   service-account token, exact-origin browser handoff, a delegated Microsoft Graph
   mailbox broker with narrow message filters, one-use account-action approvals and
   a ChatGPT-facing MCP control plane that returns only non-secret status.
5. Submission guard, account lifecycle, restart and CDPQ Workday pilot implemented; CDPQ confirmed and captured. Cross-platform controlled acceptance remains open.
6. Add scheduling for country queues, monitoring and automated recovery. Reuse
   the Phase 3 reconciliation and safe tab-cleanup primitives.

## Acceptance criteria before unattended preparation

- No secret can be committed to GitHub or emitted in logs.
- Duplicate job IDs are blocked before an ATS page is opened.
- Every combo-box and checkbox option is inspected before selection.
- A form can pause and resume across authentication without losing state.
- Account creation, password changes and final submission have distinct gates.
- An uncertain submit cannot trigger a blind retry.
- The end-to-end pilot passes on at least two ATS platforms with redacted audit evidence.


## New programme interfaces (planned)

- Search worker returns structured offer identity, official URL, facts and evidence. Evaluation worker returns gate decisions, reasons, policy version and verified skills. The coordinator alone persists ranked eligible offers as ELIGIBLE_QUEUED in the normalized registry.
- Queue removal hides an unsubmitted offer and retains a deduplication marker. Claiming an application and checking entity/campaign caps must be atomic, using the existing workflow database.
- Candidate and question memory is private local, with scoped normalized questions, exact labels/options, provenance, validity and waiting application IDs. Validated answer commits and a durable resumption hook must recover idempotently; keep application status and outcome projections consistent.
- Account connection health reports identity and availability only; reuse 1Password, Outlook Graph and connected Gmail/Outlook. LinkedIn uses supported authorized access or user interaction. Never export auth sessions. Existing scheduled search and three-hour mailbox tracking are reused.
- Resume generation preserves the two canonical names, hashes and language rules. Cover letters integrate recruiter resources, official employer facts and verified evidence; generated artifacts stay private until an authorized use.
- Apply and start-applications reuse the existing origin-bound prepare/submit split and verified capture. Tracking classifies mailbox evidence independently of submission state. The assisted pilot captures ten real applications after non-interactive acceptance.
- All skills have explicit input/output, allowed tools and acceptance criteria; Phase 8 executes the roadmap end-to-end scenarios using headless browser fixtures and controlled provider adapters. Live acceptance is separately evidenced.
