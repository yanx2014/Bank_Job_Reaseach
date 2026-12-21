"""Versioned private candidate skills, with conservative evidence-aware aliases."""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from dataclasses import replace
from pathlib import Path
from typing import Any

from ..eligibility import EligibilityPolicy


SOURCE_TIERS = {"verified_profile", "candidate_inventory", "linkedin_self_reported", "certification_foundation"}
DIRECT_TIERS = {"verified_profile", "candidate_inventory"}
ALIAS_GROUPS = (
    ("OpenAI Codex", "Codex"),
    ("Model Context Protocol (MCP)", "MCP", "MCP servers", "MCP and MCP servers", "Model Context Protocol"),
    ("LLM/agent evaluation", "LLM Evaluation", "agent evaluation"),
    ("database management and administration", "Database Administration", "Database management"),
    ("business requirements gathering", "requirements gathering"),
    ("tool/function calling", "tool calling", "function calling", "Function calls"),
    ("retrieval-augmented generation (RAG)", "RAG", "retrieval augmented generation", "retrieval-augmented generation"),
    ("lead/prospect qualification", "prospect qualification", "lead qualification"),
    ("process improvement and workflow automation", "workflow improvement", "workflow automation", "process improvement"),
    ("AI-assisted planning", "AI-assisted planning and implementation"),
    ("implementation and testing", "AI-assisted testing"),
    ("advising", "Advisor"),
    ("REST APIs", "REST API", "REST"),
    ("Application Programming Interfaces (API)", "API", "APIs"),
    ("agent tools", "Agent tools"),
    ("message personalisation", "message personalization"),
)


def normalize_skill(value: str) -> str:
    # Preserve technology-significant punctuation such as C++ and C#.
    text = unicodedata.normalize("NFKC", value).casefold().strip()
    return re.sub(r"\s+", " ", text)


def _identity(value: str) -> str:
    """Canonical identity derived only from explicit aliases."""
    key = normalize_skill(value)
    for group in ALIAS_GROUPS:
        if key in {normalize_skill(item) for item in group}:
            return normalize_skill(group[0])
    return key


def _rows(text: str, heading: str) -> list[tuple[str, str]]:
    section = text.split(heading, 1)[1].split("\n## ", 1)[0]
    rows = []
    for line in section.splitlines():
        if line.startswith("| ") and line.endswith(" |"):
            category, values = (part.strip() for part in line.strip("|").split("|"))
            if category not in {"Category", "Area", "Languages"}:
                rows.append((category, values))
    return rows


def build_inventory(markdown: Path, eligibility_policy: Path) -> dict[str, Any]:
    """Compile the reviewed Markdown reference and verified skill policy."""
    text = markdown.read_text(encoding="utf-8")
    policy_bytes = eligibility_policy.read_bytes()
    entries: dict[str, dict[str, Any]] = {}

    def add(name: str, category: str, tier: str, source: str, aliases: tuple[str, ...] = ()):
        key = _identity(name)
        entry = entries.setdefault(key, {
            "id": "skill-" + hashlib.sha256(key.encode()).hexdigest()[:20],
            "name": name, "category": category, "aliases": [], "evidence": [],
        })
        candidates = [name, *aliases]
        for group in ALIAS_GROUPS:
            if key == normalize_skill(group[0]):
                candidates.extend(group)
        entry["aliases"] = sorted(set(entry["aliases"] + candidates), key=str.casefold)
        evidence = {"tier": tier, "source": source, "source_label": name}
        if evidence not in entry["evidence"]:
            entry["evidence"].append(evidence)

    policy_data = json.loads(policy_bytes)
    for name, aliases in policy_data["verified_skills"].items():
        add(name, "Existing verified profile", "verified_profile",
            "config/eligibility_policy.json#verified_skills", tuple(aliases))
    for category, values in _rows(text, "## Direct CV, project and profile evidence"):
        for name in values.split(", "):
            add(name, category, "candidate_inventory", "candidate_skills.md#direct-cv-project-and-profile-evidence")
    linkedin_section = text.split("## LinkedIn skills", 1)[1].split("\n## ", 1)[0]
    listed = re.findall(r"^\d+\. (.+)$", linkedin_section, re.MULTILINE)
    for name in listed:
        name = name.removesuffix(" (LinkedIn displays passed skill assessment)")
        add(name, "LinkedIn", "linkedin_self_reported", "candidate_skills.md#linkedin-skills")
    for category, values in _rows(text, "## Claude Certified Developer"):
        for name in values.split(", "):
            add(name, category, "certification_foundation",
                "candidate_skills.md#claude-certified-developer--foundations-ccdv-f")
    # Reject ambiguous alias collisions; merge only intentional aliases represented
    # by the verified profile's alias sets, so aliases cannot inflate skill counts.
    merged: dict[str, dict[str, Any]] = {}
    owners: dict[str, str] = {}
    for key, entry in entries.items():
        matches = {owners[normalize_skill(alias)] for alias in entry["aliases"]
                   if normalize_skill(alias) in owners}
        if len(matches) > 1:
            raise ValueError(f"Ambiguous aliases for {entry['name']}")
        target = next(iter(matches), key)
        if target != key:
            current = merged[target]
            current["aliases"] = sorted(set(current["aliases"] + entry["aliases"]), key=str.casefold)
            current["evidence"].extend(e for e in entry["evidence"] if e not in current["evidence"])
        else:
            merged[key] = entry
        for alias in merged[target]["aliases"]:
            owners[normalize_skill(alias)] = target
    return {
        "schema_version": 1,
        "markdown_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "policy_sha256": hashlib.sha256(policy_bytes).hexdigest(),
        "linkedin_displayed_count": len(listed),
        "skills": sorted(merged.values(), key=lambda item: item["name"].casefold()),
    }


