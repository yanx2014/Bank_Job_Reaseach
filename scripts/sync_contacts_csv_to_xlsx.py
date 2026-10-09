#!/usr/bin/env python3
"""Synchronise le CSV canonique vers la feuille 'Tous les contacts' du XLSX."""

from __future__ import annotations

import argparse
import csv
from copy import copy
from pathlib import Path
from tempfile import NamedTemporaryFile

from openpyxl import load_workbook
from openpyxl.styles import Alignment
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CSV = ROOT / "runtime" / "private" / "contacts_bancaires.csv"
DEFAULT_XLSX = ROOT / "data" / "Contacts_bancaires_consolides_2026-09-07.xlsx"
SHEET_NAME = "Tous les contacts"


def read_csv(path: Path) -> list[list[str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))
    if not rows or not rows[0]:
        raise ValueError("Le CSV est vide.")
    headers = rows[0]
    if any(not header.strip() for header in headers):
        raise ValueError("Chaque colonne du CSV doit avoir un en-tête.")
    if len(set(headers)) != len(headers):
        raise ValueError("Les en-têtes du CSV doivent être uniques.")
    width = len(headers)
    for line_number, row in enumerate(rows, start=1):
        if len(row) != width:
            raise ValueError(
                f"Ligne {line_number}: {len(row)} cellules au lieu de {width}."
            )
    return rows


def copy_cell_style(source, target) -> None:
    if source.has_style:
        target._style = copy(source._style)
    if source.number_format:
        target.number_format = source.number_format
    target.alignment = copy(source.alignment)
    target.protection = copy(source.protection)


def format_template_variables(sheet, headers: list[str], target_rows: int) -> None:
    """Rend les variables lisibles sans assembler les messages dans le classeur."""
    widths = {
        "variable1": 32,
        "variable2": 18,
        "variable3": 52,
        "variable4": 52,
        "variable5": 44,
        "variable6": 48,
    }
    for field, width in widths.items():
        column_index = headers.index(field) + 1
        column_letter = get_column_letter(column_index)
        sheet.column_dimensions[column_letter].width = width
        for row_index in range(2, target_rows + 1):
            cell = sheet.cell(row_index, column_index)
            cell.alignment = Alignment(
                horizontal="left", vertical="top", wrap_text=True
            )
    for row_index in range(2, target_rows + 1):
        sheet.row_dimensions[row_index].height = max(
            sheet.row_dimensions[row_index].height or 15, 90
        )


def sync(csv_path: Path, xlsx_path: Path) -> tuple[int, int]:
    rows = read_csv(csv_path)
    workbook = load_workbook(xlsx_path)
    if SHEET_NAME not in workbook.sheetnames:
        raise KeyError(f"Feuille absente du classeur: {SHEET_NAME}")
    sheet = workbook[SHEET_NAME]

    previous_rows = sheet.max_row
    previous_columns = sheet.max_column
    target_rows = len(rows)
    target_columns = len(rows[0])

    template_data_row = 2 if previous_rows >= 2 else 1
    for row_index in range(1, max(previous_rows, target_rows) + 1):
        for column_index in range(1, max(previous_columns, target_columns) + 1):
            sheet.cell(row_index, column_index).value = None

    for row_index, row in enumerate(rows, start=1):
        for column_index, value in enumerate(row, start=1):
            cell = sheet.cell(row_index, column_index)
            cell.value = value
            if row_index > previous_rows or column_index > previous_columns:
                style_row = 1 if row_index == 1 else template_data_row
                style_column = min(column_index, max(previous_columns, 1))
                copy_cell_style(sheet.cell(style_row, style_column), cell)

    format_template_variables(sheet, rows[0], target_rows)

    last_cell = f"{get_column_letter(target_columns)}{target_rows}"
    if sheet.auto_filter.ref:
        sheet.auto_filter.ref = f"A1:{last_cell}"
    for table in sheet.tables.values():
        table.ref = f"A1:{last_cell}"

    xlsx_path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        suffix=".xlsx", prefix="contacts_sync_", dir=xlsx_path.parent, delete=False
    ) as temporary:
        temporary_path = Path(temporary.name)
    try:
        workbook.save(temporary_path)
        verification = load_workbook(temporary_path, read_only=True, data_only=False)
        verified_sheet = verification[SHEET_NAME]
        if verified_sheet.max_row != target_rows or verified_sheet.max_column < target_columns:
            raise RuntimeError("La vérification du classeur synchronisé a échoué.")
        verification.close()
        temporary_path.replace(xlsx_path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()

    return target_rows - 1, target_columns


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--xlsx", type=Path, default=DEFAULT_XLSX)
    args = parser.parse_args()
    contacts, columns = sync(args.csv, args.xlsx)
    print(f"Synchronisation terminée: {contacts} contacts, {columns} colonnes.")


if __name__ == "__main__":
    main()
