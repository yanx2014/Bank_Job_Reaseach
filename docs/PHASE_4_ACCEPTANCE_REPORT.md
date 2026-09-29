# Phase 4 Implementation and Acceptance Report

Acceptance date: 2026-09-29

## Goal in plain English

Phase 4 gives ChatGPT a safe control layer for ATS account authentication.
ChatGPT may inspect non-secret account status and request an account-creation or
password-reset action, but passwords, verification codes, reset links, mailbox
contents, cookies and provider tokens remain inside the user's local computer.

Sensitive actions require a short-lived, origin-bound and single-use approval.
The job and account must belong to the same HTTPS ATS origin. A missing provider,
invalid request, origin mismatch or unavailable tunnel must fail without exposing
credentials or silently changing account state.

Phase 4 does not submit job applications. It supplies the secure authentication
and verification foundation required by the Phase 5 browser workflow.

## Acceptance-test results

| Gate | Behavior proved | Result |
| --- | --- | --- |
| 1 | Unknown job or account metadata is rejected without side effects. | PASS |
| 2 | Valid status lookup returns only approved non-secret metadata. | PASS |
| 3 | `create_account` produces a pending approval instead of performing the action immediately. | PASS |
| 4 | `reset_password` produces a pending approval instead of performing the action immediately. | PASS |
| 5 | An approval can be consumed once; a replay is rejected. | PASS |
| 6 | An unsupported authentication action is rejected before state changes. | PASS |
| 7 | Secret-shaped inputs and outputs are rejected or filtered from the MCP boundary. | PASS |
| 8 | A Workday job cannot use a Greenhouse account: both status lookup and action request are rejected before state change. | PASS |
| 9 | When the 1Password provider is unavailable, the operation fails closed without attempting credential lookup or returning a secret. | PASS |
| 10 | A stopped tunnel returns no stale data or secret; after restart, a fresh status request recovers successfully with the correct safe metadata. | PASS with operational observation |

## Regression evidence

Gate 8 initially found a real defect: the MCP status path accepted a job and
account from different ATS origins. The correction centralized HTTPS-origin
validation and applied it before status reads, action requests, approvals,
credential handoff and verification operations.

After the correction:

- 15 focused authentication and origin-isolation tests passed.
- The complete repository suite passed: 68 tests.
- Live `auth_status` and `request_auth_action` calls rejected the cross-origin
  pair.
- No approval or account-state mutation was created by either rejected call.

## Tunnel interruption observation

While the tunnel runtime was stopped, the ChatGPT connector request remained
pending for more than 90 seconds. This wait occurs in the OpenAI-hosted tunnel
queue and is not controlled by the repository's browser, MCP or 1Password
timeouts. The local tunnel poll timeout controls outbound polling only.

After the tunnel restarted, a new status request completed in 9.4 seconds,
returned the expected safe record and showed no observable stale-response replay
or state mutation.

Operational rule: invoke Phase 4 tools only while the foreground tunnel window
reports ready. If the tunnel stops during a call, cancel the pending call,
restart the tunnel, confirm readiness and retry first with the read-only
`auth_status` operation.

## Final decision

Phase 4 is accepted: all 10 gates passed for the responsibilities controlled by
the repository. The hosted connector's offline waiting time is recorded as an
external operational limitation, not as evidence of a local secret-handling or
authorization failure.

Phase 5 must have its own written goal and acceptance gates before further
browser automation is implemented or enabled.
