# Phase 5 — live ATS application and acceptance gates

## Goal in plain English

Phase 5 turns a prepared, eligible application into one controlled live ATS
submission. It may inspect and fill the form, manage an origin-bound ATS account,
pause for user action, and click the final action exactly once. It must never submit
without a short-lived approval and must never retry when the result is uncertain.

The live-pilot code path supports Greenhouse, SuccessFactors and Workday. Workday
is restricted to the exact CDPQ tenant origin until its controlled browser gates
pass; registration in the codebase is not evidence of a completed live pilot.

## Non-negotiable boundaries

- The live page, stored job, browser checkpoint and account must share the exact
  HTTPS origin.
- 1Password remains the credential store. Passwords are generated and injected
  locally and are never returned through MCP, ChatGPT, GitHub, logs or SQLite.
- Outlook verification uses `yann.brou222@outlook.com`; message contents, reset
  links and verification codes remain local.
- New accounts try `yannebrou`, `yannebrou_`, `yannebrou__`, then
  `yannebrou___`. If all four are unavailable, the workflow stops for a user
  decision.
- CAPTCHA and MFA pause the affected application while preserving the browser
  state. The user completes the challenge in the visible browser, then the same
  application resumes.
- A final submission requires one approved, unexpired, job-bound authorization.
  That authorization is consumed atomically before the click.
- The final action is invoked once. Missing or contradictory confirmation creates
  `submission_unknown`, which forbids automatic retry and requires manual
  reconciliation.

## Implementation order

1. **Submission safety core** — exact-origin checks, prepared checkpoint,
   supported-ATS check, challenge pause, one-use approval, one final action,
   confirmation evidence and terminal ambiguous state.
2. **Live Playwright bridge** — expose only the inspected final action and derive a
   hashed confirmation reference without storing page text.
3. **Account orchestration** — connect Phase 4 sign-in, approved account creation,
   approved password reset and Outlook verification to the live browser flow.
4. **Restart and recovery** — resume prepared or challenge-paused applications,
   while never resubmitting `submission_unknown` or `submitted` jobs.
5. **MCP/prompt contract tests** — prove the plugin exposes status and controlled
   actions without exposing secret-bearing tools or values.
6. **Controlled pilots** — one Greenhouse, one SuccessFactors and the approved
   CDPQ Workday application, followed by database, event, log and repository
   secret scans.

## Acceptance gates

No later implementation stage or live pilot may start until the preceding gates
pass. Each gate needs automated test output plus controlled end-to-end evidence
when it involves a live browser or external provider.

| Gate | Required proof |
|---|---|
| 1. Regression | All Phase 1–4 tests still pass. |
| 2. ATS origin | Job, checkpoint, account and live page use the exact approved HTTPS origin. |
| 3. Real inspection | The live form inventory identifies required fields and one final action without clicking it. |
| 4. Fill/readback | Every non-secret value is read back and matches the plan. |
| 5. CV language | The selected CV language matches the application language. |
| 6. Required fields | Missing or uncertain required answers block preparation. |
| 7. Complete options | Select/combobox choices are used only after complete option inspection. |
| 8. Existing account | An exact-origin 1Password credential can be injected locally without disclosure. |
| 8a. Missing credential | A missing exact-origin 1Password item triggers one approved recovery probe; one authenticated Outlook reset message proves the account exists, while no message is recorded as `not_proven`, never as account absence. |
| 9. Account creation | A missing account is created only after origin-bound approval and saved in 1Password. |
| 10. Password reset | An existing account reset uses an origin-bound, one-use approval and a 1Password-generated password. |
| 11. Email verification | Only a strictly matched, authenticated Outlook message can complete verification. |
| 12. CAPTCHA/MFA | The browser pauses before submission, preserves state and resumes after user completion. |
| 13. Process restart | A prepared or paused application resumes from its safe checkpoint without repeating completed actions. |
| 14. Authorization required | No final browser action occurs without an approved, unexpired job-bound authorization. |
| 15. One-use approval | The authorization is consumed once and cannot authorize another action or job. |
| 16. One submit action | The browser invokes the inspected final action exactly once. |
| 17. Confirmation evidence | `submitted` requires a secret-free technical confirmation reference. |
| 18. Ambiguous result | Missing/contradictory confirmation creates `submission_unknown`; no automatic retry is possible. |
| 19. Deduplication | A previously submitted source job cannot create a second application. |
| 20. Provider unavailable | 1Password or Outlook unavailability fails closed before secret lookup or submission. |
| 21. Secret audit | Git, SQLite, checkpoints, events, MCP responses and logs contain no credentials, codes, links, cookies or tokens. |
| 22. Live pilots | Greenhouse, SuccessFactors and CDPQ Workday pilots pass every applicable gate and receive explicit review. |

## Implemented slices

The `phase5-playwright-acceptance-gates` branch now contains five reviewed slices:

1. **Submission safety** adds `submission_unknown`, records a single attempted
   action, preserves the last prepared checkpoint for manual reconciliation, and
   originally prevented unsupported ATS platforms from entering the first pilot.
2. **Account lifecycle safety** imports the validated Phase 4 exact-origin
   isolation, keeps the existing-account handoff, creates or rotates 1Password
   Login items only after one-use approval, requires the approved Outlook address,
   applies the four approved username variants, requires completed matching
   Outlook verification before reset, pauses before CAPTCHA/MFA, and forbids an
   automatic retry after an ambiguous account mutation.
3. **Restart-safe browser preparation** trusts a checkpointed field only when its
   answer fingerprint still matches and the live browser readback is identical.
   Missing or changed values are filled again; confirmed values are not repeated.
4. **Safe MCP control plane** exposes application status plus request/approve
   operations for job-bound submission authorization. MCP cannot enter credentials,
   read verification material, click the final ATS action, or retry an ambiguous
   submission.
5. **Workday staged adapter** registers Workday, restricts the initial tenant to
   `https://cdpq.wd10.myworkdayjobs.com`, models the observed five-stage CDPQ
   application flow, prevents intermediate stages from producing a final prepared
   checkpoint, and permits a final action only from the inspected Review stage.
6. **CDPQ controlled browser acceptance** opens requisition `R04871` in headed
   Playwright, verifies the exact origin, title, entry modes and five-stage flow,
   then stops at Create Account with every credential and consent field untouched.
   Its report explicitly records that no account was created and no application
   was submitted.
7. **CDPQ controlled account resolution** requires the successful recovery-probe
   report and an explicit one-time approval. It creates a provisional 1Password
   Login without an ATS website, submits the Workday Create Account action once,
   and then commits the exact origin only after a definitive creation signal. If
   Workday definitively reports that the email is already registered, the
   provisional Login is archived and the account enters `reset_requested`.
   Unknown outcomes enter the locked reconciliation state and cannot be retried.
   This slice is implemented but remains unvalidated until its live Windows Gate
   completes successfully.

The 1Password CLI integration uses the documented Login item commands and
`--generate-password=letters,digits,symbols,32`. Password values are read only in
the local process long enough to fill browser controls and are not returned by the
account coordinator.

The account, restart and MCP behaviors have automated acceptance tests. Live
pilots remain disabled until the real browser adapters, provider end-to-end tests,
process-restart test, secret audit and controlled pilots pass their gates. The
CDPQ Workday pilot additionally requires a successful stage-by-stage validation
in the visible Windows browser before any submission approval may be issued.
