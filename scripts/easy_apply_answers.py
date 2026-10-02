#!/usr/bin/env python3
"""Append or update verified LinkedIn Easy Apply answers, keyed by offer and field."""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path

import job_registry as registry

PATH = registry.REPO_ROOT / 'data' / 'linkedin_easy_apply_answers.csv'
FIELDS = [
    'canonical_key', 'section', 'field_key', 'question_text', 'answer_value',
    'answer_status', 'reusable_fact_key', 'source', 'observed_at_utc',
    'correction_reason', 'notes',
]
STATUSES = {'submitted', 'entered', 'selected', 'omitted', 'pending', 'rejected', 'redacted'}
FORBIDDEN_KEYS = {'password', 'otp', 'government_id', 'birth_date', 'home_address', 'phone_number'}


def load() -> list[dict[str, str]]:
    with PATH.open(newline='', encoding='utf-8') as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != FIELDS:
            raise registry.RegistryError('answer CSV header mismatch')
        rows = list(reader)
    if any(None in row for row in rows):
        raise registry.RegistryError('malformed answer CSV')
    return rows


def validate(rows: list[dict[str, str]]) -> None:
    offer_keys = {str(record['canonical_key']) for record in registry.load_csv()}
    seen = set()
    for row in rows:
        if set(row) != set(FIELDS):
            raise registry.RegistryError('answer field mismatch')
        if row['canonical_key'] not in offer_keys:
            raise registry.RegistryError('answer refers to unknown offer')
        key = (row['canonical_key'], row['field_key'])
        if key in seen or not row['field_key'] or not row['source']:
            raise registry.RegistryError('duplicate or incomplete answer key')
        seen.add(key)
        if row['answer_status'] not in STATUSES:
            raise registry.RegistryError('invalid answer status')
        if row['field_key'] in FORBIDDEN_KEYS and row['answer_value']:
            raise registry.RegistryError('private identifiers must not be persisted in this answer file')
        if row['answer_status'] in {'submitted', 'entered', 'selected'} and not row['answer_value']:
            raise registry.RegistryError('a positive answer status requires a value')


def save(rows: list[dict[str, str]]) -> None:
    validate(rows)
    with io.StringIO(newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        registry.atomic_text(PATH, handle.getvalue())


def upsert(items: list[dict[str, str]]) -> int:
    rows = load()
    positions = {(row['canonical_key'], row['field_key']): index for index, row in enumerate(rows)}
    for row in items:
        key = (row.get('canonical_key'), row.get('field_key'))
        index = positions.get(key)
        if index is None:
            positions[key] = len(rows)
            rows.append(row)
        else:
            old = rows[index]
            if old['answer_status'] == 'submitted' and (
                old['answer_value'] != row['answer_value'] or row['answer_status'] != 'submitted'
            ) and not row['correction_reason']:
                raise registry.RegistryError('submitted answer change requires correction_reason')
            rows[index] = row
    save(rows)
    return len(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['validate', 'upsert'])
    parser.add_argument('--json-file', type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'upsert':
            if args.json_file is None:
                parser.error('upsert requires --json-file')
            items = json.loads(args.json_file.read_text(encoding='utf-8'))
            if not isinstance(items, list):
                raise registry.RegistryError('expected JSON list')
            count = upsert(items)
        else:
            rows = load()
            validate(rows)
            count = len(rows)
        print(f'VALID: {count} form answers, unique by offer and field')
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
