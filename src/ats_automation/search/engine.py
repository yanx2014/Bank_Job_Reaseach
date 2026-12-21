"""Asynchronous search with deterministic qualification, persistent checkpoints and reports."""
from __future__ import annotations

import asyncio
import hashlib
import json
import uuid
from datetime import datetime, UTC, date
from pathlib import Path

from .checklist import qualify, result
from .catalog import DEFERRED_PROVIDERS
from .concurrency import AdaptiveGate, transient_reason
from .identity import digest
from .prefilter import prefilter, load_rules
from .rule_learning import proposals
from .store import SearchStore, IdentityConflict


def version_fingerprint(root: Path) -> str:
    """Bind reuse to policy, skills and application history versions."""
    files = ("config/eligibility_policy.json", "config/search_elimination_rules.json",
             "recherche_emploi/config/job_search_keywords.json",
             "runtime/private/search/candidate_skills.md", "runtime/private/search/candidate_skills.json",
             "profile/job_application/candidate_profile.json",
             "data/job_tracking/applications.csv", "data/job_tracking/job_offers.csv",
             "data/job_application_registry.csv", "src/ats_automation/search/checklist.py",
             "src/ats_automation/search/prefilter.py", "schemas/search_offer_checklist.schema.json",
             "skills/search-common/references/job-offer-analyst.md")
    h = hashlib.sha256()
    for name in files:
        path = root / name
        h.update(name.encode())
        if path.exists():
            h.update(path.read_bytes())
    return h.hexdigest()


