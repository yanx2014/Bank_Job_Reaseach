# Governance acceptance report

Baseline: `0aa66158c58bf0d0f6873d63a63674f7dcf4d9d5` on `codex/ai-application-restored`.

Independent plan review approved the design subject to preserving ATS safety rules, limiting backup to durable state, isolating recovered state, checking CI, avoiding broad audit exports and recording exact versions.

Baseline verification: 307 tests passed, plus registry validation, candidate-source validation, cover-letter evidence coverage, tracking validation and search policy validation. Initial local runs had eight synthetic Git fixture failures from injected site-specific Git configuration; the rerun removed that configuration for the synthetic test subprocesses only.

## Implementation results

Change record: [issue #3](https://github.com/yanx2014/Bank_Job_Reaseach/issues/3).

| Check | Result | Evidence |
|---|---|---|
| Baseline regression | PASS | 307 tests on Windows Python 3.14 |
| Governance focused suite | PASS | 7 tests on Windows (also independently rerun) |
| Full regression | PASS | 314 tests in 35.135 seconds |
| Project source health | PASS | Documentation links and all five policy/data validators |
| Encrypted recovery | PASS | Synthetic SQLite and private-file round trip, WAL source, tampered backup and wrong password, unsupported schema, existing destination, unsafe archive names |
| Authorization recovery | PASS | Active mandate revoked, pending/approved standalone and authentication approvals expired, consumed status preserved, source unchanged |
| Independent plan review | PASS | Approved with safeguards |
| Independent code review and QA | PASS | Findings on Windows SQLite cleanup, WAL snapshots, archive path containment, CI triggers and approval coverage resolved; independent re-review reported no blockers |

Commands: `python -m unittest discover -s tests -p test_project_governance.py -v`; `python -m unittest discover -s tests -q`; `python scripts/project_health.py`. The test subprocesses used `PYTHONPATH=src` and omitted unrelated injected site-specific Git configuration. Source health verifies current knowledge and validation contracts. GitHub CI, exact release health and production deployment evidence are recorded in the associated PR/release when available.

Synthetic test scope: no real applications, credentials, mailboxes or production state mutated. Actual provider enrollment, automation target verification and live runtime restoration are separate operational checks.
