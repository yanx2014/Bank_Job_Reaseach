"""Read-only search skills command entry point."""
from __future__ import annotations

import argparse
import asyncio
import json
import subprocess
import sys
from pathlib import Path

from .catalog import row, load_catalog, write_catalog, revision, select_companies, DEFERRED_PROVIDERS
from .engine import Engine
from .agent_runtime import CodexAnalyst
from .discovery import adapter_for, provider_for_url
from .adapters.playwright_port import ReadOnlyPlaywrightPort
from .adapters.source_receipt import SourceReceiptPort
from .health import check_url
from .query_plan import load_query_policy, planned_targets


def bootstrap(root: Path) -> Path:
    directory = root / "runtime/private/search"
    directory.mkdir(parents=True, exist_ok=True)
    for filename, rows in (
        ("tracked_companies.csv", []),
        ("approved_job_boards.csv", [
            row("linkedin", "LinkedIn", "https://www.linkedin.com/jobs/", "linkedin",
                enabled="true", approval="approved"),
            row("indeed", "Indeed", "https://www.indeed.com/jobs", "indeed",
                enabled="true", approval="approved"),
            row("gmail-alerts", "Gmail job alerts", "", "gmail_alerts",
                enabled="false", approval="disabled", notes="Deferred from current search plan"),
        ]),
    ):
        path = directory / filename
        if not path.exists():
            write_catalog(path, rows, revision(path), approve_ids=tuple(entry["id"] for entry in rows))
    return directory


