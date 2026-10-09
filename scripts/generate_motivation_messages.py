"""Render a validated offer-specific short message from bilingual templates."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

try:
    from scripts.candidate_sources import load_projection
    from scripts.select_cover_letter_evidence import select_evidence, validate_draft
except ImportError:
    from candidate_sources import load_projection
    from select_cover_letter_evidence import select_evidence, validate_draft

ROOT = Path(__file__).resolve().parents[1]
MIN_BODY_WORDS = 100
MAX_BODY_WORDS = 140
VARIABLE_FIELDS = ("company_paragraph", "evidence_paragraph", "meeting_paragraph")


def generate(draft: dict, root: Path = ROOT) -> tuple[str, dict]:
    selection = select_evidence(draft["offer"], root, maximum=1)
    if draft["language"] != selection["language"]:
        raise ValueError("message_language_mismatch")
    if draft["evidence_ids"] != selection["evidence_ids"]:
        raise ValueError("message_evidence_selection_mismatch")
    manifest = validate_draft(draft, root, kind="message")
    projection = load_projection(root, draft["language"])
    template = (root / f"templates/motivation_message_{draft['language']}.txt").read_text(encoding="utf-8")
    if set(re.findall(r"\[([^\]]+)\]", template)) != set(VARIABLE_FIELDS):
        raise ValueError("message_template_changed")
    message = template
    for key, paragraph in zip(VARIABLE_FIELDS, draft["paragraphs"], strict=True):
        message = message.replace(f"[{key}]", paragraph)
    if re.search(r"\[[^\]]+\]", message):
        raise ValueError("message_placeholder_remaining")
    manifest.update(document_path=projection["document"]["path"],
                    document_sha256=projection["document"]["sha256"],
                    catalog_sha256=selection["catalog_sha256"])
    return message.strip(), manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Draft JSON for one verified offer")
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    draft = json.loads(args.input.read_text(encoding="utf-8"))
    message, manifest = generate(draft)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "motivation_message.md").write_text(message + "\n", encoding="utf-8")
    (args.output_dir / "draft_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "validated", "word_count": manifest["word_count"]}))


if __name__ == "__main__":
    main()
