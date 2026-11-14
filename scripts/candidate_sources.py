"""Validated bilingual CV facts and deterministic ATS projections."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

VERSION = "1.0.0"
PROFILE_PATH = Path("profile/job_application/candidate_profile.json")
EXPERIENCE_PATH = Path("profile/job_application/canonical_experience_records.csv")
EXPERIENCE_HEADERS = (
    "schema_version", "evidence_id", "language", "position", "company", "title_full",
    "title_ats", "source_location", "location", "start_month", "start_year", "end_month",
    "end_year", "description_json", "source_kind", "source_path", "source_sha256",
    "transformation_rule", "cv_visible", "ats_visible", "user_validated", "verified_at",
)


def load_projection(root: Path, language: str = "en") -> dict:
    if language not in ("fr", "en"):
        raise ValueError("candidate_language_unclassified")
    profile = json.loads((root / PROFILE_PATH).read_text(encoding="utf-8"))
    document = profile["validated_documents"][language]
    manifest = json.loads((root / "profile/job_application/validated_documents.json").read_text(encoding="utf-8"))
    if manifest.get(language) != document:
        raise ValueError("candidate_document_manifest_conflict")
    source = root / document["path"]
    if (document["status"] != "user_validated" or not source.is_file()
            or hashlib.sha256(source.read_bytes()).hexdigest() != document["sha256"]):
        raise ValueError("candidate_cv_source_changed")
    with (root / EXPERIENCE_PATH).open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != EXPERIENCE_HEADERS:
            raise ValueError("candidate_experience_schema_changed")
        rows = [row for row in reader if row["language"] == language]
    if len(rows) != 2 or [row["position"] for row in rows] != ["1", "2"]:
        raise ValueError("candidate_experience_count_changed")
    records = []
    for row in rows:
        if (row["schema_version"] != VERSION or row["source_sha256"] != document["sha256"]
                or row["source_path"] != document["path"] or row["user_validated"] != "true"
                or row["ats_visible"] != "true" or row["cv_visible"] != "true"):
            raise ValueError("candidate_experience_source_changed")
        fact = next((fact for fact in profile["canonical_experiences"]
                     if fact["evidence_id"] == row["evidence_id"]), None)
        if fact is None or not fact["ats_visible"]:
            raise ValueError("candidate_experience_visibility_changed")
        presentation = fact["presentations"][language]
        paragraphs = json.loads(row["description_json"])
        if (not isinstance(paragraphs, list) or not all(isinstance(x, str) and x for x in paragraphs)
                or paragraphs != presentation["description_paragraphs"]
                or row["title_ats"] != presentation["title_ats"]
                or row["title_full"] != presentation["title_full"]
                or row["location"] != presentation["ats_location"]
                or row["source_location"] != presentation["source_location"]
                or row["company"] != fact["employer"]
                or "-".join((row["start_year"], row["start_month"])) != fact["start"]
                or "-".join((row["end_year"], row["end_month"])) != fact["end"]):
            raise ValueError("candidate_experience_projection_conflict")
        records.append({
            "evidence_id": row["evidence_id"], "company": row["company"],
            "title": row["title_ats"], "location": row["location"],
            "description": "\n".join(paragraphs),
            "start": [row["start_month"], row["start_year"]],
            "end": [row["end_month"], row["end_year"]],
        })
    education = []
    for fact in profile["canonical_education"]:
        if not fact["ats_visible"]:
            continue
        presentation = fact["presentations"][language]
        if presentation["source_cv_sha256"] != document["sha256"]:
            raise ValueError("candidate_education_source_changed")
        education.append(dict(fact, **presentation))
    return {"experience": records, "education": education,
            "interests": profile["interests"][language], "document": document}


def validate_sources(root: Path) -> dict:
    projections = {lang: load_projection(root, lang) for lang in ("fr", "en")}
    path = root / "profile/job_application/reusable_form_answers.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    keys = [(row["normalized_question_key"], row["scope"]) for row in rows]
    if (len(keys) != len(set(keys)) or any(row["schema_version"] != VERSION
            or row["user_validated"] != "true" for row in rows)):
        raise ValueError("reusable_answer_schema_or_validation_changed")
    answers = {(row["normalized_question_key"], row["scope"]): row["answer"] for row in rows}
    ece_dates = tuple(answers.get((f"education.ece_{key}", "all_application_forms"))
                      for key in ("start", "end"))
    for projection in projections.values():
        if [row["institution"] for row in projection["education"]] != ["ECE Paris"]:
            raise ValueError("candidate_education_visibility_changed")
        school = projection["education"][0]
        if (school["start"], school["end"]) != ece_dates:
            raise ValueError("candidate_education_dates_conflict")
    return {"languages": len(projections), "experience_records": 4,
            "education_records_per_language": 1, "reusable_answers": len(rows)}


if __name__ == "__main__":
    print(json.dumps(validate_sources(Path(__file__).resolve().parents[1])))
