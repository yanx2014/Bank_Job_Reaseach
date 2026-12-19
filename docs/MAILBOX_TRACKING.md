# Mailbox application tracking

Approved 19 December 2026. Gmail and Outlook are read-only sources. The scheduled
Codex task searches and classifies messages using the connected mail tools;
`scripts/mailbox_tracking.py` applies validated metadata to the durable ledger.
Applications are never submitted or replied to by this workflow.

## Run sequence

1. Run `python -m scripts.mailbox_tracking plan` from the repository root.
   Search both mailboxes from the returned independent cursor windows, including
   the 72-hour overlap. Paginate every search and respect provider retry delays.
   Search known recruiters and ATS senders, company/role/requisition terms,
   English and French application status phrases, and confirmed outbound job
   applications in Sent folders. Exclude newsletters, alerts, education,
   drafts, account verification messages and generic prospecting.
2. Read the actual message meaning, including quoted history only when useful
   to establish identity. Prefer employer/ATS sources and distinguish a genuine
   rejection or position closure from an acknowledgment bearing a generic
   subject. Never follow verification or personalized action links.
3. Hash the exact provider message ID with SHA-256 using the string
   `provider:message_id`. Hash thread IDs using `provider:thread_id`.
   Prepare a local JSON batch inside `runtime/private/` with only these hashes,
   timestamps, normalized job identifiers and event classification. Do not
   write message bodies, URLs from mail, contact details, account data or raw IDs.
4. Execute `python -m scripts.mailbox_tracking apply --input runtime/private/mailbox_batch.json`.
   Inspect the report for changes, alerts, duplicates and review entries.
   Failed/incomplete scans never advance that provider's cursor. A weekly scan
   covers the previous 30 days, and sets `weekly_complete` only if both providers
   completed every query. A normal scan covers the plan windows.
5. After the first completed run of each local day, execute
   `python -m scripts.mailbox_tracking sync`. The command commits only
   `data/job_tracking/mailbox_tracking.json`, `applications.csv` and
   `application_events.csv` in the same directory and push to the approved
   metadata-only branch (the repository is public). If the remote moved, fetch and reconcile without overwriting
   unrelated changes. Verify the remote commit; retain pending local changes if
   sync fails. Never commit the temporary batch or other local modifications.

## Batch contract

```json
{
  "observed_at": "2026-12-19T12:00:00Z",
  "scans": [
    {"provider": "outlook", "from_utc": "2026-12-16T12:00:00Z", "to_utc": "2026-12-19T12:00:00Z", "complete": true}
  ],
  "observations": [
    {
      "provider": "outlook",
      "message_sha256": "<64 lowercase hexadecimal characters>",
      "thread_sha256": "<optional 64 lowercase hexadecimal characters>",
      "at": "2026-12-19T11:00:00Z",
      "type": "interview",
      "company": "Example Company",
      "role": "Applied AI Engineer",
      "requisition_id": "REQ-123",
      "verified_sender": true,
      "classification": "confirmed",
      "interview_at": "2026-12-22T14:00:00Z"
    }
  ],
  "weekly_complete": false
}
```

Omit unavailable identifiers; a verified application_id may be supplied only
when the evidence identifies that application. Dates must include a timezone.
An event without role/requisition or known thread remains in review. New
identifiable applications are recorded in the ledger even while their public
vacancy URL remains unknown. The ledger links to canonical application rows when
exact identity can be established. Status transitions preserve submission
confirmation separately from outcomes, prevent older responses from undoing
newer ones, and flag conflicting terminal outcomes. Employer silence after 30
days is no_response, never rejection, and is applied only after recent successful
scans of both mailboxes. A later substantive response can reactivate such a row.

An open review item can be resolved through a batch `resolutions` entry with
`message_sha256`, `action` (assign or ignore), `tracking_id` for assignment,
and `user_confirmed: true`, only after the user verifies the identity and
decision. A conflicting terminal outcome still requires separate reconciliation.

Each scan reports new interviews, assessments and job offers immediately to the
user; the daily reconciliation is a concise status summary. Existing incomplete
applications are not completed automatically. The three-hour automation does
not modify email, send replies or submit applications.
