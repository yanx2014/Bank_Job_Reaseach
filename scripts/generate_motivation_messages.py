#!/usr/bin/env python3
"""Assemble et valide les messages de motivation depuis le CSV canonique."""

from __future__ import annotations

import argparse
import csv
import re
import subprocess
from pathlib import Path
from string import Template


ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "contacts_bancaires.csv"
TEMPLATE_PATH = ROOT / "templates" / "message_motivation.txt"
CV_DIR = ROOT / "cv" / "pdf"

REQUIRED_FIELDS = (
    "Prénom d'appel",
    "Verticale / activité",
    "Équipe / périmètre",
    "Fonction ciblée",
    "Domaine ciblé",
    "Variante CV",
    "Nom fichier CV",
    "Fait groupe vérifié",
    "Fait profil vérifié",
    "Enjeu concret vérifié",
    "Source groupe",
    "Source profil",
    "Confiance personnalisation",
    "Ouverture personnalisée",
    "CTA personnalisé",
)


def word_count(message: str) -> int:
    body = message.split("Bonjour ", 1)[-1]
    body = body.split("Bien cordialement,", 1)[0]
    return len(re.findall(r"\b[\wÀ-ÿ’'-]+\b", body))


def validate(row: dict[str, str], message: str) -> list[str]:
    errors = [field for field in REQUIRED_FIELDS if not row.get(field, "").strip()]
    if errors:
        return ["Champs manquants : " + ", ".join(errors)]
    issues: list[str] = []
    if row["Confiance personnalisation"].strip().lower() not in {"fort", "moyen"}:
        issues.append("Confiance insuffisante")
    if not (CV_DIR / row["Nom fichier CV"].strip()).is_file():
        issues.append("Fichier CV introuvable")
    if "${" in message or re.search(r"\[[^\]]+\]", message):
        issues.append("Variable non résolue")
    count = word_count(message)
    if count > 120:
        issues.append(f"Message trop long : {count} mots")
    paragraphs = message.split("\n\n")
    if len(paragraphs) < 6:
        issues.append("Espacement des paragraphes non conforme")
    return issues


def generate(row: dict[str, str], template: Template) -> tuple[str, str, int]:
    subject = row.get("Objet email", "").strip() or (
        f"Candidature spontanée – {row['Fonction ciblée'].strip()} – Yann-Emmanuel BROU"
    )
    message = template.substitute(
        objet_email=subject,
        prenom=row["Prénom d'appel"].strip(),
        ouverture_personnalisee=row["Ouverture personnalisée"].strip(),
        domaine_cible=row["Domaine ciblé"].strip(),
        cta_personnalise=row["CTA personnalisé"].strip(),
    )
    return subject, message, word_count(message)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", action="append", help="ID à traiter ; répétable")
    parser.add_argument("--write", action="store_true", help="Écrire les messages validés")
    parser.add_argument("--sync-xlsx", action="store_true")
    args = parser.parse_args()

    template = Template(TEMPLATE_PATH.read_text(encoding="utf-8"))
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        fieldnames = list(reader.fieldnames or [])

    selected = set(args.id or [])
    generated = 0
    rejected = 0
    for row in rows:
        if selected and row.get("ID") not in selected:
            continue
        missing = [field for field in REQUIRED_FIELDS if not row.get(field, "").strip()]
        if missing:
            row["Validation message"] = "BLOQUÉ — champs ou preuves manquants"
            rejected += 1
            continue
        subject, message, count = generate(row, template)
        issues = validate(row, message)
        row["Objet email"] = subject
        row["Nombre de mots"] = str(count)
        if issues:
            row["Validation message"] = "BLOQUÉ — " + " ; ".join(issues)
            rejected += 1
            continue
        row["Message de motivation final"] = message
        row["Validation message"] = "VALIDÉ"
        row["Statut personnalisation"] = "Prêt à relire"
        generated += 1

    if args.write:
        with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        if args.sync_xlsx:
            subprocess.run(
                ["python", str(ROOT / "scripts" / "sync_contacts_csv_to_xlsx.py")],
                check=True,
            )

    print(f"Messages validés : {generated} ; lignes bloquées : {rejected}")


if __name__ == "__main__":
    main()
