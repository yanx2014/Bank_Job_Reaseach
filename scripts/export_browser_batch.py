#!/usr/bin/env python3
"""Exporte un petit lot de profils à lire dans le navigateur authentifié."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("start", type=int)
    parser.add_argument("end", type=int)
    args = parser.parse_args()
    with (ROOT / "runtime" / "private" / "contacts_bancaires.csv").open(
        encoding="utf-8-sig", newline=""
    ) as stream:
        rows = list(csv.DictReader(stream))
    output = []
    for row in rows[args.start - 1 : args.end]:
        url = row["Source LinkedIn"]
        if "/details/experience/" not in url:
            url = url.rstrip("/") + "/details/experience/"
        output.append({"ID": row["ID"], "Contact": row["Contact"], "url": url})
    print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()
