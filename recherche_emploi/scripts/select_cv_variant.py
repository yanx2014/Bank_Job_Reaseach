#!/usr/bin/env python3
"""Retourne le CV canonique correspondant à la langue de l'offre."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "cv_variants.json"

def select_canonical_cv(language: str) -> dict[str, object]:
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    canonical = config["canonical_cvs"][language]
    return {
        "mode": config["mode"],
        "language": language,
        "canonical_cv": canonical["id"],
        "variant": canonical["id"],
        "cv_file": canonical["path"],
        "filename": canonical["filename"],
        "offer_specific_adaptation": False,
    }

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--language", choices=("fr", "en"), required=True)
    parser.add_argument("--title", default="", help="Compatibilité ; sans effet sur le CV.")
    parser.add_argument("--description", default="", help="Compatibilité ; sans effet sur le CV.")
    args = parser.parse_args()
    print(json.dumps(select_canonical_cv(args.language), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
