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

## Fresh-from-first-page iterations (2026-10-08)

The user's newer instruction supersedes checkpoint-based continuation: every
new live iteration must enter through **Apply Manually** and start at **My
Information**. Never use **Use My Last Application** or treat old runtime
reports as evidence that fields are already complete.

`scripts/phase5_cdpq_fresh_iteration.py --report <fresh-output-name>
--authorized-fill` implements this entry. It uses a new non-persistent browser
context, reads only the reviewed candidate profile as its answer source, and
classifies the current DOM. A server-restored draft is navigated back to its
first page, not deleted or duplicated. Verified facts are assigned again and
read back; unknown populated optional fields are not erased. Output report
names must be new and start with `phase5_workday_cdpq_fresh_`.

The first-page heading alone is not readiness evidence: Workday can render it
before its actual controls. The runner waits for the complete stable layout.
An observed load-error page is handled according to its instructions; under
the user's explicit fallback authorization, an instruction-free load failure
may receive one reload before any application write or Continue. Instructions
to wait or contact support stop this recovery. It never repeats an ambiguous
application mutation and never clicks final Submit. Network diagnostics retain
categories/statuses only, not request URLs, headers, bodies, or console text.

The current fresh runner supports first-page fill and one intermediate
Continue, then inventories My Experience. Completing later pages and stopping
at Review remains required work, not a claimed outcome of this runner. The
five-second pause before closing the browser is preserved.

The fresh live iteration subsequently passed: the ATS displayed a load error
with a reload instruction, one reload restored the form, all ten planned
answers were read back, and one Continue reached My Experience. This verifies
the recovery of that observed loading failure, not a claimed backend root
cause for every HTTP error.

The optional `--through-experience` extension reads the four employer/title/
date records from the verified knowledge base, binds repeated dates within
each individual entry, and uploads the canonical English Resume. Its offline
Chromium regression covers repeated entries without duplicate additions,
scoped Month/Year inputs, and explicit upload-completion readback. A live
result for later pages is still required before claiming application readiness.

The subsequent live run verified all four experience entries, confirmed the
Resume upload, and clicked the second intermediate Continue once. Same-session
read-only evidence shows **Application Questions**, with four required
button-based choices and no visible HTML text input. The old input-only
readiness check therefore raised a false failure after the transition. It now
includes button-based question controls and records the observed stage before
waiting for complete readiness.

Segmented Workday dates require keyboard entry and final composite readback.
The live checks found that a previously verified month can change after the
year is committed. The runner reconciles the observed numeric month using
single native spin-control increments, checks each exact increment, and then
rechecks both month and year. No uncertain keystroke is blindly repeated.

Three application questions require the user's own answers: prior awareness
of the employer pledge, whether it influenced the decision to apply, and
optional AI-screening consent. They must not be inferred. No final submission
has occurred; reaching Review remains pending those answers and later gates.

The user subsequently supplied the three answers. They are stored only in
the ignored local `runtime/private/cdpq_question_answers.json`, scoped to this
origin and requisition; AI consent is not generalized to other employers.

The user's newer source correction is authoritative: experience **titles,
locations and descriptions must be copied from the canonical Resume**, not
enriched from LinkedIn or the knowledge base. Run
`scripts/phase5_cdpq_resume_source.py --extract` with the PDF-capable runtime.
It extracts four entries (four locations, two descriptions present in the PDF)
without printing personal values, and binds the private extraction to the
actual PDF hash. The live runner rejects a stale extraction. Prior saved
experience titles are not final evidence; the next fresh iteration must replace
them with the PDF source text under the latest title rule below. Descriptions
absent from the PDF stay empty.

User correction of 8 October 2026: in both French and English, a form job title
is only the CV title text **before the first comma**, with surrounding whitespace
removed. Do not append the qualification after the comma, translate the title,
or change the canonical PDFs. Locations and descriptions retain their complete
CV text. Private extractions carry a versioned title policy; the runner rejects
old extractions and titles that still contain a comma.

The following fresh live iteration verified all four CV-derived experience
entries with that title rule, replaced/re-uploaded the canonical Resume, and
reached Application Questions after two intermediate Continues. Two answers
were verified; the third choice click did not pass the immediate readback.
No third Continue or final Submit occurred. A subsequent read-only session
returned to My Information and performed no application writes or Continue;
it could not confirm persistence of the third choice.

The question handler now waits for two stable readbacks after one choice click,
without another click, and rechecks all four answers before Continue. Offline
Chromium tests cover delayed dropdown updates and exactly one click per answer.
This fixes a verified timing weakness in the code, but the closed live session
does not establish that timing was the sole cause of its third-choice mismatch.

