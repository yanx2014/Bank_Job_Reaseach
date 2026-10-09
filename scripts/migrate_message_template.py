#!/usr/bin/env python3
"""Remplace les messages assemblés du CSV par six variables de template."""

from __future__ import annotations

import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "runtime" / "private" / "contacts_bancaires.csv"
TEMPLATE_PATH = ROOT / "templates" / "message_motivation.md"
MIN_BODY_WORDS = 90
MAX_BODY_WORDS = 120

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

IMPORTANCE_BY_VARIANT = {
    "finance_risques": (
        "fiabiliser le pilotage financier et renforcer la maîtrise des risques"
    ),
    "risk_data": (
        "donner aux équipes une vision fiable des risques et sécuriser leurs décisions"
    ),
    "paiements": (
        "garantir des paiements fiables, fluides et sûrs pour les clients"
    ),
    "transformation": (
        "rendre les opérations plus fiables et accompagner la transformation"
    ),
    "risques_operationnels": (
        "prévenir les incidents et renforcer la résilience des activités"
    ),
}


def clean(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def first_name(row: dict[str, str]) -> str:
    value = clean(row.get("Prénom d'appel"))
    if value:
        return value
    contact = clean(row.get("Contact"))
    return contact.split()[0].title() if contact else "Madame, Monsieur"


def variables_for(row: dict[str, str]) -> dict[str, str]:
    target = clean(row.get("Fonction ciblée")) or "Business Analyst"
    group = clean(row.get("Groupe bancaire") or row.get("Périmètre de recherche"))
    activity = clean(row.get("Verticale / activité"))
    domain = clean(row.get("Domaine ciblé")) or activity.lower()
    variant = clean(row.get("Variante CV"))
    importance = IMPORTANCE_BY_VARIANT.get(
        variant,
        "améliorer la fiabilité des opérations et soutenir les priorités du groupe",
    )
    variable4 = (
        "Chez Safran, j’ai travaillé deux ans entre métier et data, en "
        "automatisant des traitements et en fiabilisant des "
        "reportings. Chez Technfirms, j’ai conçu des agents IA et mené des "
        "analyses de marché. Ces compétences transférables me semblent "
        "directement applicables à ce domaine."
    )
    variable5 = (
        "Je serais ravi d’échanger quinze minutes avec vous pour comprendre vos "
        "priorités et voir comment je pourrais contribuer à votre équipe. "
        "Auriez-vous un créneau prochainement ?"
    )
    return {
        "variable1": target,
        "variable2": first_name(row),
        "variable3": domain,
        "variable4": variable4,
        "variable5": variable5,
        "variable6": f"{importance} au sein de {group}",
    }


def render(template: str, variables: dict[str, str]) -> str:
    result = template.strip()
    for name, value in variables.items():
        result = result.replace(f"[{name}]", value)
    return result


def word_count(message: str) -> int:
    return len(re.findall(r"\b[\wÀ-ÿ’'-]+\b", message))


def body_word_count(message: str) -> int:
    blocks = message.split("\n\n")
    return word_count("\n\n".join(blocks[2:5]))


def main() -> None:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        source_fields = list(reader.fieldnames or [])

    fields = [field for field in source_fields if field not in REMOVED_COLUMNS]
    for field in (
        "variable1", "variable2", "variable3", "variable4", "variable5", "variable6"
    ):
        if field not in fields:
            fields.append(field)

    for row in rows:
        for field in REMOVED_COLUMNS:
            row.pop(field, None)
        variables = variables_for(row)
        message = render(template, variables)
        count = body_word_count(message)
        if not MIN_BODY_WORDS <= count <= MAX_BODY_WORDS:
            raise ValueError(
                f"ID {row.get('ID')}: corps de {count} mots, "
                f"attendu entre {MIN_BODY_WORDS} et {MAX_BODY_WORDS}"
            )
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
