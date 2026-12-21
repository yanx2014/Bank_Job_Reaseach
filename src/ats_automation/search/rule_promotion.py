"""Stage a reviewed deterministic refusal rule with replay evidence.

This command writes a candidate config and replay report only to a private
staging directory. The active runtime catalog remains untouched and requires
the repository's independent QA, code-review and release workflow to promote.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import date
from pathlib import Path
from typing import Any

from .identity import digest
from .prefilter import prefilter, load_rules
from .rule_learning import reviewed_rule


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _hash(value: Any) -> str:
    return digest(_canonical(value))


def replay(proposal: dict, rule: dict, fixtures: list[dict], active_rules: dict) -> dict:
    """Replay exact historical source evidence and the approved negative cases."""
    if not isinstance(fixtures, list) or not fixtures:
        raise ValueError("Historical replay fixtures are required")
    observations = {(item.get("offer_id"), item.get("canonical_url"),
                     item.get("content_hash")) for item in proposal["observations"]}
    covered = set()
    outcomes = []
    ids = set()
    # Test the candidate in isolation so an existing broad rule cannot make
    # a failed candidate pass the positive assertion.
    candidate_rules = {**active_rules, "context_rules": [rule],
                       "excluded_employment_types": [], "max_age_days": 10**8}
    for fixture in fixtures:
        if not isinstance(fixture, dict):
            raise ValueError("Invalid replay fixture")
        required = {"id", "offer_id", "listing", "snapshot", "evaluated_on", "expected_reject"}
        if required - fixture.keys() or not isinstance(fixture["id"], str) or fixture["id"] in ids:
            raise ValueError("Missing or repeated replay fixture identity")
        ids.add(fixture["id"])
        listing, snapshot = fixture["listing"], fixture["snapshot"]
        expected = fixture["expected_reject"]
        if type(expected) is not bool or not isinstance(listing, dict) or not isinstance(snapshot, dict):
            raise ValueError("Invalid replay fact types")
        if not snapshot.get("complete") or not isinstance(snapshot.get("text"), str) or not snapshot["text"].strip():
            raise ValueError("Complete posting evidence required for replay")
        if listing.get("source") not in rule["sources"] or (rule.get("market") and listing.get("market") != rule["market"]):
            raise ValueError("Replay evidence is outside the reviewed rule scope")
        actual_key = (fixture["offer_id"], listing.get("canonical_url"), digest(snapshot["text"]))
        if expected and actual_key not in observations:
            raise ValueError("Positive replay does not match historical refusal evidence")
        if expected:
            covered.add(actual_key)
        today = date.fromisoformat(fixture["evaluated_on"])
        outcome = prefilter(listing, snapshot, candidate_rules, today=today)
        actual = bool(outcome and outcome.get("rule") == rule["id"])
        outcomes.append({"id": fixture["id"], "expected_reject": expected, "actual_reject": actual,
                         "passed": actual == expected, "content_hash": actual_key[-1],
                         "reason": (outcome or {}).get("reasons", [])})
    if not covered or covered != observations:
        raise ValueError("Every historical refusal observation requires an exact replay")
    if not any(not item["expected_reject"] for item in outcomes):
        raise ValueError("Independent negative counterexamples are required")
    return {"passed": all(item["passed"] for item in outcomes), "cases": outcomes,
            "positive_count": sum(item["expected_reject"] for item in outcomes),
            "negative_count": sum(not item["expected_reject"] for item in outcomes)}


def stage_reviewed_rule(root: Path, proposal: dict, approval: dict, fixtures: list[dict]) -> Path:
    """Verify the reviewed candidate and write an inactive staging artifact."""
    root = root.resolve()
    # This digest binds the exact proposal, fixture corpus and active baseline
    # to the review receipt rather than trusting a verbal test declaration.
    active = root / "config/search_elimination_rules.json"
    baseline_sha = hashlib.sha256(active.read_bytes()).hexdigest()
    if (approval.get("proposal_sha256") != _hash(proposal)
            or approval.get("fixture_sha256") != _hash(fixtures)
            or approval.get("baseline_sha256") != baseline_sha):
        raise ValueError("Review receipt does not bind proposal, historical fixtures and baseline")
    rule = reviewed_rule(proposal, approval)
    active_rules = load_rules(active)
    report = replay(proposal, rule, fixtures, active_rules)
    if not report["passed"]:
        raise ValueError("Deterministic replay failed")
    active_bytes = active.read_bytes()
    if hashlib.sha256(active_bytes).hexdigest() != baseline_sha:
        raise ValueError("Active rule baseline changed during replay")
    raw_rules = json.loads(active_bytes)
    active_entries = raw_rules.setdefault("context_rules", [])
    if any(entry["id"] == rule["id"] for entry in active_entries):
        raise ValueError("Rule ID is already active")
    if any(entry["kind"] == rule["kind"] and set(rule["sources"]) <= set(entry["sources"])
           and (not entry.get("market") or entry.get("market") == rule.get("market"))
           and (not entry.get("tenant") or entry.get("tenant") == rule.get("tenant"))
           for entry in active_entries):
        raise ValueError("Candidate is already covered by an active contextual rule")
    raw_rules["version"] += 1
    active_entries.append(rule)
    identifier = proposal["proposal_id"]
    if not isinstance(identifier, str) or not identifier or any(char not in "0123456789abcdef" for char in identifier):
        raise ValueError("Invalid proposal ID")
    private_root = root / "runtime/private/search/rule_staging"
    private_root.mkdir(parents=True, exist_ok=True)
    if not private_root.resolve().is_relative_to(root / "runtime/private/search"):
        raise ValueError("Rule staging root escaped private project storage")
    output = private_root / identifier
    output.mkdir(exist_ok=False)
    payloads = {
        "candidate_rules.json": raw_rules,
        "review-receipt.json": approval,
        "replay-report.json": {**report, "state": "STAGED_REQUIRES_GOVERNED_RELEASE",
                               "proposal_id": identifier, "baseline_sha256": baseline_sha},
    }
    for name, value in payloads.items():
        (output / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--proposal", type=Path, required=True)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--fixtures", type=Path, required=True)
    arguments = parser.parse_args(argv)
    roots = arguments.root.resolve()
    data = [json.loads(path.read_text(encoding="utf-8")) for path in
            (arguments.proposal, arguments.review, arguments.fixtures)]
    print(stage_reviewed_rule(roots, *data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