The untruncated AI consent statement additionally discloses use of de-identified
personal information by providers to improve their tools. That material clause
was absent from the initial question presented to the user. The user has been
asked whether to maintain consent; **Review remains pending that answer**.
`--to-review` now requires the corresponding explicit scoped acknowledgement
in the ignored private answers file. No consent response is published in Git.
When authorized and successful, this mode keeps Review open and never clicks
Submit. A normal user closure does not invalidate the successful checkpoint.

The user then established reusable defaults on 8 October 2026: optional
non-factual consent/preference questions default to `No`; promotional offers
are rejected; mandatory conditions and required acknowledgement checkboxes use
`Yes` after their label is read. Required status alone never determines a
factual, eligibility, legal-declaration, work-authorization, sponsorship,
diversity, or disability answer. These scoped policies and the post-application
capture rule are versioned in `profile/job_application/reusable_form_answers.csv`.
For this application, the complete optional AI consent is therefore `No`; its
private record includes the reviewed full-scope marker and remains ignored.

The next fresh live iteration passed the complete supervised path. After one
instruction-compliant reload before application writes, it replayed and read
back My Information, verified all four canonical-CV experience entries,
replaced/re-uploaded the canonical Resume, verified all four Application
Questions under the new defaults, and reached Review. The final Submit control
was observed exactly once and was not clicked; `application_submitted` remains
false. The browser remains open for the user's final review.

The verified question-control cause was not authentication: the optional AI
consent exposes three verbose choices rather than exact `Yes`/`No` labels. The
runner now classifies only explicit consent and explicit non-consent wording,
requires one unique semantic match, waits for two stable readbacks after one
selection, and blocks neutral or unknown choices. Tests cover the three-choice
control and preserve the no-Submit boundary.

User correction of 8 October 2026: the Languages section is mandatory by
candidate policy on every application, even when the ATS marks it optional.
Always add French and English. Do not volunteer `B2` or TOEIC; use `B2` only
when a CEFR A1-C2 level is explicitly required. A live structure inventory
showed that CDPQ instead requires qualitative Spoken comprehension and Written
comprehension choices (`Beginner`, `Intermediate`, `Advanced`, `Expert`) plus a
fluent checkbox. The reviewed deterministic mapping is French `Expert` and
English `Advanced`, fluent for both; no CEFR value or score is sent.

The subsequent fresh live iteration verified two separate language entries,
all four canonical-CV experience entries, the Resume and all four Application
Questions, then returned to Review. The final Submit control was observed but
not clicked, and the browser remains open for the user's review.

## Confirmed submission and mandatory capture (2026-10-08)

Later user corrections superseded the four-entry experience snapshot: ATS forms
now use only the two canonical records retained in
`profile/job_application/canonical_experience_records.csv`. The final reviewed
CDPQ application used those two records, both required language entries and the
canonical English Resume. The user then authorized final submission. Workday
displayed an explicit confirmation and the safe report recorded one final action,
`application_submitted=true` and `submission_confirmation_observed=true`.

The confirmed result is now reconciled into the normalized tracking CSVs: one
offer, one current application, one append-only event and one uploaded document.
The CDPQ offer is blocked as already submitted by the normalized duplicate check.

All future submission channels must execute
`scripts/post_application_capture.py` before the run can be considered complete.
The applications contract rejects a confirmed submission unless
`post_application_capture_status=complete`. A capture failure never authorizes a
second submission; it is reconciled idempotently from the secret-free receipt or
safe confirmation report. The complete CSV inventory and conditional update rules
are versioned in `config/post_application_capture_contract.json`.

Automatic GitHub synchronization is now part of that completion gate. The
capture starts only from a clean configured Phase 5 branch and exact remote,
stages only allowlisted CSV paths, creates a scoped automatic commit, pushes
without force, fetches again, and requires the remote SHA to match local HEAD.
An interrupted push can be resumed only for a locally pending automatic capture
commit whose subject and changed paths pass the same allowlist. Foreign working
tree changes, unreviewed local commits, or diverged history fail closed and never
trigger another ATS submission.

## Réconciliation approuvée du 9 octobre 2026

La soumission CDPQ et sa capture restent confirmées ; le hash du Resume envoyé
est conservé dans application_documents.csv. La mise à jour actuelle remplace
les CV actifs après validation visuelle, crée le profil bilingue et la projection
ATS, réconcilie les preuves et la rédaction, privatise les deux CSV approuvés
et exige la capture isolée avec synchronisation GitHub. Aucun nouveau pilote
live n'est requis pour cette mise à jour. Voir CANDIDATE_UPDATE_2026-10-09.md.
