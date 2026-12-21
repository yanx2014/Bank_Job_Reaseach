# Engineering workflow

## One source of change history

Use GitHub issues for requirements and defects, PRs for the implementation and verification, and annotated Git tags for released source. Start with the issue template. Include the issue number in branch/PR descriptions, link any enduring design decision, identify affected interfaces and evidence, and record the exact tested commit and deployed release. Use the PR timeline for review evidence; do not duplicate it in a second project tracker. Keep private operational information out of public GitHub.

## Risk-based gates

| Risk | Examples | Required verification |
|---|---|---|
| Routine | Documentation corrections, narrow refactoring with preserved interfaces | Scoped branch and PR, focused checks and complete CI, clean diff |
| Substantial | Changed eligibility, workflow, interfaces, persistence, security, deployment, architecture | Written design/plan, independent plan review, focused QA and regression, independent completion/code review, passing CI and recovery consideration |
| External mutation | Real submission, account changes, live outreach, destructive production recovery | Substantial gate plus existing scoped authorization and live acceptance rules |

Classify before editing, raise the risk level when scope changes, resolve blockers before merging. Existing ATS submission, evidence, approval and reconciliation policies apply throughout. Independent agent reviews document actual findings; GitHub review status must accurately represent the review performed.

## Delivery sequence

1. Open an issue describing the requirement, risk and acceptance evidence. Link durable decisions in [decisions](decisions/README.md) if needed.
2. Start a scoped branch from the current target branch. Record the base commit and inspect current rules and tests.
3. Build, run relevant targeted checks and the complete suite in CI. Use fixtures for state-changing tests.
4. Link issue, decisions, checks, and recovery notes in a PR. Resolve blocking review findings. Merge into the active integration branch after checks and required reviews.
5. For a release, tag the exact verified commit and record deployment and read-only health results in the release/issue. See [local production](LOCAL_PRODUCTION.md).
6. Maintain the issue trail for incidents and changes. Record corrective work via a new issue and PR.

## Retrieval

Use README and the handbook to locate current requirements and interfaces. Search GitHub issues and PRs by change ID or keyword. For code history use `git log -- <path>`, `git blame <path>`, `git show <sha>` and `git log --all --grep=<issue>`. For previous releases use `git tag --list` and `git show <tag>`. Keep decisions linked from the index and their originating issue. Restore in an isolated checkout first. For runtime state use the documented private backup procedure.

## Approved Plan-mode records

Maintain project-scoped plan files and approval revisions under `runtime/private/plan_history/`. Use `docs/plans/` for public-safe summaries and artifact manifests linked to issue, commit, PR and release evidence. Record actual changes and verification outcomes using Markdown, original test-output logs, manifests and traces. No new visual proof is generated. Existing registered temporary visual evidence expires after 24 hours on the next project run; preserve durable historical capture metadata and test results.