class Engine:
    """Coordinate bounded independent workers; per-run dedup prevents repeated analysis."""

    def __init__(self, root: Path, adapter_factory, analyst_factory, workers: int = 3,
                 max_workers: int | None = None):
        maximum = (1 if workers == 1 else min(workers * 2, 20)) if max_workers is None else max_workers
        if not 1 <= workers <= maximum <= 20:
            raise ValueError("Workers must satisfy 1 <= initial <= maximum <= 20")
        self.root = root
        self.store = SearchStore(root / "runtime/private/search/search.sqlite3")
        self.adapter_factory = adapter_factory
        self.analyst_factory = analyst_factory
        self.workers = workers
        self.max_workers = maximum

    async def execute(self, targets: list[dict], *, request: dict | None = None,
                      run_id: str | None = None) -> str:
        identifier = run_id or self.store.create_run(request or {}, targets)
        runner = uuid.uuid4().hex
        self.store.claim(identifier, runner)
        self.store.runner_id = (identifier, runner)
        tasks = [task for task in self.store.tasks(identifier) if task["state"] not in {"complete", "deferred"}]
        try:
            rules = load_rules(self.root / "config/search_elimination_rules.json")
        except BaseException:
            self.store.release(identifier, runner)
            raise
        gate = AdaptiveGate(initial=self.workers, maximum=self.max_workers,
                            on_change=lambda detail: self.store.trace(
                                identifier, "coordinator", "concurrency", "concurrency_adjustment", detail))
        self.store.trace(identifier, "coordinator", "concurrency", "concurrency_started",
                         {"initial": self.workers, "maximum": self.max_workers})
        queue: asyncio.Queue = asyncio.Queue(maxsize=self.max_workers * 4)
        visited: dict[tuple[str, str], asyncio.Future] = {}
        lock = asyncio.Lock()

        async def analyze(worker_index: int):
            worker = f"worker-{worker_index}"
            session = uuid.uuid4().hex
            analyst = self.analyst_factory()
            summaries = []
            previous_summary = []
            completed = 0
            self.store.trace(identifier, worker, session, "session_started", {})
            while True:
                job = await queue.get()
                try:
                    if job is None:
                        return
                    listing, adapter, completion = job
                    owner = False
                    offer_id = None
                    try:
                        offer_id, _ = self.store.resolve(listing)
                    except (ValueError, IdentityConflict) as exc:
                        self.store.trace(identifier, worker, session, "identity_review",
                                         {"url": listing.get("canonical_url"), "reason": type(exc).__name__})
                        completion.set_result(False)
                        continue
                    async with lock:
                        scope = (offer_id, str(listing.get("market", "")))
                        prior = visited.get(scope)
                        if prior is None:
                            visited[scope] = completion
                            owner = True
                    if not owner:
                        prior_ok = await prior
                        if prior_ok:
                            self.store.trace(identifier, worker, session, "duplicate_skipped", {"offer_id": offer_id})
                            completion.set_result(True)
                            continue
                        async with lock:
                            visited[scope] = completion
                    # No stale cached eligibility: fetch details unless a source can prove unchanged.
                    try:
                        async with gate.slot() as admission:
                            snapshot = await asyncio.to_thread(adapter.detail, listing)
                            admission["transient_failure"] = transient_reason(
                                str(snapshot.get("reason", "")) + str(snapshot.get("failure", "")))
                    except Exception as exc:
                        snapshot = {"complete": False, "text": "", "metadata": {},
                                    "failure": type(exc).__name__}
                    policy_version = version_fingerprint(self.root)
                    facts_identity = {key: listing.get(key) for key in ("market", "title", "company", "linkedin_fit")}
                    fingerprint = digest(json.dumps(snapshot, sort_keys=True, default=str) +
                                         json.dumps(facts_identity, sort_keys=True) + policy_version + date.today().isoformat())
                    cached = self.store.cached(offer_id, fingerprint)
                    if cached and cached["outcome"] != "NEEDS_REVIEW":
                        self.store.link_cached(identifier, offer_id, cached["id"])
                        self.store.trace(identifier, worker, session, "cached", {"offer_id": offer_id})
                        completion.set_result(True)
                        continue
                    disposition = prefilter(listing, snapshot, rules, today=date.today())
                    analyst_attempted = False
                    used_analyst = False
                    if disposition is None:
                        if not snapshot.get("complete"):
                            disposition = result("NEEDS_REVIEW", ["INCOMPLETE_POSTING"])
                        else:
                            try:
                                async with gate.slot() as admission:
                                    try:
                                        analyst_attempted = True
                                        facts = await asyncio.to_thread(analyst.analyze, listing, snapshot,
                                                                        {"prior_findings": previous_summary + summaries[-10:]})
                                    except Exception as exc:
                                        admission["transient_failure"] = transient_reason(type(exc).__name__ + " " + str(exc))
                                        raise
                                used_analyst = True
                                disposition = qualify(self.root, listing, snapshot, facts)
                            except Exception as exc:
                                disposition = result("NEEDS_REVIEW", ["ANALYST_ERROR:" + type(exc).__name__])
                    if version_fingerprint(self.root) != policy_version:
                        disposition = result("NEEDS_REVIEW", ["POLICY_OR_HISTORY_CHANGED"])
                    disposition.setdefault("market", listing.get("market", ""))
                    disposition["source_snapshot"] = {
                        "url": snapshot.get("url", listing["canonical_url"]),
                        "content_hash": digest(snapshot.get("text", "")),
                        "complete": bool(snapshot.get("complete")),
                    }
                    disposition["source_listing"] = {key: listing.get(key) for key in
                        ("source", "source_job_id", "canonical_url", "title", "company", "market", "provider_tenant", "requisition")}
                    # Review attempts may be retried on a later run without overwriting history.
                    record_fingerprint = fingerprint if disposition["outcome"] != "NEEDS_REVIEW" else digest(fingerprint + identifier)
                    evaluation = self.store.record(identifier, offer_id, record_fingerprint, disposition)
                    summary = {"offer_id": offer_id, "evaluation_id": evaluation,
                               "outcome": disposition["outcome"], "reasons": disposition["reasons"],
                               "analyst_used": analyst_attempted,
                               "analyst_completed": used_analyst,
                               "analyst_session": getattr(analyst, "session_id", None) if used_analyst else None}
                    summaries.append(summary)
                    self.store.trace(identifier, worker, session, "offer_completed", summary)
                    completion.set_result(bool(snapshot.get("complete")) and not any(reason.startswith("ANALYST_ERROR") for reason in disposition["reasons"]))
                    if used_analyst:
                        completed += 1
                    if completed == 10:
                        self.store.trace(identifier, worker, session, "session_rotation", {"findings": summaries,
                                                                                           "count": completed})
                        previous_summary = summaries[-10:]
                        session = uuid.uuid4().hex
                        analyst = self.analyst_factory()
                        completed = 0
                        summaries = []
                        self.store.trace(identifier, worker, session, "session_started", {})
                except Exception as exc:
                    if job is not None:
                        self.store.trace(identifier, worker, session, "worker_failure", {"reason": type(exc).__name__})
                        if not completion.done():
                            completion.set_result(False)
                finally:
                    queue.task_done()

        async def discover():
            # Preserve market priority across sources while bounding concurrent target discovery.
            semaphore = asyncio.Semaphore(self.max_workers)
            async def one(task):
                async with semaphore:
                    target = json.loads(task["target"])
                    if target.get("provider") in DEFERRED_PROVIDERS:
                        self.store.task_state(identifier, task["id"], "deferred", {"reason": "source_deferred", "pages": 0, "listings": 0})
                        return
                    self.store.task_state(identifier, task["id"], "running", {})
                    try:
                        adapter = self.adapter_factory(target)
                        async with gate.slot() as admission:
                            try:
                                discovered = await asyncio.to_thread(adapter.discover, target)
                                admission["transient_failure"] = transient_reason(discovered.reason)
                            except Exception as exc:
                                admission["transient_failure"] = transient_reason(type(exc).__name__ + " " + str(exc))
                                raise
                        completions = []
                        for listing in discovered.listings:
                            completion = asyncio.get_running_loop().create_future()
                            completions.append(completion)
                            await queue.put((listing, adapter, completion))
                        persisted = all(await asyncio.gather(*completions))
                        self.store.task_state(identifier, task["id"],
                            "complete" if discovered.complete and persisted else "partial",
                            {"reason": discovered.reason, "pages": discovered.pages,
                             "listings": len(discovered.listings)})
                    except Exception as exc:
                        self.store.task_state(identifier, task["id"], "partial",
                                              {"reason": type(exc).__name__})
            for market in ("US", "FR", "GB", "all", ""):
                selected = [task for task in tasks if json.loads(task["target"]).get("market", "") == market]
                await asyncio.gather(*(one(task) for task in selected))

        consumers = [asyncio.create_task(analyze(index + 1)) for index in range(self.max_workers)]
        async def heartbeat():
            while True:
                await asyncio.sleep(30)
                self.store.claim(identifier, runner)
        lease = asyncio.create_task(heartbeat())
        async def orchestration():
            await discover()
            await queue.join()
            for _ in consumers:
                await queue.put(None)
            await asyncio.gather(*consumers)
            status = "complete" if all(task["state"] in {"complete", "deferred"} for task in self.store.tasks(identifier)) else "partial"
            self.store.finish(identifier, status)
            self.report(identifier)
            return identifier
        execution = asyncio.create_task(orchestration())
        try:
            done, _ = await asyncio.wait([execution, lease, *consumers], return_when=asyncio.FIRST_COMPLETED)
            if execution in done:
                return await execution
            for task in done:
                if task.exception() is not None:
                    raise task.exception()
            return await execution
        finally:
            execution.cancel()
            lease.cancel()
            for task in consumers:
                if not task.done():
                    task.cancel()
            await asyncio.gather(execution, lease, *consumers, return_exceptions=True)
            self.store.release(identifier, runner)

    def report(self, run_id: str) -> Path:
        """Export run-linked rows and an inspectable manifest from canonical SQLite."""
        import csv
        directory = self.root / "runtime/private/search/runs" / run_id
        directory.mkdir(parents=True, exist_ok=True)
        rows = self.store.results(run_id)
        events = self.store.events(run_id)
        tasks = self.store.tasks(run_id)
        manifest = {"run_id": run_id, "tasks": tasks, "counts": {},
                    "created_at": datetime.now(UTC).isoformat(), "artifacts": []}
        for outcome, filename in (("ELIGIBLE_QUEUED", "eligible_offers.csv"),
                                  ("REFUSED", "refused_offers.csv"),
                                  ("NEEDS_REVIEW", "needs_review_offers.csv")):
            selected = [row for row in rows if row["outcome"] == outcome]
            manifest["counts"][outcome] = len(selected)
            path = directory / filename
            with path.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, ("offer_id", "canonical_url", "outcome", "reason",
                                                "market", "role_priority", "fit"), extrasaction="ignore")
                writer.writeheader()
                writer.writerows(selected)
            manifest["artifacts"].append(str(path))
        (directory / "trace.jsonl").write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
        (directory / "rule-proposals.json").write_text(json.dumps(proposals(rows), indent=2), encoding="utf-8")
        manifest["counts"]["duplicate_skipped"] = sum(event["event"] == "duplicate_skipped" for event in events)
        manifest["counts"]["cached"] = sum(event["event"] == "cached" for event in events)
        manifest["artifacts"].extend(str(directory / name) for name in ("trace.jsonl", "rule-proposals.json", "report.md", "manifest.json"))
        (directory / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        (directory / "report.md").write_text("# Search run " + run_id + "\n\n" +
            "\n".join(f"- {key}: {value}" for key, value in manifest["counts"].items()) +
            "\n\nSource coverage is recorded in manifest.json. Inspect trace.jsonl for session and decision events.\n",
            encoding="utf-8")
        return directory
