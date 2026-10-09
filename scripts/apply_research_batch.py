#!/usr/bin/env python3
"""Applique un lot de recherche vérifié au CSV canonique, sans générer d'email."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CSV = ROOT / "runtime" / "private" / "contacts_bancaires.csv"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("batch", type=Path)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    args = parser.parse_args()

    payload = json.loads(args.batch.read_text(encoding="utf-8"))
    records = payload.get("records", [])
    if not records:
        raise ValueError("Le lot ne contient aucun enregistrement.")

    with args.csv.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        fieldnames = list(reader.fieldnames or [])

    by_id = {row.get("ID", ""): row for row in rows}
    seen: set[str] = set()
    for record in records:
        record_id = str(record.get("ID", "")).strip()
        if not record_id or record_id not in by_id:
            raise KeyError(f"ID absent du CSV : {record_id!r}")
        if record_id in seen:
            raise ValueError(f"ID dupliqué dans le lot : {record_id}")
        seen.add(record_id)
        for field, value in record.items():
            if field == "ID":
                continue
            if field not in fieldnames:
                fieldnames.append(field)
            by_id[record_id][field] = str(value)
        by_id[record_id]["Statut personnalisation"] = "En cours"

    for field in ("Statut email", "Confiance email", "Source email", "Statut brouillon", "Statut envoi"):
        if field not in fieldnames:
            fieldnames.append(field)
    for record_id in seen:
        row = by_id[record_id]
        row["Statut email"] = row.get("Statut email", "") or "À vérifier"
        row["Statut brouillon"] = row.get("Statut brouillon", "") or "À générer"
        row["Statut envoi"] = row.get("Statut envoi", "") or "BLOQUÉ — email et validation humaine requis"

    with args.csv.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Lot {payload.get('batch_id', args.batch.stem)} appliqué : {len(seen)} lignes.")


if __name__ == "__main__":
    main()
