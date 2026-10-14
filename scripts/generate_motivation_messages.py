#!/usr/bin/env python3
"""Génère les messages à la demande sans les écrire dans le CSV canonique."""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "contacts_bancaires.csv"
TEMPLATE_PATH = ROOT / "templates" / "message_motivation.md"
CV_DIR = ROOT / "recherche_emploi" / "cv" / "pdf"
CANONICAL_FRENCH_CV = "CV_Yann-Emmanuel_BROU.pdf"
MIN_BODY_WORDS = 90
MAX_BODY_WORDS = 120
VARIABLE_FIELDS = tuple(f"variable{i}" for i in range(1, 7))
FORBIDDEN_CSV_FIELDS = {
    "Message de motivation final",
    "Objet email",
    "Nombre de mots",
    "Validation message",
    "Ouverture personnalisée",
    "Pont parcours",
    "Pourquoi cette équipe",
    "CTA personnalisé",
}


def placeholders(template: str) -> list[str]:
    return re.findall(r"\[(variable\d+)\]", template)


def render(template: str, row: dict[str, str]) -> str:
    message = template.strip()
    for field in VARIABLE_FIELDS:
        message = message.replace(f"[{field}]", row.get(field, "").strip())
    return message


def word_count(message: str) -> int:
    return len(re.findall(r"\b[\wÀ-ÿ’'-]+\b", message))


def body_paragraphs(message: str) -> list[str]:
    blocks = message.split("\n\n")
    return blocks[2:5]


def body_word_count(message: str) -> int:
    return word_count("\n\n".join(body_paragraphs(message)))


def validate_template(template: str) -> None:
    found = placeholders(template)
    if len(found) != len(VARIABLE_FIELDS) or set(found) != set(VARIABLE_FIELDS):
        raise ValueError(
            "Le template doit contenir exactement une fois chaque placeholder "
            "de [variable1] à [variable6]."
        )


def validate_row(row: dict[str, str], message: str) -> list[str]:
    missing = [field for field in VARIABLE_FIELDS if not row.get(field, "").strip()]
    errors = ["Variables manquantes : " + ", ".join(missing)] if missing else []
    if re.search(r"\[variable\d+\]", message):
        errors.append("Variable non résolue")
    count = body_word_count(message)
    if not MIN_BODY_WORDS <= count <= MAX_BODY_WORDS:
        errors.append(
            f"Corps hors plage : {count} mots "
            f"(attendu {MIN_BODY_WORDS}–{MAX_BODY_WORDS})"
        )
    if len(body_paragraphs(message)) != 3 or any(
        not paragraph.strip() for paragraph in body_paragraphs(message)
    ):
        errors.append("Le corps doit contenir exactement trois paragraphes")
    introduction = body_paragraphs(message)[0] if body_paragraphs(message) else ""
    exact_role = row.get("Fonction déclarée sur LinkedIn", "").strip()
    if exact_role and len(exact_role) >= 10 and exact_role.casefold() in introduction.casefold():
        errors.append("L’introduction ne doit pas citer le poste exact du destinataire")
    if not (CV_DIR / CANONICAL_FRENCH_CV).is_file():
        errors.append("CV canonique français introuvable")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", action="append", help="ID à générer ; répétable")
    parser.add_argument(
        "--output-dir",
        type=Path,
        help=(
            "Écrire un fichier Markdown séparé par message et un manifeste JSON "
            "ne contenant pas le texte des messages"
        ),
    )
    args = parser.parse_args()

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    validate_template(template)
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        csv_fields = set(reader.fieldnames or [])

    forbidden = sorted(csv_fields & FORBIDDEN_CSV_FIELDS)
    if forbidden:
        raise SystemExit(
            "Colonnes de message interdites dans le CSV : " + ", ".join(forbidden)
        )

    selected = set(args.id or [])
    generated: list[dict[str, str | int]] = []
    failures: list[str] = []
    for row in rows:
        if selected and row.get("ID") not in selected:
            continue
        message = render(template, row)
        issues = validate_row(row, message)
        if issues:
            failures.append(f"ID {row.get('ID')}: {' ; '.join(issues)}")
            continue
        generated.append(
            {
                "id": row["ID"],
                "draft_id": row.get("Identifiant brouillon", ""),
                "message": message,
                "word_count": body_word_count(message),
                "cv": CANONICAL_FRENCH_CV,
            }
        )

    if failures:
        raise SystemExit("\n".join(failures[:30]))

    if args.output_dir:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        manifest = []
        for item in generated:
            path = args.output_dir / f"{item['draft_id']}.md"
            path.write_text(str(item["message"]) + "\n", encoding="utf-8")
            manifest.append(
                {
                    "id": item["id"],
                    "draft_id": item["draft_id"],
                    "file": path.name,
                    "word_count": item["word_count"],
                    "cv": item["cv"],
                }
            )
        (args.output_dir / "draft_manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    elif selected:
        for item in generated:
            print(item["message"])
            print()

    print(
        f"Messages générables : {len(generated)} ; corps attendu : "
        f"{MIN_BODY_WORDS}–{MAX_BODY_WORDS} mots."
    )


if __name__ == "__main__":
    main()