def target_rows(rows: list[dict], policy: dict | None = None) -> list[dict]:
    """Expand selected target markets in policy order."""
    if policy is not None:
        return planned_targets(rows, policy)
    result = []
    for market in ("US", "FR", "GB"):
        for entry in rows:
            if entry.get("market") not in (market, "all"):
                continue
            result.append({**entry, "market": market,
                           "company": entry.get("company") or entry.get("name", "")})
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    plan = commands.add_parser("plan-platforms")
    plan.add_argument("names", nargs="*")
    observation = commands.add_parser("observe-authenticated-target")
    observation.add_argument("platform", choices=("linkedin", "indeed"))
    observation.add_argument("--market", choices=("US", "FR", "GB"), default="US")
    observation.add_argument("--target-id")
    for mode in ("company", "tracked", "platforms"):
        command = commands.add_parser(mode)
        command.add_argument("names", nargs="*")
        command.add_argument("--count", type=int, default=100)
        command.add_argument("--all", action="store_true")
        command.add_argument("--workers", type=int, default=3, help="Initial worker concurrency")
        command.add_argument("--max-workers", type=int, help="Adaptive worker upper bound")
        command.add_argument("--background", action="store_true")
    status = commands.add_parser("status")
    status.add_argument("run_id")
    resume = commands.add_parser("resume")
    resume.add_argument("run_id")
    resume.add_argument("--workers", type=int, default=3)
    resume.add_argument("--max-workers", type=int)
    health = commands.add_parser("health")
    health.add_argument("--catalog", choices=("companies", "boards", "both"), default="both")
    add = commands.add_parser("propose")
    add.add_argument("catalog", choices=("companies", "boards"))
    add.add_argument("id")
    add.add_argument("name")
    add.add_argument("url")
    add.add_argument("--provider", default="company_site")
    approve = commands.add_parser("approve")
    approve.add_argument("catalog", choices=("companies", "boards"))
    approve.add_argument("id")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    cleanup = root / "scripts/cleanup_visual_evidence.py"
    if cleanup.is_file():
        subprocess.run([sys.executable, str(cleanup), "--repo", str(root)], check=True, stdout=sys.stderr)
    directory = bootstrap(root)
    if args.command == "init":
        print(directory)
        return 0
    catalog_paths = {"companies": directory / "tracked_companies.csv",
                     "boards": directory / "approved_job_boards.csv"}
    if args.command == "plan-platforms":
        rows = select_companies(load_catalog(catalog_paths["boards"]), count=None,
                                names=tuple(args.names))
        print(json.dumps(planned_targets(rows, load_query_policy(root)), indent=2))
        return 0
    if args.command == "observe-authenticated-target":
        from .live_account_search import observe_configured_target
        result = asyncio.run(observe_configured_target(root, args.platform, args.market, args.target_id))
        print(json.dumps(result, sort_keys=True))
        return 0 if result.get("destination_verified") is True else 1
    if args.command in ("propose", "approve"):
        path = catalog_paths[args.catalog]
        current_revision = revision(path)
        rows = load_catalog(path)
        if args.command == "propose":
            rows.append(row(args.id, args.name, args.url, args.provider))
        else:
            for entry in rows:
                if entry["id"] == args.id:
                    if entry["provider"] in DEFERRED_PROVIDERS:
                        raise ValueError("Source is deferred from the current search plan")
                    entry.update(approval="approved", enabled="true")
                    break
            else:
                raise ValueError("Unknown catalog entry")
        write_catalog(path, rows, current_revision, approve_ids=(args.id,) if args.command == "approve" else ())
        print(path)
        return 0
    if args.command == "health":
        paths = catalog_paths.values() if args.catalog == "both" else (catalog_paths[args.catalog],)
        report = []
        for path in paths:
            current_revision = revision(path)
            rows = load_catalog(path)
            for entry in rows:
                if entry["provider"] in DEFERRED_PROVIDERS:
                    report.append({"id": entry["id"], "reason": "source_deferred"})
                    continue
                if not entry["url"]:
                    report.append({"id": entry["id"], "reason": "connector_health_required"})
                    continue
                health = check_url(entry["url"])
                entry.update(health="healthy" if health.usable else "unusable",
                             checked_at=str(health.checked_at))
                report.append({"id": entry["id"], "status": health.status, "usable": health.usable,
                               "reason": health.reason, "final_url": health.final_url})
            write_catalog(path, rows, current_revision)
        print(json.dumps(report, indent=2))
        return 0
    from .store import SearchStore
    if args.command == "status":
        store = SearchStore(directory / "search.sqlite3")
        print(json.dumps({"tasks": store.tasks(args.run_id), "results": store.results(args.run_id)}, indent=2))
        return 0
    selector_path = directory / "browser_selectors.json"
    selectors = json.loads(selector_path.read_text(encoding="utf-8")) if selector_path.exists() else {}
    def configured_adapter(entry):
        provider = entry["provider"]
        if provider == "company_site":
            provider = provider_for_url(entry["url"])
        browser = ReadOnlyPlaywrightPort(selectors) if provider in selectors else None
        fallback = SourceReceiptPort(directory / "source_receipts")
        if browser is None and fallback.has_receipt(provider, entry):
            browser = fallback
        return adapter_for(provider, browser=browser)
    engine = Engine(root, configured_adapter,
                    lambda: CodexAnalyst(root, root / "schemas/search_offer_checklist.schema.json"),
                    args.workers, args.max_workers)
    if args.command == "resume":
        print(asyncio.run(engine.execute([], run_id=args.run_id)))
        return 0
    if args.command == "company":
        if not 1 <= len(args.names) <= 3:
            raise ValueError("Supply 1–3 verified career URLs; named catalog companies can use tracked")
        rows = [row(str(index), url, url, "company_site", enabled="true", approval="approved")
                for index, url in enumerate(args.names)]
    elif args.command == "tracked":
        rows = select_companies(load_catalog(catalog_paths["companies"]),
                                count=None if args.all else args.count, names=tuple(args.names))
    else:
        rows = select_companies(load_catalog(catalog_paths["boards"]), count=None, names=tuple(args.names))
    targets = target_rows(rows, load_query_policy(root))
    if not targets:
        raise ValueError("No approved and usable targets")
    if args.background:
        identifier = engine.store.create_run({"mode": args.command}, targets)
        command = [sys.executable, "-m", "ats_automation.search.cli", "--root", str(root),
                   "resume", identifier, "--workers", str(args.workers)]
        if args.max_workers is not None:
            command.extend(("--max-workers", str(args.max_workers)))
        log = directory / f"background-{identifier}.log"
        with log.open("w", encoding="utf-8") as stream:
            subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        print(identifier)
    else:
        print(asyncio.run(engine.execute(targets, request={"mode": args.command})))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
