# AI job search and autonomous application roadmap

Approved programme: 19 December 2026. Target branch: `codex/ai-job-search-2026-12-19`.

The programme uses the existing ATS core, the normalized tracking contract, the
approved bilingual CVs and the current search policy. Historical phases and gate
reports remain evidence of their original scope. The programme phases below are
distinct from the earlier ATS implementation phases.

## Baseline inventory

| Capability | Baseline at 243a35f and Phase 0 policy reconciliation | Remaining acceptance |
| --- | --- | --- |
| ATS core, SQLite, adapters, authorization and checkpoints | Implemented; existing unit and browser fixture checks | Generalized live ATS acceptance and bounded campaign quotas |
| CDPQ Workday R04871 | Confirmed single submission and capture on 8 October | Preserve evidence; no repeat submission |
| Greenhouse and SuccessFactors | Adapters and fixtures | Real controlled pilots and cross-platform recovery |
| Current candidate sources | Bilingual canonical PDFs, validated manifest, ATS projection, evidence catalogue | Private local migration, structured interviews and answer registry |
| Search policy | Approved US then France, AI/software roles, salary policy v9 reconciled in Phase 0 | All objective gates enforced by coordinator; salary, employer and location gates need executable coverage |
| Normalized tracking | Nine application records, seven confirmed with completed capture and two in progress | Ranked queue write path and deletion marker; preserve historical records |
| Account integrations | 1Password CLI and Outlook Graph verification code; connected Gmail and Outlook for tracking | Verify persistent connection health and recovery, supported LinkedIn integration |
| Cover letter | Existing evidence selector, validation and format rules | Source resource collection, input gap interview and PDF generation |
| Mailbox reconciliation | Implemented ledger, per-provider cursors, periodic automation | Skill integration and integration acceptance |
| Search and application orchestration | Existing local job application skill, individual ATS paths | Versioned/discoverable skills, two-worker discovery, resumable queue and pilot helper |
| QA | Existing unit tests, registry checks and browser fixture smokes | Full non-interactive end-to-end suite and real-provider acceptance |

See [legacy ATS acceptance gates](PHASE_5_IMPLEMENTATION_AND_ACCEPTANCE.md),
[confirmed CDPQ evidence](PHASE5_SINGLE_SESSION_ROADMAP.md),
[candidate source history](CANDIDATE_UPDATE_2026-10-09.md),
[tracking contract](JOB_TRACKING_COLLECTION_RULES.md) and
[mailbox tracking](MAILBOX_TRACKING.md). The confirmed CDPQ result establishes
one live workflow; completion of all cross-platform legacy gates is still open.

## Approved programme

| Phase | Deliverable | Acceptance gate |
| --- | --- | --- |
| 0 | Reconcile existing project, README, architecture, governing instructions and policy | Independent plan/completion review, baseline regression, verified PR merge |
| 1 | Candidate profile and job-search-criteria skills | Validated private facts, bilingual projection, user gap interview and policy consistency |
| 2 | Question registry and durable answer/resumption hook | Scoped reuse, conflict handling and exactly-once resumption |
| 3 | Account connectors and automatic ATS account skill | Persistent authorized identity, exact origin, provider recovery and secret-free evidence |
| 4 | Search/evaluation agents and queue | Eligible ranked results, evidence, objective gates, cross-source deduplication and deletion marker |
| 5 | Resume and cover-letter knowledge bases and skills | Verified professional sources, candidate evidence, language and PDF checks |
| 6 | Apply/start-applications and capture | Maintain checkpoints, per-entity/daily campaign limits, one-use submission and safe capture |
| 7 | Track skill and existing scheduled tracking | Idempotent provider reconciliation and confirmed outcomes |
| 8 | Full non-interactive QA | All end-to-end scenarios plus independent acceptance review |
| 9 | Ten-application assisted Playwright pilot | Ten genuine eligible applications, varied forms, verifiable confirmation, captured answers |
| 10 | Bounded autonomous campaign | Reviewed explicit mandate, controlled cross-ATS live acceptance, safe recovery and verified outcomes |

Phase 0 is under review until its PR is merged. Later phases are planned, with
existing implementation reused as identified above. Each phase has a bounded
plan, independent readiness review, implementation, independent QA and
completion review, scoped commit/push, CI and reviewed PR before advancement.
The programme must not mark the legacy live gates complete without evidence.

