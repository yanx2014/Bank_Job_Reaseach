# CDPQ R04871 one-session pilot: read-only reconciliation

Checked 7 October 2026 on `phase5-playwright-acceptance-gates` at
`b457bda3160b379c5a82861fdcaebcd8c96dbce4`. The working tree was clean
before this correction. The report below uses only safe local report fields,
code, and a read-only SQLite account-state query. No browser session was run.

| Local report time | Evidence |
| --- | --- |
| 16:00:25 | Prepared pilot status passed; no personal-data checkpoint. |
| 16:01:48 | Controlled fill failed with `live_field_metadata_changed`, before its write checkpoint. |
| 16:09:16 | Read-only drift check found six expected and six observed fields, compatible. |
| 16:54:00 | One-session pilot failed with `Error` at `my_information` in a headed browser. Eleven fields were observed, zero were verified, `fields_changed` is `unknown_after_failure`, and `continue_clicked` is false. |

The latest report's `personal_data_entered=true` is set immediately before
`apply_plan`, before its initial reads and any fill. It marks an uncertain
attempt, not confirmed entry. `apply_plan` reads all controls, checks conflicts,
then fills and reads back each field. The safe report has neither `failure_step`
nor page-closure fields, so the `Error` cannot be located within those operations.
Zero verified fields does not prove zero changes. The older metadata failure is
a separate run. Read-only SQLite shows the CDPQ account state as authenticated
and origin-matched; it does not establish the current form state.

The confirmed defect was in retry gating: the one-session path blocked a repeat
only if the prior `continue_clicked` flag was true, while the failed report has
false and an unknown field outcome. The standalone fill path had no matching
prior-report guard. Both fill paths now require the prior report for the same
origin and requisition to prove no Continue attempt, no personal-data attempt,
and zero field changes before reaching account or browser operations. Ambiguous
or missing values fail closed. The new `--reconcile-report` mode reads the
existing one-session report and emits only allowlisted, value-free status; it
cannot enter the live runner or overwrite the report. Its read-only run left the
report SHA-256 unchanged:
`1C0AFAC5E8C68657158E800E64903F1149D3817608179DF706A7BC22F616AE71`.

Root-cause hypotheses remain unconfirmed: browser page/context closure, a
Workday re-render during control resolution, or a read/fill error. The report
does not distinguish them. `AGENTS.md` describes an authenticated inventory-only
live gate, while `docs/PHASE5_SINGLE_SESSION_ROADMAP.md` and the launcher
describe fill plus one intermediate Continue. This authority discrepancy must
be resolved before any further live gate. `--inspect-fields` has narrower
preconditions tied to the earlier no-write metadata failure and does not
reconcile this report.

On the current GitHub Phase 5 code, focused retry-guard tests passed 30/30 and
the full offline suite passed 226/226. The Gate 12A focused suite passed 61/61.
Python 3.14.5 was used because the original `.venv` points to a missing Python
3.12 executable. These tests do not prove a live ATS outcome.

Gate 12A was executed again at 23:39:58 Europe/Paris on 7 October 2026 under
the user's explicit read-only authorization. Its report passed all checks for
the exact CDPQ origin, R04871, and `my_information`; it counted five text
inputs, two radio buttons, and one checkbox. It records no personal-data fill,
document upload, or submission. The previous inventory report was preserved in
ignored local runtime evidence. The new safe report SHA-256 is
`B90A2FD6E67991F22E4E5EDBF7FDAEF957EAC456D68C0F911A49DBAB8FC2842E`.

Gate 12A confirms the stage and visible controls but does not read existing form
values, so the uncertain outcome of the one-session fill remains locked. The
next permitted live action would need a separately reviewed read-only diagnostic
that can establish whether any prior field mutation persisted without filling,
uploading, clicking Continue, or submitting. Offline fix verified; live fill
outcome not yet validated.
