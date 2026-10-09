#!/usr/bin/env python3
"""Build an idempotent dispatch queue for the 2026-09-16 doubled-quota run.

The actual provider writes are performed by the authenticated Gmail/Outlook
connectors. This program is the authoritative backend preflight and queue
builder: it reconciles the CSV, GitHub runtime state, and live Sent snapshots.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def norm(value: str | None) -> str:
    return (value or "").strip().lower()


def collect_contacted_and_invalid(state: dict, provider: dict):
    # BANK-001..050 are the reconciled pilot/resume population. The older
    # per-action records are split across historical batch files and are not
    # all duplicated in the current runtime state's idempotency arrays.
    contacted_ids: set[str] = {f"BANK-{n:03d}" for n in range(1, 51)}
    invalid_addresses: set[str] = set()
    sent_addresses = {
        norm(x)
        for channel in ("gmail", "outlook")
        for x in provider[channel]["recipients"]
        if norm(x)
    }

    def walk(node, path=""):
        if isinstance(node, dict):
            cid = node.get("contact_id")
            status = str(node.get("status", "")).upper()
            channel = str(node.get("channel", "")).lower()
            if cid:
                provider_proof = any(node.get(k) for k in (
                    "message_id", "sent_message_id", "sent_at",
                    "invitation_confirmed_at", "confirmed_at",
                ))
                terminal_action = any(token in status for token in (
                    "SENT", "ACCEPTED", "REPLIED", "INVITATION_SENT",
                    "PERMANENT_BOUNCE",
                ))
                if provider_proof and terminal_action:
                    contacted_ids.add(cid)
                if channel == "linkedin" and terminal_action:
                    contacted_ids.add(cid)
                if "/linkedin" in path and any(token in status for token in (
                    "ACCEPTED", "INVITATION_SENT", "MESSAGE_SENT", "REPLIED",
                )):
                    contacted_ids.add(cid)
            delivery = " ".join(str(node.get(k, "")) for k in (
                "delivery_status", "email2_status", "return_classification",
                "email_status", "provider_status",
            )).upper()
            if any(token in delivery for token in (
                "PERMANENT", "HARD_BOUNCE", "BOUNCE_DUR", "RECIPIENT_NOT_FOUND",
            )):
                for key in ("email", "email1", "email2", "recipient", "address"):
                    value = norm(node.get(key))
                    if value:
                        invalid_addresses.add(value)
            for key, value in node.items():
                walk(value, f"{path}/{key}")
        elif isinstance(node, list):
            for value in node:
                walk(value, path)
        elif (
            isinstance(node, str)
            and re.fullmatch(r"BANK-\d{3}", node)
            and any(scope in path for scope in (
                "/linkedin", "/email_sequence_stops",
                "/email_redirections", "/pending_manual_request",
            ))
        ):
            contacted_ids.add(node)

    walk(state)
    return contacted_ids, invalid_addresses, sent_addresses


def build_message(row: dict) -> tuple[str, str]:
    subject = f"Candidature spontanée – {row['variable1'].strip()} – Yann-Emmanuel BROU"
    body = (
        f"Bonjour {row['variable2'].strip()},\n\n"
        f"Votre profil a retenu mon attention, notamment parce que vous travaillez sur "
        f"{row['variable3'].strip()}, un sujet essentiel pour {row['variable6'].strip()}. "
        "Son impact concret m’intéresse particulièrement.\n\n"
        f"{row['variable4'].strip()}\n\n"
        f"{row['variable5'].strip()}\n\n"
        "Bien cordialement,\n\n"
        "Yann-Emmanuel BROU\n"
        "07 63 74 88 36"
    )
    return subject, body


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gmail-cap", type=int, default=100)
    parser.add_argument("--outlook-cap", type=int, default=100)
    parser.add_argument("--output", default="dispatch_queue_2026-09-16.json")
    args = parser.parse_args()

    state = load_json(ROOT / "config/campaign_runtime_state.json")
    provider = load_json(ROOT / "provider_snapshot.json")
    contacted_ids, invalid, sent_addresses = collect_contacted_and_invalid(state, provider)

    gmail_remaining = max(0, args.gmail_cap - provider["gmail"]["today_count"])
    outlook_remaining = max(0, args.outlook_cap - provider["outlook"]["today_count"])

    with (ROOT / "runtime/private/contacts_bancaires.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    candidates = []
    linkedin_queue = []
    seen_addresses = set(sent_addresses)
    for row in rows:
        cid = f"BANK-{int(row['ID']):03d}"
        if cid in contacted_ids:
            continue
        email1, email2 = norm(row["Email"]), norm(row["Email 2"])
        usable1 = bool(EMAIL_RE.fullmatch(email1)) and email1 not in invalid
        usable2 = bool(EMAIL_RE.fullmatch(email2)) and email2 not in invalid
        if usable1:
            recipient, step = email1, "initial_email"
        elif usable2:
            recipient, step = email2, "email2_primary"
        else:
            linkedin_queue.append({
                "contact_id": cid,
                "name": row["Contact"],
                "profile_url": row["Source LinkedIn"],
                "reason": "EMAIL1_AND_EMAIL2_UNAVAILABLE_OR_CONFIRMED_INVALID",
            })
            continue
        if recipient in seen_addresses:
            continue
        seen_addresses.add(recipient)
        subject, body = build_message(row)
        candidates.append({
            "contact_id": cid,
            "name": row["Contact"],
            "recipient": recipient,
            "sequence_step": step,
            "subject": subject,
            "body": body,
            "cv_filename": row["Nom fichier CV"],
            "profile_url": row["Source LinkedIn"],
            "email1": email1,
            "email2": email2,
        })

    dispatch = []
    cursor = 0
    for channel, count in (("gmail", gmail_remaining), ("outlook", outlook_remaining)):
        selected = candidates[cursor: cursor + count]
        for item in selected:
            item["channel"] = channel
            item["idempotency_key"] = (
                f"{item['contact_id']}|{channel}|{item['sequence_step']}|{item['recipient']}"
            )
        dispatch.extend(selected)
        cursor += len(selected)

    result = {
        "run_id": "EMAIL-DOUBLE-2026-09-16-BACKEND",
        "provider_counts_before": {
            "gmail": provider["gmail"]["today_count"],
            "outlook": provider["outlook"]["today_count"],
        },
        "remaining_capacity": {"gmail": gmail_remaining, "outlook": outlook_remaining},
        "eligible_candidates": len(candidates),
        "dispatch_count": len(dispatch),
        "dispatch": dispatch,
        "linkedin_queue_double_invalid": linkedin_queue,
    }
    out = ROOT / args.output
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in (
        "provider_counts_before", "remaining_capacity", "eligible_candidates", "dispatch_count"
    )}, ensure_ascii=False))


if __name__ == "__main__":
    main()
