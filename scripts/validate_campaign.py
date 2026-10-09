#!/usr/bin/env python3
"""Valide les 500 jeux de variables sans stocker les messages assemblés."""

import csv
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "runtime" / "private" / "contacts_bancaires.csv"
TEMPLATE_PATH = ROOT / "templates" / "message_motivation.md"
VARIABLES = tuple(f"variable{i}" for i in range(1, 7))
MIN_BODY_WORDS = 90
MAX_BODY_WORDS = 120
FORBIDDEN = {
    "Message de motivation final", "Objet email", "Nombre de mots",
    "Validation message", "Ouverture personnalisée", "Pont parcours",
    "Pourquoi cette équipe", "CTA personnalisé",
}
REQUIRED = [
    "Prénom d'appel", "Verticale / activité", "Équipe / périmètre",
    "Fonction ciblée", "Variante CV", "Nom fichier CV", "Fait groupe vérifié",
    "Fait profil vérifié", "Source groupe", "Source profil", "Angle message",
    "Identifiant brouillon", "Dossier entretien", *VARIABLES,
]


def render(template: str, row: dict[str, str]) -> str:
    message = template.strip()
    for field in VARIABLES:
        message = message.replace(f"[{field}]", row.get(field, "").strip())
    return message


def word_count(message: str) -> int:
    return len(re.findall(r"\b[\wÀ-ÿ’'-]+\b", message))


def body_word_count(message: str) -> int:
    blocks = message.split("\n\n")
    return word_count("\n\n".join(blocks[2:5]))


def main() -> None:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    placeholders = re.findall(r"\[(variable\d+)\]", template)
    if len(placeholders) != len(VARIABLES) or set(placeholders) != set(VARIABLES):
        raise SystemExit("Template invalide : six variables numérotées attendues")
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        fields = set(reader.fieldnames or [])
    errors = []
    forbidden = sorted(fields & FORBIDDEN)
    if forbidden:
        errors.append("Colonnes de message interdites : " + ", ".join(forbidden))
    ids = [row["ID"] for row in rows]
    if len(rows) != 500 or len(set(ids)) != 500:
        errors.append(f"Périmètre invalide : {len(rows)} lignes, {len(set(ids))} ID")
    for row in rows:
        missing = [field for field in REQUIRED if not row.get(field, "").strip()]
        if missing:
            errors.append(f"ID {row['ID']} : champs manquants {missing}")
        message = render(template, row)
        if re.search(r"\[variable\d+\]", message):
            errors.append(f"ID {row['ID']} : variable non résolue")
        count = body_word_count(message)
        if not MIN_BODY_WORDS <= count <= MAX_BODY_WORDS:
            errors.append(
                f"ID {row['ID']} : corps de {count} mots, "
                f"attendu {MIN_BODY_WORDS}–{MAX_BODY_WORDS}"
            )
        blocks = message.split("\n\n")
        if len(blocks) < 6 or any(not block.strip() for block in blocks[2:5]):
            errors.append(f"ID {row['ID']} : trois paragraphes attendus")
        introduction = blocks[2] if len(blocks) > 2 else ""
        exact_role = row.get("Fonction déclarée sur LinkedIn", "").strip()
        if exact_role and len(exact_role) >= 10 and exact_role.casefold() in introduction.casefold():
            errors.append(f"ID {row['ID']} : poste exact cité dans l’introduction")
        if not (ROOT / "cv" / "pdf" / row.get("Nom fichier CV", "")).is_file():
            errors.append(f"ID {row['ID']} : CV absent")
        if not (ROOT / row.get("Dossier entretien", "")).is_file():
            errors.append(f"ID {row['ID']} : dossier entretien absent")
        if row.get("Statut envoi") == "Prêt à envoyer" and not (
            row.get("Statut personnalisation") == "Validé humainement"
            and row.get("Statut email") == "Vérifié"
            and row.get("Confiance email") == "Fort"
        ):
            errors.append(f"ID {row['ID']} : barrière d'envoi contournée")
    if errors:
        raise SystemExit("\n".join(errors[:30]))
    print("VALIDATION OK — 500 contacts, aucun message assemblé dans le CSV")
    print("Variantes CV :", dict(Counter(row["Variante CV"] for row in rows)))
    print("Confiance email :", dict(Counter(row["Confiance email"] for row in rows)))
    print("Aucun envoi autorisé automatiquement.")


if __name__ == "__main__":
    main()
