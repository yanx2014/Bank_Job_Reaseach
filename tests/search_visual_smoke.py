"""Record actual fixture E2E test execution in a browser-rendered output report.

This is a local verification command, not the live provider acceptance test.
It preserves the original process output and labels screenshots/videos as
fixture test reports. A nonzero test exit is propagated.
"""
from __future__ import annotations

import argparse
import html
import os
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

from ats_automation.search.visual_evidence import EvidenceRun

REPO = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan-id", default="2026-12-20-job-search-algorithm-2a8dc6c3")
    parser.add_argument("--run-id", default=None)
    parser.add_argument("--pattern", default="test_search_e2e.py")
    args = parser.parse_args()
    subprocess.run([sys.executable, str(REPO / "scripts/cleanup_visual_evidence.py"), "--repo", str(REPO)], check=True)
    run_id = args.run_id or f"visual-{uuid.uuid4().hex[:12]}"
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO, text=True).strip()
    ref = head + (" (working tree changes present)" if dirty else "")
    evidence = EvidenceRun(REPO, run_id, args.plan_id, ref)
    output = REPO / "runtime/private/verification/results" / run_id
    output.mkdir(parents=True, exist_ok=False)
    command = [sys.executable, "-m", "unittest", "discover", "-s", "tests",
               "-p", args.pattern, "-v"]
    if not list((REPO / "tests").glob(args.pattern)):
        raise ValueError("No matching test files; refusing an empty verification run")
    environment = {**os.environ, "PYTHONPATH": str(REPO / "src"), "PYTHONUNBUFFERED": "1"}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        started = datetime.now(timezone.utc)
        context = browser.new_context(viewport={"width": 1280, "height": 850},
                                      record_video_dir=str(evidence.directory / "videos"),
                                      record_video_size={"width": 1280, "height": 850})
        page = context.new_page()
        page.set_content("""<!doctype html><meta charset="utf-8">
<style>body{background:#eef1f7;color:#152541;font:16px system-ui;margin:30px}
h1{font-size:30px;margin:0}main{background:white;border:1px solid #d5dce7;padding:24px;
border-radius:8px}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:16px Consolas,monospace;
line-height:1.55}.status{font-weight:bold;font-size:20px;padding:12px;background:#dce7f7}</style>
<h1>AI Application · Fixture QA execution</h1>
<p>Browser-rendered report of actual local test process output. No live provider claim.</p>
<main><p id="ref"></p><p id="command"></p><div id="status" class="status">Running</div>
<pre id="output"></pre></main>"""+f"<p>Run ID: {html.escape(run_id)}</p>")
        page.locator("#ref").evaluate("(el, val) => el.textContent = 'Source: ' + val", ref)
        page.locator("#command").evaluate("(el, val) => el.textContent = val",
                                          "python -m unittest discover -s tests -p " + args.pattern + " -v")
        chunks = []
        try:
            with subprocess.Popen(command, cwd=REPO, env=environment, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                  errors="replace") as process:
                assert process.stdout is not None
                for line in process.stdout:
                    chunks.append(line)
                    print(line.rstrip(), flush=True)
                    page.locator("#output").evaluate("(el,val) => el.textContent += val", line)
                exit_code = process.wait()
            log = "".join(chunks)
            if "Ran 0 tests" in log:
                exit_code = 1
            (output / "test-output.txt").write_text(log, encoding="utf-8")
            outcome = "PASS" if exit_code == 0 else "FAIL"
            page.locator("#status").evaluate(
                "(el,val)=>{el.textContent=val;el.style.background=val.startsWith('PASS')?'#d7f0df':'#f9dadd'}",
                f"{outcome} · Process exited with code {exit_code}")
            evidence.capture_screenshot(page, "Executed fixture test report", args.pattern,
                                        outcome, "test-results")
            # Leave the final status legible in the recorded report.
            page.wait_for_timeout(1200)
            recording = page.video
        finally:
            context.close()
        if recording is None:
            raise RuntimeError("Browser did not return a recording")
        destination = evidence.video_path("test-execution")
        recording.save_as(str(destination))
        # Playwright's original file is not presentation evidence; remove through its own API.
        recording.delete()
        evidence.register_video(destination, "Fixture test report recording", args.pattern,
                                outcome, created_at=started)
        browser.close()
    index = evidence.finalize()
    print(f"Actual output: {output / 'test-output.txt'}")
    print(f"Visual gallery: {index}")
    print(f"Manifest: {evidence.manifest}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
