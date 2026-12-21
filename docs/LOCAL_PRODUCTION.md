# Local production and recovery

The designated Windows checkout is the local `AI_Application` project directory. The current integration branch is `codex/ai-application-restored`. Use Python 3.12 for the CI-supported environment. Confirm available Python versions and read the [local security setup](PHASE_4_SETUP.md) for credential provider enrollment.

## Release and deploy

1. Ensure the PR is merged and all required CI jobs pass for the commit being tagged.
2. Create and push an annotated release tag on that exact commit, e.g. `git tag -a v0.4.0-governance.1 <sha> -m "Verified governance release"`, then `git push origin <tag>`. Record CI URL and SHA with the GitHub release.
3. Prepare an isolated checkout (`git worktree add --detach <destination> <tag>`). Create a private virtual environment using Python 3.12, then install `python -m pip install -e ".[phase4,governance]" -r requirements.txt` and `python -m playwright install chromium`. Record the resolved environment with `python -m pip freeze` in the private deployment log. The current dependencies have version ranges; retain the resolved list for reproduction.
4. Run `python scripts/project_health.py --ref <tag>` from the exact checkout. Execute the CI-equivalent validators. Verify actual automation and MCP targets against the intended checkout and private runtime locations, using read-only inspection. Existing schedules must not be changed inadvertently.
5. Record release tag, exact SHA, Python/package versions, health results, and date in the release and local deployment log. Pause active workers before authorized production cutover and ensure the runtime schema is compatible.

## Recover a release

Use `git show <tag>` and the referenced CI results. Inspect an isolated worktree of the known revision before switching production. Preserve current uncommitted changes and private state. Use a reviewed revert PR to correct shared branch history. If a downgrade cannot safely read the current database, recover from an appropriate backup in isolation and reconcile historical external effects.

## Private backup and restore

Run from the repo with the optional governance dependency installed. Use a protected directory outside public Git, ideally with a second protected copy outside the machine. Pause runtime writers for a consistent multi-file snapshot. One backup includes the SQLite database (consistent SQLite snapshot), known private answer files, mailbox sync, private recruiter source CSV and capture receipt files when present. Credentials, tokens, browser profiles, authentication caches and arbitrary files are excluded. Review the allowlist when new durable storage is added.

```powershell
python scripts/private_backup.py backup --runtime <runtime-path> --output <protected-path>/snapshot.aib --ref <tag-or-sha>
python scripts/private_backup.py restore --input <protected-path>/snapshot.aib --destination <new-isolated-recovery-directory>
```

The tool prompts locally for a password, uses a random salt and authenticated encryption, validates the SQLite schema and file hashes, and restores only to a new directory. Keep the password in 1Password or equivalent and recover provider accounts independently. Keep daily backups for 14 days and weekly backups for 8 weeks as an initial retention policy; protect and verify at least one off-machine copy. Check recovery after releases and periodically. Record timestamp, release, schema and verification without revealing contents or password.

Recovered data is quarantined beneath the new directory, marked for reconciliation, with pending/approved standalone and authentication approvals expired and active/pending campaign mandates revoked. Reconcile confirmed and ambiguous submissions against employer evidence and mailbox history, reconcile pending capture receipts and tracking events, review schema compatibility, and obtain new authorizations before any live workflow can use recovered state. Never point production automation at the quarantine directory or overwrite the active runtime during the drill.

If a backup is damaged, the password is wrong, the schema is unsupported, or the destination already exists, stop and retain the original state. Record only non-sensitive failure evidence.

Search recovery includes a consistent SQLite snapshot of `private/search/search.sqlite3`, editable catalog and normalized skills files, explicitly named per-run reports, refusal rule proposals and trace logs, approved plan snapshots and approval metadata, acceptance records and historical visual evidence manifests. Temporary screenshots, videos, presentation indexes, browser session material and arbitrary files are excluded. Visual media is intentionally not restored; retained manifests and test receipts provide the audit trail. Current verification uses Markdown and original logs, without generating new media. The recovered search database remains under the isolated quarantine path, and any interrupted search must be reconciled before resuming execution.