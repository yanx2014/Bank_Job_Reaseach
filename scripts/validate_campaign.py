#!/usr/bin/env python3
"""Valide le périmètre complet sans modifier les données."""

import csv
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "contacts_bancaires.csv"
REQUIRED = [
    "Prénom d'appel", "Verticale / activité", "Équipe / périmètre",
    "Fonction ciblée", "Variante CV", "Nom fichier CV", "Fait groupe vérifié",
    "Fait profil vérifié", "Source groupe", "Source profil", "Angle message",
    "Identifiant brouillon", "Message de motivation final", "Dossier entretien",
]

def main():
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    errors = []
    ids = [row["ID"] for row in rows]
    if len(rows) != 500 or len(set(ids)) != 500:
        errors.append(f"Périmètre invalide : {len(rows)} lignes, {len(set(ids))} ID")
    for row in rows:
        missing = [field for field in REQUIRED if not row.get(field, "").strip()]
        if missing:
            errors.append(f"ID {row['ID']} : champs manquants {missing}")
        message = row.get("Message de motivation final", "")
        if "${" in message or re.search(r"\[[^\]]+\]", message):
            errors.append(f"ID {row['ID']} : variable non résolue")
        try:
            if int(row.get("Nombre de mots", "999")) > 120:
                errors.append(f"ID {row['ID']} : message trop long")
        except ValueError:
            errors.append(f"ID {row['ID']} : nombre de mots invalide")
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
    print("VALIDATION OK — 500 contacts")
    print("Variantes CV :", dict(Counter(row["Variante CV"] for row in rows)))
    print("Confiance email :", dict(Counter(row["Confiance email"] for row in rows)))
    print("Aucun envoi autorisé automatiquement.")

if __name__ == "__main__":
    main()
