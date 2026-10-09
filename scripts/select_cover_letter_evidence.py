"""Select relevant validated candidate evidence and validate drafted text."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = "config/candidate_evidence_contract.json"


def normalized(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().casefold().split())


def load_catalog(root: Path = ROOT) -> tuple[dict, dict, dict]:
    contract = json.loads((root / CONTRACT).read_text(encoding="utf-8"))
    catalog = json.loads((root / contract["catalog_path"]).read_text(encoding="utf-8"))
    if catalog["schema_version"] != "1.0.0" or catalog["status"] != "user_validated":
        raise ValueError("evidence_catalog_unvalidated")
    records = [record for group in contract["groups"] for record in catalog[group]]
    if any(not set(contract["required_record_fields"]).issubset(record) for record in records):
        raise ValueError("evidence_record_incomplete")
    index = {record["evidence_id"]: record for record in records}
    if len(index) != len(records):
        raise ValueError("evidence_id_duplicate")
    return contract, catalog, index


def eligible(record: dict, contract: dict) -> bool:
    return record["cover_letter_eligible"] is True and not any(
        fragment in record["status"] for fragment in contract["blocked_status_fragments"])


def select_evidence(offer: dict, root: Path = ROOT, *, maximum: int = 2) -> dict:
    validate_coverage(root)
    contract, catalog, index = load_catalog(root)
    if offer.get("language") not in ("fr", "en") or not offer.get("needs"):
        raise ValueError("offer_language_or_needs_missing")
    ranked = []
    direct_coverage = set()
    for eid, record in index.items():
        if not eligible(record, contract):
            continue
        direct = {normalized(skill) for skill in record.get("direct_skills", record.get("items", []))}
        transferable = {normalized(skill) for skill in record.get("transferable_skills", [])}
        matches = []
        for need in offer["needs"]:
            skill = normalized(need["skill"])
            kind = "direct" if skill in direct else "transferable" if skill in transferable else None
            if kind:
                matches.append({"skill": need["skill"], "match_type": kind, "evidence_id": eid})
                if kind == "direct":
                    direct_coverage.add(skill)
        if matches:
            score = sum(3 if match["match_type"] == "direct" else 1 for match in matches)
            ranked.append((score, record.get("usage_priority") == "primary", eid, matches))
    if any(need.get("mandatory") and normalized(need["skill"]) not in direct_coverage for need in offer["needs"]):
        raise ValueError("mandatory_skill_not_demonstrated")
    ranked.sort(key=lambda item: (-item[0], -int(item[1]), item[2]))
    selected, covered = [], set()
    for _, _, eid, matches in ranked:
        new = {normalized(match["skill"]) for match in matches} - covered
        if not new:
            continue
        selected.append({"evidence_id": eid, "matches": matches,
                         "source_ids": index[eid].get("source_ids", []),
                         "allowed_formulations": index[eid].get("allowed_formulations", {}).get(offer["language"], []),
                         "results": index[eid].get("results", [])})
        covered.update(new)
        if len(selected) == maximum:
            break
    if not selected:
        raise ValueError("no_relevant_validated_evidence")
    selected_direct = {normalized(match["skill"]) for item in selected for match in item["matches"]
                       if match["match_type"] == "direct"}
    if any(need.get("mandatory") and normalized(need["skill"]) not in selected_direct
           for need in offer["needs"]):
        raise ValueError("mandatory_skill_outside_selected_evidence")
    return {"schema_version": "1.0.0", "language": offer["language"],
            "catalog_sha256": hashlib.sha256((root / contract["catalog_path"]).read_bytes()).hexdigest(),
            "evidence_ids": [item["evidence_id"] for item in selected], "selection": selected,
            "structure": contract["letter"]["structure"],
            "word_range": [contract["letter"]["minimum_words"], contract["letter"]["maximum_words"]]}


def word_count(text: str) -> int:
    return len(re.findall(r"\b[\wÀ-ÿ’'-]+\b", text))


def validate_draft(draft: dict, root: Path = ROOT, *, kind: str = "letter") -> dict:
    validate_coverage(root)
    contract, _, index = load_catalog(root)
    policy = contract[kind]
    language = draft.get("language")
    if language not in ("fr", "en") or draft.get("offer_language") != language:
        raise ValueError("draft_language_mismatch")
    paragraphs = draft.get("paragraphs", [])
    if len(paragraphs) != policy["paragraphs"] or any(not isinstance(p, str) or not p.strip() for p in paragraphs):
        raise ValueError("draft_paragraph_count_changed")
    body = "\n\n".join(paragraphs)
    count = word_count(body)
    if not policy["minimum_words"] <= count <= policy["maximum_words"]:
        raise ValueError("draft_word_count_outside_policy")
    if re.search(r"\[[^\]]+\]|\{\{.*?\}\}", body):
        raise ValueError("draft_placeholder_remaining")
    if kind == "message" and re.search(r"[\w.+-]+@[\w.-]+|(?:\+?\d[ .()-]*){9,}", body):
        raise ValueError("message_contact_details_forbidden")
    ids = draft.get("evidence_ids", [])
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("draft_evidence_ids_missing_or_duplicate")
    for eid in ids:
        if eid not in index or not eligible(index[eid], contract):
            raise ValueError("draft_evidence_unusable")
    professional = {x["evidence_id"] for x in load_catalog(root)[1]["professional_stories"]}
    if len(set(ids) & professional) > policy["maximum_professional_stories"]:
        raise ValueError("too_many_professional_stories")
    claims = draft.get("candidate_claims", [])
    if not claims:
        raise ValueError("draft_candidate_claims_missing")
    for claim in claims:
        eid = claim.get("evidence_id")
        if eid not in ids or claim.get("text") not in body:
            raise ValueError("draft_claim_trace_missing")
        allowed = index[eid].get("allowed_formulations", {}).get(language, [])
        if claim["text"] not in allowed:
            raise ValueError("draft_claim_formulation_unverified")
        if claim.get("match_type") == "transferable" and not any(
                marker in normalized(body) for marker in ("transferable", "transposable")):
            raise ValueError("draft_transferability_not_explicit")
    if {claim.get("evidence_id") for claim in claims} != set(ids):
        raise ValueError("draft_unused_evidence_id")
    if not any(claim["text"] in paragraphs[1] for claim in claims):
        raise ValueError("draft_moi_evidence_missing")
    # Any numerical candidate result must occur in an approved claim. Numbers in
    # company facts are separately evidenced in company_claims.
    residual = body
    for claim in claims:
        residual = residual.replace(claim["text"], "")
    for fact in draft.get("company_claims", []):
        if not fact.get("source_url", "").startswith("https://") or fact.get("text") not in paragraphs[0]:
            raise ValueError("company_fact_evidence_missing")
        residual = residual.replace(fact["text"], "")
    if not draft.get("company_claims"):
        raise ValueError("company_fact_evidence_missing")
    if re.search(r"\d", residual):
        raise ValueError("draft_numeric_claim_unverified")
    # Fail closed for undeclared first-person accomplishments, not just numbers.
    # This is a lexical guard; offer facts and semantic relevance still need review.
    if re.search(r"\b(?:I\s+(?:led|built|designed|developed|delivered|obtained|achieved|worked|managed|automated|was|have|am)\b"
                 r"|my\s+(?:experience|degree|skills|results)\b|j[’'](?:ai|étais)\b"
                 r"|je\s+(?:suis|possède|maîtrise)\b|mes\s+(?:résultats|compétences)\b)",
                 residual, re.I):
        raise ValueError("draft_candidate_claim_untraced")
    if any(label in normalized(body) for label in ("tkm systems", "ake chile")):
        raise ValueError("draft_historical_claim_unverified")
    return {"schema_version": "1.0.0", "word_count": count, "paragraphs": len(paragraphs),
            "language": language, "evidence_ids": ids, "validation": "complete"}


def validate_coverage(root: Path = ROOT) -> int:
    contract, catalog, _ = load_catalog(root)
    discovery = contract["coverage_discovery"]
    expected = set()
    for directory in discovery["directories"]:
        for path in (root / directory).rglob("*"):
            relative = path.relative_to(root).as_posix()
            if (path.is_file() and path.suffix in discovery["extensions"]
                    and relative not in discovery["excluded_paths"]):
                text = path.read_text(encoding="utf-8", errors="replace")
                if any(normalized(marker) in normalized(text) for marker in discovery["candidate_markers"]):
                    expected.add(relative)
    matrix = {row["path"]: row for row in catalog["coverage_matrix"]}
    if expected != set(matrix):
        raise ValueError("evidence_source_coverage_changed")
    for path, record in matrix.items():
        if (record["classification"] not in contract["coverage_states"]
                or record["sha256"] != hashlib.sha256((root / path).read_text(
                    encoding="utf-8").encode("utf-8")).hexdigest()):
            raise ValueError("evidence_source_requires_reconciliation")
    return len(expected)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("select", "validate", "coverage"))
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.mode == "coverage":
        result = {"covered_sources": validate_coverage()}
    else:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        result = select_evidence(data) if args.mode == "select" else validate_draft(data)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)


if __name__ == "__main__":
    main()
