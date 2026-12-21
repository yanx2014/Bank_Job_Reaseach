"""Transactional local search storage with durable tasks, identities and outcomes."""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, UTC, timedelta
from pathlib import Path

from .identity import aliases, normalize_url, digest


def now() -> str:
    return datetime.now(UTC).isoformat()


class IdentityConflict(ValueError):
    """Multiple existing canonical offers match a source identity."""


class SearchStore:
    """Open short-lived SQLite connections; WAL and unique aliases serialize writes."""

    def __init__(self, path: Path):
        self.runner_id = None
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.transaction() as connection:
            connection.executescript("""
            CREATE TABLE IF NOT EXISTS runs(
              id TEXT PRIMARY KEY, created_at TEXT NOT NULL, state TEXT NOT NULL,
              request TEXT NOT NULL, finished_at TEXT);
            CREATE TABLE IF NOT EXISTS tasks(
              run_id TEXT NOT NULL REFERENCES runs(id), id TEXT NOT NULL,
              target TEXT NOT NULL, state TEXT NOT NULL, detail TEXT NOT NULL DEFAULT '',
              PRIMARY KEY(run_id,id));
            CREATE TABLE IF NOT EXISTS offers(
              id TEXT PRIMARY KEY, canonical_url TEXT NOT NULL UNIQUE,
              url_hash TEXT NOT NULL UNIQUE, listing TEXT NOT NULL, first_seen TEXT NOT NULL,
              last_seen TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS aliases(
              alias TEXT PRIMARY KEY, offer_id TEXT NOT NULL REFERENCES offers(id));
            CREATE TABLE IF NOT EXISTS evaluations(
              id TEXT PRIMARY KEY, offer_id TEXT NOT NULL REFERENCES offers(id),
              run_id TEXT NOT NULL REFERENCES runs(id), fingerprint TEXT NOT NULL,
              outcome TEXT NOT NULL CHECK(outcome IN ('ELIGIBLE_QUEUED','REFUSED','NEEDS_REVIEW')),
              market TEXT NOT NULL, role_priority INTEGER NOT NULL, fit REAL NOT NULL,
              reason TEXT NOT NULL, evidence TEXT NOT NULL, created_at TEXT NOT NULL,
              UNIQUE(offer_id,fingerprint));
            CREATE TABLE IF NOT EXISTS run_offers(
              run_id TEXT NOT NULL REFERENCES runs(id),
              offer_id TEXT NOT NULL REFERENCES offers(id),
              evaluation_id TEXT REFERENCES evaluations(id),
              PRIMARY KEY(run_id,offer_id));
            CREATE TABLE IF NOT EXISTS trace_events(
              id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL,
              worker_id TEXT NOT NULL, session_id TEXT NOT NULL, event TEXT NOT NULL,
              detail TEXT NOT NULL, created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS run_leases(
              run_id TEXT PRIMARY KEY REFERENCES runs(id), owner TEXT NOT NULL,
              expires_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS run_offer_scopes(
              run_id TEXT NOT NULL REFERENCES runs(id), offer_id TEXT NOT NULL REFERENCES offers(id),
              scope TEXT NOT NULL, evaluation_id TEXT NOT NULL REFERENCES evaluations(id),
              PRIMARY KEY(run_id,offer_id,scope));
            CREATE INDEX IF NOT EXISTS evaluation_offer ON evaluations(offer_id,created_at);
            CREATE INDEX IF NOT EXISTS evaluation_rank ON evaluations(outcome,market,role_priority,fit DESC);
            CREATE INDEX IF NOT EXISTS task_state ON tasks(run_id,state);
            CREATE INDEX IF NOT EXISTS trace_session ON trace_events(run_id,worker_id,session_id);
            """)

    @contextmanager
    def transaction(self):
        connection = sqlite3.connect(self.path, timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA journal_mode=WAL")
        connection.execute("PRAGMA foreign_keys=ON")
        connection.execute("PRAGMA busy_timeout=30000")
        try:
            connection.execute("BEGIN IMMEDIATE")
            if self.runner_id is not None:
                run_id, owner = self.runner_id
                lease = connection.execute("SELECT owner,expires_at FROM run_leases WHERE run_id=?", (run_id,)).fetchone()
                if not lease or lease["owner"] != owner or lease["expires_at"] <= now():
                    raise RuntimeError("Stale or lost run lease")
            yield connection
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()

    def create_run(self, request: dict, targets: list[dict]) -> str:
        identifier = uuid.uuid4().hex
        with self.transaction() as connection:
            connection.execute("INSERT INTO runs VALUES (?,?,?, ?,NULL)",
                               (identifier, now(), "running", json.dumps(request)))
            connection.executemany("INSERT INTO tasks(run_id,id,target,state) VALUES (?,?,?,?)",
                                   [(identifier, str(index), json.dumps(target), "pending")
                                    for index, target in enumerate(targets)])
        return identifier

    def tasks(self, run_id: str) -> list[dict]:
        with self.transaction() as connection:
            self._require_run(connection, run_id)
            return [dict(row) for row in connection.execute(
                "SELECT * FROM tasks WHERE run_id=? ORDER BY CAST(id AS INTEGER)", (run_id,))]

    @staticmethod
    def _require_run(connection: sqlite3.Connection, run_id: str) -> None:
        if len(run_id) != 32 or any(ch not in "0123456789abcdef" for ch in run_id):
            raise ValueError("Invalid run ID")
        if not connection.execute("SELECT 1 FROM runs WHERE id=?", (run_id,)).fetchone():
            raise ValueError("Unknown search run")

    def claim(self, run_id: str, owner: str) -> None:
        """One active runner per durable ID; an expired lease can be recovered."""
        with self.transaction() as connection:
            self._require_run(connection, run_id)
            current = connection.execute("SELECT * FROM run_leases WHERE run_id=?", (run_id,)).fetchone()
            if current and current["owner"] != owner and current["expires_at"] > now():
                raise RuntimeError("Search run already has an active worker lease")
            connection.execute("INSERT INTO run_leases VALUES (?,?,?) ON CONFLICT(run_id) DO UPDATE SET owner=excluded.owner,expires_at=excluded.expires_at",
                (run_id, owner, (datetime.now(UTC) + timedelta(minutes=10)).isoformat()))

    def release(self, run_id: str, owner: str) -> None:
        self.runner_id = None
        with self.transaction() as connection:
            connection.execute("DELETE FROM run_leases WHERE run_id=? AND owner=?", (run_id, owner))

    def task_state(self, run_id: str, task_id: str, state: str, detail: dict) -> None:
        with self.transaction() as connection:
            connection.execute("UPDATE tasks SET state=?,detail=? WHERE run_id=? AND id=?",
                               (state, json.dumps(detail), run_id, task_id))

    def resolve(self, listing: dict) -> tuple[str, bool]:
        """Resolve all authoritative aliases atomically; ambiguous identities never merge."""
        keys = aliases(listing)
        canonical = normalize_url(listing["canonical_url"])
        with self.transaction() as connection:
            matches = {row["offer_id"] for key in keys for row in connection.execute(
                "SELECT offer_id FROM aliases WHERE alias=?", (key,))}
            if len(matches) > 1:
                raise IdentityConflict("Conflicting canonical offer identities")
            created = not matches
            identifier = next(iter(matches), uuid.uuid4().hex)
            if created:
                connection.execute("INSERT INTO offers VALUES (?,?,?,?,?,?)",
                                   (identifier, canonical, digest(canonical),
                                    json.dumps(listing), now(), now()))
            else:
                connection.execute("UPDATE offers SET listing=?, last_seen=? WHERE id=?",
                                   (json.dumps(listing), now(), identifier))
            for key in keys:
                connection.execute("INSERT OR IGNORE INTO aliases VALUES (?,?)", (key, identifier))
        return identifier, created

    def cached(self, offer_id: str, fingerprint: str) -> dict | None:
        with self.transaction() as connection:
            row = connection.execute(
                "SELECT * FROM evaluations WHERE offer_id=? AND fingerprint=?",
                (offer_id, fingerprint)).fetchone()
            return dict(row) if row else None

    def record(self, run_id: str, offer_id: str, fingerprint: str, result: dict) -> str:
        """Write evaluation and run association in one transaction."""
        with self.transaction() as connection:
            identifier = uuid.uuid4().hex
            connection.execute("""INSERT OR IGNORE INTO evaluations VALUES
                (?,?,?,?,?,?,?,?,?,?,?)""",
                (identifier, offer_id, run_id, fingerprint, result["outcome"],
                 result.get("market", ""), result.get("role_priority", 999),
                 result.get("fit", 0), json.dumps(result.get("reasons", [])),
                 json.dumps(result), now()))
            existing = connection.execute(
                "SELECT id FROM evaluations WHERE offer_id=? AND fingerprint=?",
                (offer_id, fingerprint)).fetchone()[0]
            self._associate(connection, run_id, offer_id, existing)
            return existing

    def link_cached(self, run_id: str, offer_id: str, evaluation_id: str) -> None:
        with self.transaction() as connection:
            self._associate(connection, run_id, offer_id, evaluation_id)

    @staticmethod
    def _associate(connection: sqlite3.Connection, run_id: str, offer_id: str, evaluation_id: str) -> None:
        evaluation = connection.execute("SELECT market FROM evaluations WHERE id=?", (evaluation_id,)).fetchone()
        connection.execute("INSERT INTO run_offer_scopes VALUES (?,?,?,?) ON CONFLICT(run_id,offer_id,scope) DO UPDATE SET evaluation_id=excluded.evaluation_id",
                           (run_id, offer_id, evaluation["market"], evaluation_id))
        best = connection.execute("""SELECT e.id FROM run_offer_scopes s JOIN evaluations e ON e.id=s.evaluation_id
            WHERE s.run_id=? AND s.offer_id=? ORDER BY CASE e.outcome WHEN 'ELIGIBLE_QUEUED' THEN 0
            WHEN 'NEEDS_REVIEW' THEN 1 ELSE 2 END, CASE e.market WHEN 'US' THEN 0 WHEN 'FR' THEN 1
            WHEN 'GB' THEN 2 ELSE 3 END,e.role_priority,e.fit DESC LIMIT 1""", (run_id, offer_id)).fetchone()[0]
        connection.execute("INSERT INTO run_offers VALUES (?,?,?) ON CONFLICT(run_id,offer_id) DO UPDATE SET evaluation_id=excluded.evaluation_id",
                           (run_id, offer_id, best))

    def trace(self, run_id: str, worker_id: str, session_id: str, event: str, detail: dict) -> None:
        with self.transaction() as connection:
            connection.execute("INSERT INTO trace_events(run_id,worker_id,session_id,event,detail,created_at)"
                               " VALUES (?,?,?,?,?,?)",
                               (run_id, worker_id, session_id, event, json.dumps(detail), now()))

    def finish(self, run_id: str, state: str) -> None:
        with self.transaction() as connection:
            connection.execute("UPDATE runs SET state=?,finished_at=? WHERE id=?", (state, now(), run_id))

    def results(self, run_id: str) -> list[dict]:
        with self.transaction() as connection:
            self._require_run(connection, run_id)
            rows = connection.execute("""SELECT e.*,o.canonical_url,o.listing FROM run_offers r
                JOIN evaluations e ON e.id=r.evaluation_id JOIN offers o ON o.id=r.offer_id
                WHERE r.run_id=? ORDER BY CASE e.market WHEN 'US' THEN 0 WHEN 'FR' THEN 1
                WHEN 'GB' THEN 2 ELSE 3 END,e.role_priority,e.fit DESC,o.id""", (run_id,))
            return [dict(row) for row in rows]

    def events(self, run_id: str) -> list[dict]:
        with self.transaction() as connection:
            return [dict(row) for row in connection.execute(
                "SELECT * FROM trace_events WHERE run_id=? ORDER BY id", (run_id,))]
