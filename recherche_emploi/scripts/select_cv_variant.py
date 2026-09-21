#!/usr/bin/env python3
"""Retourne le CV canonique à utiliser pour toute candidature."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "cv_variants.json"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", default="", help="Conservé pour compatibilité ; n'influence pas le CV")
    parser.add_argument("--description", default="", help="Conservé pour compatibilité ; n'influence pas le CV")
    parser.parse_args()

    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    canonical = config["canonical_cv"]

    print(json.dumps({
        "mode": config["mode"],
        "variant": canonical["id"],
        "cv_file": canonical["path"],
        "filename": canonical["filename"],
        "offer_specific_adaptation": False
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
