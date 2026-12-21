"""Prepare safe contextual rule proposals and explicitly reviewed promotions."""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

from .prefilter import CONTEXT_KINDS, SOURCE_NAMES

GATE_KINDS = {
    "experience": "mandatory_experience",
    "work_authorization": "explicit_no_sponsorship",
    "salary": "annual_base_salary",
}


def _json(value, default):
    try:
        return json.loads(value) if isinstance(value, str) else value
    except (ValueError, TypeError):
        return default


def proposals(results: list[dict]) -> list[dict]:
    """Bind new candidates to actual refusal evidence, source scope and policy gate."""
    counts: Counter[tuple] = Counter()
    observations: dict[tuple, list[dict]] = {}
    for row in results:
        if row.get("outcome") != "REFUSED":
            continue
        record = _json(row.get("evidence"), {}) or {}
        listing = _json(row.get("listing"), {}) or {}
        for reason in _json(row.get("reason"), []) or []:
            gate = reason.split(":", 1)[0]
            key = (gate, listing.get("source") or record.get("source_evidence", {}).get("source", ""),
                   row.get("market", ""))
            counts[key] += 1
            facts = record.get("facts") or {}
            excerpts = facts.get("evidence") or {}
            evidence_key = {"salary": "salary_base_annual_max",
                            "experience": "mandatory_experience_years",
                            "work_authorization": "sponsorship_available"}.get(gate, "")
            excerpt = excerpts.get(evidence_key) or record.get("source_evidence", {}).get("excerpt")
            observations.setdefault(key, []).append({
                "offer_id": row["offer_id"], "canonical_url": row.get("canonical_url"),
                "content_hash": record.get("source_snapshot", {}).get("content_hash"),
                "excerpt": excerpt, "facts": {key: facts.get(key) for key in
                    ("mandatory_experience_years", "salary_base_annual_max", "salary_currency",
                     "salary_disclosure", "sponsorship_available", "work_country")},
            })
    result = []
    for (gate, source, market), count in sorted(counts.items()):
        entries = observations[(gate, source, market)]
        kind = GATE_KINDS.get(gate)
        scope = {"kind": kind, "sources": [source], "market": market} if kind and source in SOURCE_NAMES else None
        identifier = hashlib.sha256(json.dumps([gate, source, market, entries], sort_keys=True).encode()).hexdigest()[:20]
        result.append({
            "proposal_id": identifier, "gate": gate, "occurrences": count,
            "offer_ids": [entry["offer_id"] for entry in entries],
            "scope": scope, "observations": entries, "state": "PROPOSED",
            "required_review": "independent QA and code review",
            "counterexamples": [
                "preferred and range lower bounds; combined alternatives",
                "unverified currency, bonus/equity/OTE, multiple market rates",
                "no sponsorship needed versus employer refusal; restricted remote location",
            ],
            "note": "Evidence must support a specific tested handler; no automatic activation.",
        })
    return result


def reviewed_rule(proposal: dict, approval: dict) -> dict:
    """Return a declarative rule for an independently reviewed scoped change.

    A human or authorized reviewing agent must supply a receipt binding the exact
    proposal and tests. The caller still applies it to the versioned config via
    the project's normal code review and release process.
    """
    required = {"proposal_id", "reviewer", "author", "decision", "test_report", "tests_passed",
                "reviewed_scope", "approved"}
    if (proposal.get("state") != "PROPOSED" or not required <= approval.keys()
            or approval["proposal_id"] != proposal.get("proposal_id")
            or approval["decision"] != "APPROVED" or approval["approved"] is not True
            or approval["tests_passed"] is not True or not approval["test_report"]
            or not approval["reviewer"] or approval["reviewer"] == approval["author"]):
        raise ValueError("Independent review and passing test evidence required")
    scope = proposal.get("scope")
    if not scope or scope != approval["reviewed_scope"] or scope["kind"] not in CONTEXT_KINDS:
        raise ValueError("Approved scope does not bind to a supported handler")
    if not scope["sources"] or not set(scope["sources"]) <= SOURCE_NAMES:
        raise ValueError("Invalid source scope")
    if not proposal.get("observations") or not all(item.get("excerpt") and item.get("content_hash")
                                                   for item in proposal["observations"]):
        raise ValueError("Actual source refusal evidence required")
    return {"id": "learned-" + proposal["proposal_id"], **scope,
            "review": {key: approval[key] for key in
                       ("reviewer", "author", "test_report", "proposal_id")}}
