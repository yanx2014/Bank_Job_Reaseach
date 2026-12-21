"""Codex analyst adapter using structured noninteractive sessions.

The subprocess runs read-only and receives only the job evidence plus candidate skill
reference required for analysis. Test harnesses inject an in-process analyst.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path


class CodexAnalyst:
    def __init__(self, root: Path, schema: Path, executable: str | None = None):
        self.root = root
        self.schema = schema
        self.executable = executable or shutil.which("codex.cmd") or shutil.which("codex")
        self.session_id = None

    def analyze(self, listing: dict, snapshot: dict, handoff: dict) -> dict:
        if not self.executable:
            raise RuntimeError("Codex CLI unavailable")
        authorization_path = self.root / "runtime/private/search/analyst_data_authorization.json"
        authorization = json.loads(authorization_path.read_text(encoding="utf-8")) if authorization_path.exists() else {}
        if authorization.get("destination") != "Codex" or authorization.get("purpose") != "job-offer analysis" or authorization.get("approved") is not True:
            raise RuntimeError("Private analyst data authorization required")
        policy = json.loads((self.root / "config/eligibility_policy.json").read_text(encoding="utf-8"))
        skills = (self.root / "runtime/private/search/candidate_skills.md").read_text(encoding="utf-8")
        instructions = (self.root / "skills/search-common/references/job-offer-analyst.md").read_text(encoding="utf-8")
        profile = json.loads((self.root / "profile/job_application/candidate_profile.json").read_text(encoding="utf-8"))
        candidate_evidence = {key: profile.get(key) for key in ("canonical_experiences", "canonical_education", "skills", "certifications")}
        payload = json.dumps({"listing": listing, "snapshot": snapshot,
                              "policy": policy, "skills": skills, "candidate_evidence": candidate_evidence, "handoff": handoff},
                             ensure_ascii=False)
        if self.session_id:
            command = [self.executable, "exec", "resume", "--json",
                       "--output-schema", str(self.schema), self.session_id]
        else:
            command = [self.executable, "exec", "--sandbox", "read-only", "--json",
                       "--output-schema", str(self.schema), "-C", str(self.root)]
        # A fresh analyst object starts the new session at the ten-offer boundary.
        proc = subprocess.run(command + ["-"], input=instructions + "\n" + payload,
                              cwd=self.root, text=True, encoding="utf-8", capture_output=True, timeout=180)
        if proc.returncode:
            raise RuntimeError("Codex analyst invocation failed")
        output = None
        for line in proc.stdout.splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("type") == "thread.started":
                self.session_id = event.get("thread_id")
            if event.get("type") == "item.completed":
                item = event.get("item", {})
                if item.get("type") == "agent_message":
                    output = item.get("text")
        if not output:
            raise RuntimeError("No structured analyst response")
        return json.loads(output)
