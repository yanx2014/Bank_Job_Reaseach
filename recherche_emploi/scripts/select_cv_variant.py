#!/usr/bin/env python3
"""Recommande le CV adapté à une offre à partir de son titre et de sa description."""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "cv_variants.json"


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", text.lower()).strip()


def score_variant(text: str, keywords: list[str]) -> tuple[int, list[str]]:
    matches = [keyword for keyword in keywords if normalize(keyword) in text]
    return len(matches), matches


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True, help="Intitulé exact de l’offre")
    parser.add_argument("--description", default="", help="Description de l’offre")
    args = parser.parse_args()

    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    text = normalize(f"{args.title} {args.title} {args.description}")
    ranked = []
    for key, variant in config["variants"].items():
        score, matches = score_variant(text, variant["keywords"])
        ranked.append((score, variant["priority"], key, matches, variant))
    ranked.sort(key=lambda item: (-item[0], item[1]))
    score, _, key, matches, variant = ranked[0]
    if score == 0:
        key = config["default_variant"]
        variant = config["variants"][key]
        matches = []

    print(json.dumps({
        "variant": key,
        "cv_file": f"cv/pdf/{variant['filename']}",
        "target_title": variant["target_title"],
        "matched_keywords": matches,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
