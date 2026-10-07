# Phase 5: one session per application

## Why this replaces one Gate per field

The CDPQ pilot had six separate field definitions in `My Information`. The
read-only drift diagnostic found all six present and unchanged after a previous
instantaneous check had failed. A Workday form can render in stages; an
immediate snapshot is not a reliable signal that its layout has changed.

The pilot now waits briefly for three consecutive compatible metadata snapshots,
then completes every approved field it can in the same Playwright session.
Playwright locators are resolved again after a form re-render. A persistent new
field, changed requirement, unexpected origin, CAPTCHA, conflicting prefilled
value, or unverifiable readback stops the affected application.

## Current implemented pilot

`scripts/windows/Run_Phase5_CDPQ_One_Session_Pilot.bat` updates the dedicated
Phase 5 branch, runs the tests, and invokes one headless Chromium process. The Python
pilot authenticates at the exact CDPQ Workday origin, fills and reads back the
five approved answers for `My Information`, omits the unknown optional street,
and can resolve one conditional preferred-name field from the verified profile.
It then clicks exactly one inspected intermediate Continue button and inventories
`My Experience` in that same session. The report stores field definitions and
status, not values. It cannot upload a CV or submit an application.

Headless mode removes the visible window, not the browser process or the need
to inspect the live form. If a CAPTCHA or verification challenge appears, the
headless run stops; it must be reconciled and handed off to a headed session.

The Continue attempt is recorded before clicking. An uncertain result cannot be
retried automatically. A successful run ends at `My Experience` with one batch
of safe field definitions for the next implementation step.

## Build the production runner from this pilot

1. Use one persistent browser context per job, with origin and requisition
   checks at each stage. Resume from a safe checkpoint and reconcile the live
   stage before any potentially repeated action.
2. Map stable field fingerprints to the approved candidate profile and private
   answer catalog. Resolve known conditional fields in memory. Collect all
   genuinely missing answers as one batch instead of asking for each field.
3. Complete `My Experience` and later stages in the same session after their
   field definitions are validated. Choose the French CV or English resume from
   the offer language and compare it with the latest approved LinkedIn version.
   Generate the tailored cover letter from the repository rules.
4. Inspect the final Review page, verify entered answers and documents, then
   consume the scoped campaign authorization before exactly one final Submit.
   Reconcile confirmation without an automatic second submission.
5. Record the outcome in the job ledger and CSV, then move to the next eligible
   job. The MCP server should expose safe status, batch questions, and controlled
   start/resume rather than requiring a new BAT file for each field or stage.

The current pilot is one verified slice of that runner. Its browser progress
is not evidence that the complete application workflow is ready for production.

## CDPQ ambiguous-run reconciliation (2026-10-07)

The prior one-session report failed on `my_information` before any confirmed
readback (`fields_verified=0`, `fields_changed=unknown_after_failure`). Its
`personal_data_entered=true` was a pre-write checkpoint, not proof of a write;
`continue_clicked=false` excludes an attempted stage advance in that run.

A separate headed, read-only observation of the authenticated form found 11
approved controls: 0 currently match approved answers, 7 are empty, and 4
omitted optional controls are empty. No conflicting or populated omitted
controls were observed. The diagnostic entered no application data, uploaded
nothing, clicked no Continue, and did not submit. This describes only the
current form state; it cannot prove what the failed session did or authorize
a retry. The pilot remains locked for manual review before any new fill.

On 8 October, the user explicitly requested a renewed attempt up to (but not
including) final submission. The live public ATS page for R04871 passed the
identity/apply-entry checks and displayed an English job description. The CDPQ
pilot configuration now selects the canonical English Resume. The user also
confirmed that the GitHub Resume is the LinkedIn-validated English version;
this is a user attestation, not an independently retrieved LinkedIn hash.

The new `--reviewed-retry` mode requires the unchanged ambiguous failure and
the subsequent 11-control, all-empty read-only report. It writes to a new
one-use safe report, checkpoints before a possible field write, and cannot
repeat once that report exists. It can only fill `My Information`, inspect one
intermediate Continue, and inventory `My Experience`. Later application pages,
document upload, and final Review still require separately tested gates. The
mode does not authorize final Submit.

The user-entered one-use phrase launched the reviewed retry on 8 October. It
stopped on the first field mutation with `field_mutation_result_unknown` before
any verified field or Continue action. A separate post-retry read-only browser
check found all 11 controls empty again. All eight text controls were visible,
enabled and editable; the first passed a Playwright trial actionability check
without a real click. These observations do not identify the original browser
exception, so the mutation must not be repeated automatically. A second,
separately approved retry mode now records only an allowlisted category for a
wrapped browser error, preserving both prior reports. No CV was uploaded and
no application was submitted.

The initial lookup-based explanation was a hypothesis, not a verified cause.
It is superseded by the 8 October diagnosis below.

## Verified diagnosis and correction (2026-10-08)

The old report updated `fields_verified` only after the whole batch succeeded.
An error on the last checkbox therefore reported zero even after six text
fields had been written. Reopening the unsaved form returned an empty page;
that separate session did not prove the earlier session had never been filled.

A real-Chromium offline regression reproduces that misleading signature.
The instrumented live run then confirmed six verified text fields followed by
the preferred-name checkbox. Checking it expands the form from 11 to 13
controls, whereas the positional binding accepted at most 12. The two new
inputs repeat the legal-name labels. Name-only fingerprints could not
distinguish the legal and preferred sections.

Controls now bind to their inspected DOM IDs, recheck their label/type identity,
and qualify preferred-name fingerprints with the observed Workday field
context. Both preferred-name inputs use verified profile answers. Checkbox
actions are followed by bounded readback; an uncertain click is never repeated.
Progress is checkpointed after each verified field, with same-session
reconciliation where possible. The next live run verified all nine planned
answers including both preferred-name inputs and attempted Continue once.

The remaining My Information validation exposed controls omitted by the old
input-only inventory: a required previous-worker radio group and the Phone
Device Type dropdown. The phone-code component already held an approved
selection; its empty search box was not its selected value. The runner now
reads the selected item, handles required button choices, and requires a
verified answer for a required radio group. User-confirmed reusable facts are
stored in `profile/job_application/reusable_form_answers.csv` and the profile.

For an already-authorized reviewed continuation, use
`scripts/phase5_cdpq_reviewed_resume.py` with the preceding failure report, its
read-only reconciliation, and a fresh output report. A consumed output path
cannot be reused. This avoids inventing another approval phrase for each
implementation fix while preserving reconciliation, origin binding, and the
final-submission boundary. The visible browser pauses for five seconds before
closing. A later stage is not accepted until its live outcome is confirmed.

The corrected live attempt passed on 8 October: 10 input answers verified,
two required button-choice controls verified, one Continue, and the
`My Experience` heading and stable field metadata observed. No document was
uploaded and no application submitted by this gate. The next implementation
step is the experience/document stage; repeated Month/Year fields must be
bound within their start/end-date groups rather than by labels alone.
