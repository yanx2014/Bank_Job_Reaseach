#!/usr/bin/env python3
"""Retourne le CV canonique correspondant à la langue de l'offre."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "cv_variants.json"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--language",
        choices=("fr", "en"),
        required=True,
        help="Langue originale de l'offre, déjà détectée et verrouillée.",
    )
    parser.add_argument("--title", default="", help="Conservé pour compatibilité ; n'influence pas le CV")
    parser.add_argument("--description", default="", help="Conservé pour compatibilité ; n'influence pas le CV")
    args = parser.parse_args()

    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    canonical = config["canonical_cvs"][args.language]

    print(json.dumps({
        "mode": config["mode"],
        "language": args.language,
        "variant": canonical["id"],
        "cv_file": canonical["path"],
        "filename": canonical["filename"],
        "offer_specific_adaptation": False
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
