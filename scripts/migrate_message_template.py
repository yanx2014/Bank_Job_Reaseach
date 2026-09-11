#!/usr/bin/env python3
"""Remplace les messages assemblés du CSV par cinq variables de template."""

from __future__ import annotations

import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "contacts_bancaires.csv"
TEMPLATE_PATH = ROOT / "templates" / "message_motivation.md"
MAX_WORDS = 150

REMOVED_COLUMNS = {
    "Objet email",
    "Ouverture personnalisée",
    "Pont parcours",
    "Pourquoi cette équipe",
    "CTA personnalisé",
    "Message de motivation final",
    "Nombre de mots",
    "Validation message",
}


def clean(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def shorten(value: str, limit: int) -> str:
    value = clean(value)
    if len(value) <= limit:
        return value
    shortened = value[: limit - 1].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return shortened + "…"


def first_name(row: dict[str, str]) -> str:
    value = clean(row.get("Prénom d'appel"))
    if value:
        return value
    contact = clean(row.get("Contact"))
    return contact.split()[0].title() if contact else "Madame, Monsieur"


def variables_for(row: dict[str, str]) -> dict[str, str]:
    target = clean(row.get("Fonction ciblée")) or "Business Analyst"
    group = clean(row.get("Périmètre de recherche") or row.get("Groupe bancaire"))
    activity = clean(row.get("Verticale / activité") or row.get("Domaine ciblé"))
    role = shorten(clean(row.get("Fonction déclarée sur LinkedIn")), 80)
    domain = clean(row.get("Domaine ciblé")) or activity.lower()

    role_clause = f", notamment dans votre fonction de {role}" if role else ""
    variable3 = (
        f"Votre travail sur {activity.lower()} chez {group}{role_clause}, "
        "a retenu mon attention. Je m’intéresse particulièrement aux sujets "
        "concrets que votre équipe traite et à leur impact sur les opérations."
    )
    variable4 = (
        "Chez Safran, j’ai travaillé deux ans à l’interface entre les équipes "
        "métier et la data, en automatisant des traitements et en fiabilisant "
        "des reportings. Avec Technfirms, j’ai également conçu des agents IA "
        f"et mené des analyses de marché. Ces acquis me semblent utiles pour {domain}."
    )
    variable5 = (
        "Je serais heureux d’échanger quinze minutes avec vous pour comprendre "
        "vos priorités et voir comment je pourrais contribuer à votre équipe. "
        "Seriez-vous disponible prochainement ?"
    )
    return {
        "variable1": target,
        "variable2": first_name(row),
        "variable3": variable3,
        "variable4": variable4,
        "variable5": variable5,
    }


def render(template: str, variables: dict[str, str]) -> str:
    result = template.strip()
    for name, value in variables.items():
        result = result.replace(f"[{name}]", value)
    return result


def word_count(message: str) -> int:
    return len(re.findall(r"\b[\wÀ-ÿ’'-]+\b", message))


def main() -> None:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        source_fields = list(reader.fieldnames or [])

    fields = [field for field in source_fields if field not in REMOVED_COLUMNS]
    for field in ("variable1", "variable2", "variable3", "variable4", "variable5"):
        if field not in fields:
            fields.append(field)

    for row in rows:
        for field in REMOVED_COLUMNS:
            row.pop(field, None)
        variables = variables_for(row)
        message = render(template, variables)
        count = word_count(message)
        if count > MAX_WORDS:
            raise ValueError(f"ID {row.get('ID')}: {count} mots")
        row.update(variables)
        row["Statut personnalisation"] = "Variables prêtes"
        row["Statut brouillon"] = "Non généré"
        row["Statut envoi"] = "BLOQUÉ — génération et validation humaine requises"

    with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    print(f"Migration terminée : {len(rows)} contacts, {len(fields)} colonnes.")


if __name__ == "__main__":
    main()
