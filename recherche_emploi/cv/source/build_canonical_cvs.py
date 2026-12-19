#!/usr/bin/env python3
"""Construit uniquement les deux CV canoniques français et anglais."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

SOURCE_DIR = Path(__file__).resolve().parent
PDF_DIR = SOURCE_DIR.parent / "pdf"
DOCUMENTS = {
    "fr": ("CV_Yann-Emmanuel_BROU.tex", "CV_Yann-Emmanuel_BROU.pdf"),
    "en": ("CV_Yann-Emmanuel_BROU_EN.tex", "CV_Yann-Emmanuel_BROU_EN.pdf"),
}

def build(source_name: str, output_name: str) -> Path:
    xelatex = shutil.which("xelatex")
    if not xelatex:
        raise SystemExit("xelatex est requis pour construire les CV canoniques.")
    source = SOURCE_DIR / source_name
    output = PDF_DIR / output_name
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [xelatex, "-interaction=nonstopmode", "-halt-on-error",
         f"-jobname={output.stem}", f"-output-directory={PDF_DIR}", str(source)],
        cwd=SOURCE_DIR,
        check=True,
    )
    for suffix in (".aux", ".log", ".out"):
        (PDF_DIR / f"{output.stem}{suffix}").unlink(missing_ok=True)
    return output

def main() -> None:
    for language, (source, output) in DOCUMENTS.items():
        print(f"{language}: {build(source, output)}")

if __name__ == "__main__":
    main()