def load_inventory(path: Path) -> dict[str, Any]:
    inventory = json.loads(path.read_text(encoding="utf-8"))
    if inventory.get("schema_version") != 1 or not isinstance(inventory.get("skills"), list):
        raise ValueError("Invalid skill inventory schema")
    seen_ids, seen_aliases = set(), {}
    for item in inventory["skills"]:
        if not isinstance(item, dict) or not item.get("id") or not item.get("name"):
            raise ValueError("Invalid skill record")
        if item["id"] in seen_ids:
            raise ValueError("Duplicate skill ID")
        seen_ids.add(item["id"])
        if not item.get("evidence") or any(
            e.get("tier") not in SOURCE_TIERS or not e.get("source") for e in item["evidence"]
        ):
            raise ValueError("Invalid skill provenance")
        if not item.get("aliases"):
            raise ValueError("Skill aliases required")
        for raw in item["aliases"]:
            alias = normalize_skill(raw)
            if alias in seen_aliases and seen_aliases[alias] != item["id"]:
                raise ValueError("Ambiguous skill alias")
            seen_aliases[alias] = item["id"]
    return inventory


def match_skill(inventory: dict, query: str, *, experience_required: bool = False) -> dict | None:
    key = normalize_skill(query)
    for item in inventory["skills"]:
        if key in {normalize_skill(alias) for alias in item["aliases"]}:
            if experience_required and not any(e["tier"] == "verified_profile" for e in item["evidence"]):
                return None
            return item
    return None


def skill_aliases(inventory: dict, *, experience_required: bool = False) -> dict[str, tuple[str, ...]]:
    return {
        item["name"]: tuple(item["aliases"]) for item in inventory["skills"]
        if not experience_required or any(e["tier"] == "verified_profile" for e in item["evidence"])
    }


def with_inventory(policy: EligibilityPolicy, inventory: dict) -> EligibilityPolicy:
    # Preserve legacy policy display names and map all known aliases to the same skill.
    alias_map = dict(policy.verified_skills)
    original = {normalize_skill(alias): name for name, aliases in alias_map.items()
                for alias in (name, *aliases)}
    for item in inventory["skills"]:
        anchors = {original[normalize_skill(alias)] for alias in item["aliases"]
                   if normalize_skill(alias) in original}
        if len(anchors) > 1:
            # Distinct profile competencies may overlap in colloquial terms.
            # Do not broaden an ambiguous match automatically.
            continue
        name = next(iter(anchors), item["name"])
        alias_map[name] = tuple(dict.fromkeys((*alias_map.get(name, ()), *item["aliases"])))
    return replace(policy, verified_skills=alias_map)


def write_inventory(markdown: Path, policy: Path, output: Path) -> dict:
    inventory = build_inventory(markdown, policy)
    output.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return load_inventory(output)
