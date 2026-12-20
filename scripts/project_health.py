"""Read-only checks of an exact local source revision and core data contracts."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def verify_release(ref: str) -> str:
    expected = git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}")
    actual = git("rev-parse", "HEAD")
    if actual != expected:
        raise ValueError("Checkout does not match the requested release")
    if git("status", "--porcelain", "--untracked-files=normal"):
        raise ValueError("Release checkout has uncommitted changes")
    return actual


def documentation_links() -> None:
    for source in (ROOT / "README.md", ROOT / "docs/README.md", ROOT / "docs/decisions/README.md"):
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", source.read_text(encoding="utf-8")):
            if "://" in target or target.startswith("#"):
                continue
            if not (source.parent / target.split("#", 1)[0]).is_file():
                raise ValueError(f"Broken documentation link in {source.relative_to(ROOT)}: {target}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", help="Require a clean checkout of this commit or tag")
    args = parser.parse_args()
    try:
        revision = verify_release(args.ref) if args.ref else git("rev-parse", "HEAD")
        documentation_links()
        for script, *arguments in (
            ("job_registry.py", "validate"),
            ("candidate_sources.py",),
            ("select_cover_letter_evidence.py", "coverage"),
            ("job_tracking.py", "validate"),
            ("job_search_policy.py",),
        ):
            subprocess.run([sys.executable, str(ROOT / "scripts" / script), *arguments], cwd=ROOT, check=True)
        print(json.dumps({"revision": revision, "health": "passed", "exact_release": bool(args.ref)}))
    except (ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Health check failed: {exc}\n")


if __name__ == "__main__":
    main()
