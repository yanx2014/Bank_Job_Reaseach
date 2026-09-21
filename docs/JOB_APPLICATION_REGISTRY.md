# Job application registry

This registry is the duplicate-prevention layer for the job-search workflow. It records every offer that has been screened, skipped, blocked, started or submitted.

## Files

- `data/job_application_registry.csv` is the human-readable source of truth.
- `data/job_application_registry.json` is the synchronized machine-readable mirror.
- `config/job_application_registry.schema.json` defines the JSON contract.
- `scripts/job_registry.py` checks, validates and updates the registry.

Never store passwords, authentication codes, cookies or other secrets in these files.

## Identity and duplicate rules

Each offer has one immutable `canonical_key`:

- LinkedIn offer: `linkedin:<LinkedIn job ID>`.
- Offer without a stable source ID: `fingerprint:<normalized company>|<normalized title>|<normalized country>`.

Before opening or analyzing any offer, check its key:

```bash
python scripts/job_registry.py check --source LinkedIn --source-job-id 4296070842
```

For an offer without a source ID:

```bash
python scripts/job_registry.py check \
  --company "DV Trading" \
  --title "Junior Trading Operations Analyst" \
  --country "United Kingdom"
```

Exit code `0` with `NEW` means the offer is not registered. Exit code `10` with `MATCH_EXISTING` or `BLOCK_ALREADY_SUBMITTED` means it already exists. A `BLOCK_ALREADY_SUBMITTED` record must never be submitted again. Resume the existing record for `form_in_progress` or `awaiting_approval`; do not create a second row. Other matched states must be reviewed from the saved decision instead of reanalyzing the offer from scratch.

## Update workflow

1. Run `check` before opening an offer.
2. Insert or update the record immediately after screening.
3. Change the same row to `form_in_progress` when an application begins.
4. Change it to `awaiting_approval` when the form is ready.
5. Change it to `submitted` only after final submission is confirmed.
6. Store the UTC submission timestamp and short confirmation evidence.
7. Validate the complete registry before committing.

To upsert one complete record from a JSON object containing every registry field:

```bash
python scripts/job_registry.py upsert --record-json /path/to/record.json
python scripts/job_registry.py validate
```

To rebuild the JSON mirror after an intentional CSV edit:

```bash
python scripts/job_registry.py sync
python scripts/job_registry.py validate
```

The script refuses duplicate `record_id` or `canonical_key` values and refuses to downgrade a submitted application to a non-submitted state.
