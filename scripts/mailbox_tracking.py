"""Reconcile classified, metadata-only mailbox observations into application state.

The scheduled Codex task reads the connected mailboxes and supplies observations.
This module handles durable identity, transitions, idempotency and CSV projection.
It never contacts employers, reads credentials or stores message bodies.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from scripts import job_tracking as tracking

ROOT = Path(__file__).resolve().parents[1]
POLICY = "config/mailbox_tracking_policy.json"
HASH = re.compile(r"^[0-9a-f]{64}$")
ACK = {"sent_application", "submission_acknowledgment"}
RESPONSE = {"assessment", "interview", "interview_rescheduled", "rejection",
            "position_closed", "offer", "hired", "withdrawn"}
PROGRESS = {"awaiting_response": 1, "no_response": 1, "assessment": 2, "interview": 3,
            "interview_scheduled_outcome_unknown": 3, "offer": 4, "hired": 5}
TRANSITIONS = {"assessment": "assessment", "interview": "interview",
               "interview_rescheduled": "interview", "rejection": "rejected",
               "position_closed": "position_closed_without_review", "offer": "offer",
               "hired": "hired", "withdrawn": "withdrawn"}
ACCEPTED_KEYS = {"provider", "message_sha256", "thread_sha256", "at", "type",
                 "company", "role", "requisition_id", "application_id",
                 "verified_sender", "classification", "interview_at"}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def iso(value: str) -> datetime:
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("timestamp_must_have_timezone")
    return dt.astimezone(timezone.utc)


def normalized(value: str) -> str:
    return tracking.slugify(value or "")


def identifier(company: str, role: str, requisition_id: str = "") -> str:
    return "mailapp-" + digest("|".join(map(normalized, (company, role, requisition_id))))[:24]


def read_tables(root: Path, contract: dict) -> dict:
    return {name: tracking.load_csv(root / spec["path"], spec["headers"])
            for name, spec in contract["files"].items()}


def seed(root: Path, policy: dict, tables: dict) -> dict:
    source = load_json(root / policy["source_snapshot"])
    ledger = {"schema_version": "1.0.0", "records": [], "review_queue": [],
              "cursors": {}, "processed": [], "last_daily_sync": None,
              "last_weekly_scan": None}
    for old in source["records"]:
        record = dict(old)
        record["tracking_id"] = identifier(old["company"], old["role"], old.get("requisition_id", ""))
        record["events"] = record.pop("evidence", [])
        record["thread_hashes"] = []
        record["interview_keys"] = []
        if record.get("interview_date"):
            record["interview_keys"].append(record["interview_date"])
        if record.get("interview_count"):
            record["interview_count"] = int(record["interview_count"])
        record["last_event_at"] = max((x["at"] for x in record["events"]), default=None)
        ledger["processed"].extend(x["reference_sha256"] for x in record["events"])
        ledger["records"].append(record)
    for old in source["unassigned_events"]:
        ledger["processed"].append(old["reference_sha256"])
        ledger["review_queue"].append({"event": old, "reason": "role_unspecified", "state": "open"})
    ledger["processed"] = sorted(set(ledger["processed"]))
    merge_canonical(ledger, tables)
    return ledger


def merge_canonical(ledger: dict, tables: dict) -> None:
    """Include new ATS submissions, and link exact provisional records when possible."""
    offers = {item["offer_id"]: item for item in tables["job_offers"]}
    for app in tables["applications"]:
        offer = offers[app["offer_id"]]
        matches = [r for r in ledger["records"] if r.get("application_id") == app["application_id"]]
        if not matches:
            matches = [r for r in ledger["records"]
                       if normalized(r["company"]) == normalized(offer["company_name"])
                       and normalized(r["role"]) == normalized(offer["job_title"])
                       and not r.get("application_id")
                       and (not r.get("requisition_id") or not offer.get("ats_requisition_id")
                            or r["requisition_id"] == offer["ats_requisition_id"])]
        if len(matches) > 1:
            continue
        if matches:
            record = matches[0]
        else:
            record = {"tracking_id": identifier(offer["company_name"], offer["job_title"], offer.get("ats_requisition_id", "") or app["application_id"]),
                      "company": offer["company_name"], "role": offer["job_title"],
                      "status": app["outcome_status"] if app["is_applied"] == "true" else "incomplete_unsubmitted",
                      "events": [], "thread_hashes": [], "interview_keys": [],
                      "last_event_at": app.get("response_received_at") or None}
            ledger["records"].append(record)
        record.update(application_id=app["application_id"], offer_id=offer["offer_id"],
                      canonical_intake_status="linked")
        if offer.get("ats_requisition_id"):
            record["requisition_id"] = offer["ats_requisition_id"]
        if app.get("submitted_at"):
            record["submitted_at"] = app["submitted_at"]
        record["interview_count"] = max(int(record.get("interview_count", 0)), int(app.get("interview_count") or 0))


def validate_observation(raw: dict, policy: dict) -> dict:
    if set(raw) - ACCEPTED_KEYS:
        raise ValueError("unsupported_observation_fields")
    required = {"provider", "message_sha256", "at", "type", "verified_sender", "classification"}
    if not required <= raw.keys() or raw["provider"] not in policy["providers"]:
        raise ValueError("invalid_observation_provider_or_fields")
    if not HASH.fullmatch(raw["message_sha256"]) or (raw.get("thread_sha256") and not HASH.fullmatch(raw["thread_sha256"])):
        raise ValueError("only_sha256_mail_references_allowed")
    if raw["type"] not in policy["event_types"] or raw["classification"] not in {"confirmed", "uncertain"}:
        raise ValueError("invalid_observation_classification")
    if type(raw["verified_sender"]) is not bool:
        raise ValueError("verified_sender_must_be_boolean")
    for key in ("company", "role", "requisition_id", "application_id"):
        value = raw.get(key, "")
        if not isinstance(value, str) or len(value) > 240 or re.search(r"https?://|@|[\r\n]", value):
            raise ValueError("invalid_identity_metadata")
    iso(raw["at"])
    if raw.get("interview_at"):
        iso(raw["interview_at"])
    return dict(raw)


def match(record_list: list, event: dict) -> tuple[dict | None, str]:
    company, role = normalized(event.get("company", "")), normalized(event.get("role", ""))
    company_matches = [r for r in record_list if company and normalized(r["company"]) == company]
    candidates = []
    if event.get("application_id"):
        explicit = [r for r in record_list if r.get("application_id") == event["application_id"]]
        if len(explicit) != 1:
            return None, "unknown_application_id"
        candidates.append(explicit)
    if event.get("requisition_id"):
        req = [r for r in company_matches if r.get("requisition_id") == event["requisition_id"]]
        if req:
            candidates.append(req)
    if event.get("thread_sha256"):
        thread = [r for r in record_list if event["thread_sha256"] in r.get("thread_hashes", [])]
        if thread:
            candidates.append(thread)
    if role and company:
        title = [r for r in company_matches if normalized(r["role"]) == role]
        if title:
            candidates.append(title)
    if candidates:
        intersection = set(r["tracking_id"] for r in candidates[0])
        for group in candidates[1:]:
            intersection &= {r["tracking_id"] for r in group}
        if len(intersection) != 1:
            return None, "conflicting_identifiers" if not intersection else "multiple_matches"
        record = next(r for r in record_list if r["tracking_id"] in intersection)
        if company and normalized(record["company"]) != company:
            return None, "conflicting_identifiers"
        if role and normalized(record["role"]) != role:
            return None, "conflicting_identifiers"
        if event.get("requisition_id") and record.get("requisition_id") and event["requisition_id"] != record["requisition_id"]:
            return None, "conflicting_identifiers"
        return record, "matched"
    if company and role:
        return None, "new_identity"
    return None, "role_unspecified"


def transition(record: dict, event: dict, policy: dict) -> str:
    kind, status = event["type"], record["status"]
    if kind in RESPONSE:
        prospective = TRANSITIONS[kind]
        if status in policy["terminal_statuses"]:
            return "terminal_conflict" if prospective != status and not (
                status.startswith("rejected") and prospective == "rejected") else "unchanged"
        if record.get("last_event_at") and iso(event["at"]) < iso(record["last_event_at"]):
            return "historical_event"
        if kind == "rejection" and status in {"interview", "interview_scheduled_outcome_unknown"}:
            prospective = "rejected_after_interview"
        if status in PROGRESS and prospective in PROGRESS and PROGRESS[prospective] < PROGRESS[status]:
            return "historical_event"
        record["status"] = prospective
        if kind in {"interview", "interview_rescheduled"}:
            key = event.get("interview_at", "")[:10] or event["at"][:10]
            keys = record.setdefault("interview_keys", [])
            if key not in keys:
                keys.append(key)
                if kind == "interview":
                    record["interview_count"] = int(record.get("interview_count", 0)) + 1
        record["last_response_at"] = event["at"]
        record["last_event_at"] = event["at"]
        return "changed" if prospective != status else "unchanged"
    if kind in ACK:
        record["confirmed_at"] = min(record.get("confirmed_at") or event["at"], event["at"])
        if kind == "sent_application":
            record["submitted_at"] = min(record.get("submitted_at") or event["at"], event["at"])
        if status in {"incomplete_unsubmitted", "unknown"}:
            record["status"] = "awaiting_response"
            record["last_event_at"] = event["at"]
            return "changed"
    return "unchanged"


def process(ledger: dict, batch: dict, policy: dict) -> dict:
    now = iso(batch["observed_at"])
    seen = set(ledger["processed"])
    report = {"new_events": 0, "duplicates": 0, "changes": [], "alerts": [], "review": [], "stale": []}
    for resolution in batch.get("resolutions", []):
        if resolution.get("user_confirmed") is not True:
            raise ValueError("review_resolution_requires_user_confirmation")
        key = resolution["message_sha256"]
        queued = [q for q in ledger["review_queue"] if q["state"] == "open" and
                  (q["event"].get("message_sha256") or q["event"].get("reference_sha256")) == key]
        if len(queued) != 1:
            raise ValueError("review_item_not_unique")
        queue = queued[0]
        if resolution.get("action") == "ignore":
            queue["state"] = "dismissed_by_user"
            continue
        candidates = [r for r in ledger["records"] if r["tracking_id"] == resolution.get("tracking_id")]
        if len(candidates) != 1 or resolution.get("action") != "assign":
            raise ValueError("review_resolution_target_invalid")
        record = candidates[0]
        original = queue["event"]
        kind = resolution.get("event_type") or original["type"]
        if kind == "unassigned_rejection":
            kind = "rejection"
        resolved = {"type": kind, "at": original["at"], "provider": original["provider"]}
        if kind not in RESPONSE and kind not in ACK:
            raise ValueError("review_resolution_requires_supported_event")
        prior = record["status"]
        result = transition(record, resolved, policy)
        if result == "terminal_conflict":
            raise ValueError("review_resolution_terminal_conflict")
        record["events"].append(dict(resolved, reference_sha256=key, prior_status=prior,
                                     resulting_status=record["status"], user_confirmed=True))
        queue.update(state="resolved_by_user", tracking_id=record["tracking_id"])
        if result == "changed":
            report["changes"].append({"company": record["company"], "role": record["role"], "from": prior, "to": record["status"], "at": resolved["at"]})
    for raw in sorted(batch.get("observations", []), key=lambda x: iso(x["at"])):
        event = validate_observation(raw, policy)
        key = event["message_sha256"]
        if key in seen:
            report["duplicates"] += 1
            continue
        seen.add(key)
        report["new_events"] += 1
        record, reason = match(ledger["records"], event)
        if iso(event["at"]) > now:
            reason = "future_event"
        elif not event["verified_sender"]:
            reason = "unverified_sender"
        elif event["classification"] != "confirmed" or event["type"] == "status_unknown":
            reason = "uncertain_event"
        elif event["type"] == "completion_reminder":
            reason = "completion_requires_review"
        elif reason == "new_identity" and (event["type"] in ACK or event["type"] in RESPONSE):
            record = {"tracking_id": identifier(event["company"], event["role"], event.get("requisition_id", "")),
                      "company": event["company"], "role": event["role"], "status": "unknown",
                      "canonical_intake_status": "needs_verified_public_vacancy_url", "events": [],
                      "thread_hashes": [], "interview_keys": [], "last_event_at": None}
            if event.get("requisition_id"):
                record["requisition_id"] = event["requisition_id"]
            ledger["records"].append(record)
            reason = "matched"
        if reason == "matched" and record:
            prior = record["status"]
            result = transition(record, event, policy)
            if result == "terminal_conflict":
                reason = result
            else:
                stored = {k: v for k, v in event.items() if k != "message_sha256"}
                stored["reference_sha256"] = key
                stored["prior_status"] = prior
                stored["resulting_status"] = record["status"]
                record["events"].append(stored)
                if event.get("thread_sha256") and event["thread_sha256"] not in record["thread_hashes"]:
                    record["thread_hashes"].append(event["thread_sha256"])
                if result == "changed":
                    report["changes"].append({"company": record["company"], "role": record["role"], "from": prior, "to": record["status"], "at": event["at"]})
                if event["type"] in policy["immediate_alerts"] and result in {"changed", "unchanged"}:
                    report["alerts"].append({"company": record["company"], "role": record["role"], "type": event["type"], "at": event["at"], "interview_at": event.get("interview_at")})
                continue
        ledger["review_queue"].append({"event": event, "reason": reason, "state": "open"})
        report["review"].append({"company": event.get("company"), "role": event.get("role"), "reason": reason})
    for scan in batch.get("scans", []):
        provider = scan.get("provider")
        if provider not in policy["providers"] or not scan.get("complete"):
            continue
        start, end = iso(scan["from_utc"]), iso(scan["to_utc"])
        cursor = ledger["cursors"].get(provider)
        if end > now or end < start or (cursor and start > iso(cursor)):
            continue
        if not cursor or end > iso(cursor):
            ledger["cursors"][provider] = end.isoformat()
    if all(p in ledger["cursors"] and iso(ledger["cursors"][p]) >= now - timedelta(hours=policy["scan_interval_hours"]) for p in policy["providers"]):
        for record in ledger["records"]:
            if record["status"] != "awaiting_response":
                continue
            since = record.get("submitted_at") or record.get("confirmed_at") or next(
                (e["at"] for e in record["events"] if e["type"] in ACK), None)
            if since and now - iso(since) >= timedelta(days=policy["no_response_days"]):
                record["status"] = "no_response"
                report["stale"].append({"company": record["company"], "role": record["role"]})
    ledger["processed"] = sorted(seen)
    ledger["updated_at"] = now.isoformat()
    return report


def project(ledger: dict, tables: dict, now: str, contract: dict) -> None:
    apps = {a["application_id"]: a for a in tables["applications"]}
    prior_events = {e["event_id"] for e in tables["application_events"]}
    mappings = {"awaiting_response": ("APPLIED", "awaiting_response"), "no_response": ("NO_RESPONSE", "no_response"),
                "assessment": ("ASSESSMENT", "assessment"), "interview": ("INTERVIEW", "interview"),
                "offer": ("OFFER", "offer"), "hired": ("HIRED", "hired"), "withdrawn": ("WITHDRAWN", "withdrawn"),
                "position_closed_without_review": ("POSITION_CLOSED", "position_closed")}
    for record in ledger["records"]:
        app = apps.get(record.get("application_id"))
        if not app:
            continue
        if app["is_applied"] != "true" and record.get("confirmed_at"):
            app.update(is_applied="true", application_status="SUBMITTED",
                       submitted_at=record.get("submitted_at") or record["confirmed_at"],
                       submission_confirmation_status="confirmed", form_status="completed",
                       checkpoint_stage="submitted", post_application_capture_status="complete",
                       post_application_capture_at=now, post_application_capture_version="1.0.0",
                       submission_reference_hash=next((x.get("reference_sha256", "") for x in record["events"] if x.get("type") in ACK), ""))
        if app["is_applied"] != "true":
            continue
        status = record["status"]
        target = ("REJECTED", "rejected") if status.startswith("rejected") else mappings.get(status)
        if target and (app["pipeline_stage"], app["outcome_status"]) != target:
            app.update(pipeline_stage=target[0], outcome_status=target[1], updated_at=now,
                       human_input_required="false", retry_allowed="false",
                       next_action="await_employer_response" if target[1] in {"awaiting_response", "no_response"} else "review_employer_update")
        if record.get("last_response_at"):
            app["response_received_at"] = record["last_response_at"]
        app["interview_count"] = str(max(int(app.get("interview_count") or 0), int(record.get("interview_count", 0))))
        for event in record["events"]:
            if "resulting_status" not in event:
                continue
            ref = event["reference_sha256"]
            eid = "event-" + digest(f"{app['application_id']}:{ref}")[:24]
            if eid in prior_events:
                continue
            values = dict.fromkeys(contract["files"]["application_events"]["headers"], "")
            values.update(schema_version="1.0.0", event_id=eid, application_id=app["application_id"], offer_id=app["offer_id"],
                          event_type="mailbox_" + event["type"], event_at=event["at"], actor_type="provider",
                          from_status=event["prior_status"], to_status=event["resulting_status"], result="success",
                          metadata_json=json.dumps({"provider": event["provider"], "reference_sha256": ref}, separators=(",", ":")),
                          correlation_id="mailbox-" + ref[:24])
            tables["application_events"].append(values)
            prior_events.add(eid)


def plan(root: Path, now: str) -> dict:
    policy = load_json(root / POLICY)
    path = root / policy["ledger_path"]
    ledger = load_json(path) if path.exists() else {"cursors": {}, "last_weekly_scan": None}
    end = iso(now)
    windows = {}
    for provider in policy["providers"]:
        cursor = ledger["cursors"].get(provider)
        start = iso(cursor) - timedelta(hours=policy["incremental_overlap_hours"]) if cursor else iso(policy["initial_backfill_start"])
        windows[provider] = {"from_utc": start.isoformat(), "to_utc": end.isoformat()}
    return {"windows": windows, "weekly_days": policy["weekly_reconciliation_days"], "last_weekly_scan": ledger.get("last_weekly_scan")}


def sync(root: Path, now: str) -> dict:
    policy = load_json(root / POLICY)
    marker = root / "runtime/private/mailbox_sync.json"
    local_day = iso(now).astimezone(ZoneInfo(policy["timezone"])).date().isoformat()
    if marker.is_file() and load_json(marker).get("local_day") == local_day:
        return {"sync": "already_synced_today"}
    allowed = set(policy["github_sync_paths"])

    def git(*args):
        result = subprocess.run(["git", *args], cwd=root, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
                                capture_output=True, text=True, check=False)
        if result.returncode:
            raise RuntimeError("github_sync_git_command_failed: " + args[0])
        return result.stdout.strip()

    if git("remote", "get-url", "origin") != policy["github_remote"] or git("branch", "--show-current") != policy["github_branch"]:
        raise RuntimeError("github_sync_destination_mismatch")
    branch = policy["github_branch"]
    git("fetch", "--no-tags", "origin", branch)
    remote = "origin/" + branch
    git("merge-base", "--is-ancestor", remote, "HEAD")
    if set(git("diff", "--name-only", remote + "..HEAD").splitlines()) - allowed:
        raise RuntimeError("github_sync_unreviewed_local_commits")
    if set(git("diff", "--cached", "--name-only").splitlines()) - allowed:
        raise RuntimeError("github_sync_unrelated_staged_changes")
    tracking.validate_all(root)
    modified = set(git("diff", "--name-only").splitlines()) | set(git("diff", "--cached", "--name-only").splitlines())
    paths = sorted(modified & allowed)
    if paths:
        git("add", "--", *paths)
        git("commit", "--only", "-m", "chore(tracking): reconcile mailbox statuses", "--", *paths)
    git("push", "origin", "HEAD:" + branch)
    git("fetch", "--no-tags", "origin", branch)
    head = git("rev-parse", "HEAD")
    if head != git("rev-parse", remote):
        raise RuntimeError("github_sync_readback_mismatch")
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(json.dumps({"local_day": local_day, "verified_commit": head}) + "\n", encoding="utf-8")
    return {"sync": "verified", "commit": head}


def apply(root: Path, batch: dict, *, dry_run: bool = False) -> dict:
    policy = load_json(root / POLICY)
    contract = tracking.load_contract(root / "config/job_tracking_contract.json")
    path = root / policy["ledger_path"]
    lock = root / "runtime/private/mailbox_tracking.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.close(fd)
    try:
        tables = read_tables(root, contract)
        ledger = load_json(path) if path.exists() else seed(root, policy, tables)
        merge_canonical(ledger, tables)
        report = process(ledger, batch, policy)
        project(ledger, tables, ledger["updated_at"], contract)
        if batch.get("weekly_complete") and set(policy["providers"]) <= {
            scan["provider"] for scan in batch.get("scans", []) if scan.get("complete")
            and iso(scan["to_utc"]) - iso(scan["from_utc"]) >= timedelta(days=policy["weekly_reconciliation_days"])}:
            ledger["last_weekly_scan"] = ledger["updated_at"]
        report["records"] = len(ledger["records"])
        report["open_review"] = sum(x["state"] == "open" for x in ledger["review_queue"])
        if dry_run:
            return report
        with tempfile.TemporaryDirectory(dir=root / "runtime/private") as directory:
            stage = Path(directory)
            files = {}
            for name, spec in contract["files"].items():
                target = stage / spec["path"]
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("w", encoding="utf-8", newline="") as handle:
                    writer = csv.DictWriter(handle, fieldnames=spec["headers"], lineterminator="\n")
                    writer.writeheader()
                    writer.writerows(tables[name])
                if name in {"applications", "application_events"}:
                    files[root / spec["path"]] = target
            (stage / "config").mkdir()
            shutil.copyfile(root / "config/job_tracking_contract.json", stage / "config/job_tracking_contract.json")
            tracking.validate_all(stage)
            temp_ledger = stage / "ledger.json"
            temp_ledger.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            files[path] = temp_ledger
            original = {target: target.read_bytes() if target.exists() else None for target in files}
            replaced = []
            try:
                for target, new in files.items():
                    os.replace(new, target)
                    replaced.append(target)
            except OSError:
                for target in reversed(replaced):
                    if original[target] is None:
                        target.unlink()
                    else:
                        target.write_bytes(original[target])
                raise
        return report
    finally:
        lock.unlink()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["plan", "apply", "sync"])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--now", default=datetime.now(timezone.utc).isoformat())
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.command == "plan":
        result = plan(args.root, args.now)
    elif args.command == "sync":
        result = sync(args.root, args.now)
    else:
        if not args.input:
            parser.error("--input must point to a metadata-only observation batch")
        result = apply(args.root, load_json(args.input), dry_run=args.dry_run)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