The active search policy is
[`linkedin_search_criteria.yaml`](../recherche_emploi/config/linkedin_search_criteria.yaml),
with the [generated search strategy](JOB_SEARCH_STRATEGY.md),
[qualification policy](../config/JOB_QUALIFICATION_POLICY.md) and
[role queries](../recherche_emploi/config/job_search_keywords.json). US first,
France second; 0–3 years, full-time, 30 days, two verified skills and all mandatory
requirements; annual base salary or range maximum at least USD 120,000 equivalent,
or undisclosed. Check employer restrictions, actual location, work authorization
and sponsorship, and at most two confirmed submissions per legal entity.
Search alone only prepares the queue. The versioned policy is authoritative for
search preferences; the existing tracked candidate file's historical preference
copy is pending private-profile migration in Phase 1. Do not republish private
candidate evidence merely to reconcile that redundant copy.

## Roles and skills

Each agent is given goal, role, inputs, allowed tools, constraints, structured
outputs and acceptance checks. The coordinator is the software architect and
workflow manager. Job search delegates exactly two specialized agents:
a professional online researcher gathers active official postings and evidence;
a technical recruiter evaluates the full policy against verified profile facts.
Both report to the coordinator, which validates policy version, identity and
evidence, persists the decision, and ranks all eligible offers.

Additional roles are the resume/cover-letter expert, ATS application specialist,
recruitment tracking specialist, independent QA automation engineer and
independent senior software reviewer. Skills will be versioned and installed in
Codex with entrypoints `job-search`, `job-search-criteria`, `candidate-profile`,
`resume`, `cover-letter`, `apply`, `start-applications`, `track`,
`question-registry`, `auto-create-account`, `connect-accounts` and
`pilot-helper`. See [architecture](ATS_AUTOMATION_ARCHITECTURE.md).

## QA acceptance

Run the existing regression suite and affected contract checks at every phase.
Tests use synthetic data, controlled ATS fixtures in headless Playwright and
isolated provider adapters. Run GitHub Actions on changes to workflows, skills,
policies, contracts and implementation. QA reports reproduce defects, rate
severity, bind evidence to a revision and retest fixes; no live capability is
claimed from a simulated test. Include main and failure cases:

| Test | Scenario and required result |
| --- | --- |
| E2E-01 | Multi-source search, all gates, ranking, application, confirmation and mailbox outcome |
| E2E-02 | Missing mandatory question pauses; user validation makes the application resumable |
| E2E-03 | Multiple applications awaiting a scoped answer resume once each |
| E2E-04 | Duplicate sources map to one canonical offer |
| E2E-05 | Remove eligible queued offer; dedup marker prevents rediscovery |
| E2E-06 | Interrupt and restart from verified checkpoint |
| E2E-07 | Ambiguous submission locks for read-only reconciliation; no retry |
| E2E-08 | Credential outage, expired connection, wrong identity and recovery |
| E2E-09 | Invalid, depleted or revoked authorization blocks mutation |
| E2E-10 | Concurrent workers preserve single final action and campaign caps |
| E2E-11 | Duplicate, ambiguous and out-of-order employer responses reconcile safely |
| E2E-12 | Changed profile and policy trigger relevant revalidation |
| E2E-13 | Wrong-language, missing, inconsistent-hash or malformed document blocks upload |
| E2E-14 | Interrupted answer hook recovers and updates each waiting application idempotently |

Add coverage for salary boundary/currency/unknown, outdated postings, pagination,
approximate LinkedIn results, mandatory skills and sponsorship, conflicting answers
and question paraphrases, conditional form controls, changed layouts, CAPTCHA/MFA,
account creation ambiguity, provider pagination, secrets and exact-origin isolation.
Live tests separately demonstrate authorized provider behavior. The assisted pilot
uses ten genuinely eligible, varied offers; records are saved only with actual
confirmation evidence. A later bounded campaign requires an explicit active mandate.

## Project history and deferred work

The earlier roadmap is retained in Git at revision 243a35f and the dated
phase reports remain unchanged. The separate historical outreach campaign,
optional future analytics, certifications and Supabase exploration remain outside
the approved programme's immediate implementation. Local candidate storage is
the current choice; a future database migration requires its own approved scope.
