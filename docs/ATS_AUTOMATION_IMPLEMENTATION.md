# ATS Automation Implementation

## Current milestone

Phase 1 is implemented as a dependency-light Python 3.12 package. It establishes
the persistent local workflow model and the safety boundaries needed before adding
browser, password-manager, mailbox or ChatGPT integrations.

Implemented capabilities:

- deterministic job keys compatible with the existing CSV and JSON registry;
- idempotent import of the existing JSON registry into local SQLite state;
- append-only application events and explicit application states;
- reusable ATS account metadata that stores only a password-manager alias;
- reusable field-pattern statistics keyed by ATS, employer domain, label, type and
  the complete option-list hash;
- recursive secret detection before JSON payloads reach SQLite;
- short-lived, job-specific and single-use submission approvals;
- a conservative ATS adapter protocol that separates inspect, fill, validate,
  submit and reconcile;
- a CLI and standard-library test suite suitable for CI.

## Local quick start

Use Python 3.12 or newer from the repository root:

```bash
PYTHONPATH=src python -m ats_automation --db runtime/ats_automation.db init-db
PYTHONPATH=src python -m ats_automation --db runtime/ats_automation.db \
  import-registry --path data/job_application_registry.json
PYTHONPATH=src python -m ats_automation --db runtime/ats_automation.db list
PYTHONPATH=src python -m ats_automation --db runtime/ats_automation.db validate-store
```

Install the local CLI if preferred:

```bash
python -m pip install -e .
ats-automation init-db
```

Run tests without downloading dependencies:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Submission gate

The core deliberately separates four actions:

1. `request-approval` moves a fully prepared job to `approval_pending` and creates
   a short-lived request.
2. `approve` records the user's decision for that exact request.
3. `begin-submission` consumes the approval once and moves the job to `submitting`.
4. `confirm-submission` requires an evidence reference before recording `submitted`.

A generic transition cannot enter `submitting` or `submitted`. An adapter must use
the gated operations and reconcile an ambiguous browser result before retrying.

## Storage boundary

The SQLite file lives under `runtime/` and is ignored by Git. GitHub keeps code,
schemas, policies and the existing sanitized CSV and JSON history. The password
manager will hold login secrets. A future Outlook verification broker will return
only completion status to the workflow core.

Never pass passwords, verification codes, reset links, magic links, cookies or
tokens to the CLI. The secret guard rejects known secret-bearing field names and
common token formats as defense in depth.

## Next milestone

Phase 2 will implement the eligibility engine and fixture-tested Greenhouse and
SuccessFactors adapters. The first live pilot will prepare forms without submitting
and will require explicit approval before any account creation or final application.

