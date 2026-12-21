"""Durable, secret-free attempt control for authenticated search operations.

One logical operation ID must be reused across worker and process restarts. Its
scope is a digest of a canonical, nonsecret account/platform/operation/approval
identity. The caller must enforce platform access and validate tool results.

Reserve before dispatch, pass the ticket's attempt ID as an operation correlation
ID, and record a validated outcome. A pending result requires authoritative
read-only reconciliation. Only the trusted service may confirm that an operation
did not execute and cannot execute later. A timeout alone is not that proof.
The ledger never stores browser sessions, arbitrary response data or messages.
"""
from __future__ import annotations

import math
import re
import sqlite3
import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Callable


MAX_ATTEMPTS = 3
MAX_RETRY_DELAY_SECONDS = 300


class AttemptState(StrEnum):
    RESERVED = "reserved"
    RECONCILE = "reconcile"
    RETRY_WAIT = "retry_wait"
    SUCCEEDED = "succeeded"
    TERMINAL = "terminal"
    EXHAUSTED = "exhausted"


class OutcomeCode(StrEnum):
    VERIFIED_SUCCESS = "verified_success"
    TRANSIENT_NO_EFFECT = "transient_no_effect"
    RATE_LIMITED_NO_EFFECT = "rate_limited_no_effect"
    COMMAND_TIMEOUT = "command_timeout"
    AMBIGUOUS_RESULT = "ambiguous_result"
    USER_CANCELLED = "user_cancelled"
    MFA_REQUIRED = "mfa_required"
    CAPTCHA = "captcha"
    TERMS_REQUIRED = "terms_required"
    ACCESS_DENIED = "access_denied"
    INVALID_DOMAIN = "invalid_domain"
    IDENTITY_UNKNOWN = "identity_unknown"
    INVALID_RESPONSE = "invalid_response"
    ACCOUNT_NOT_FOUND = "account_not_found"
    SESSION_EXPIRED = "session_expired"
    PERMANENT_FAILURE = "permanent_failure"


class ReconciliationCode(StrEnum):
    VERIFIED_SUCCESS = "verified_success"
    VERIFIED_NOT_EXECUTED = "verified_not_executed"
    VERIFIED_TERMINAL_FAILURE = "verified_terminal_failure"
    STILL_PENDING = "still_pending"
    UNKNOWN = "unknown"


class OperationScopeError(ValueError):
    """The operation does not belong to the supplied authorization scope."""


class StaleAttemptError(RuntimeError):
    """The attempt is missing, superseded or contradicts a recorded result."""


@dataclass(frozen=True)
class AttemptTicket:
    operation_id: str
    scope_digest: str
    attempt_number: int
    attempt_id: str


@dataclass(frozen=True)
class AttemptDecision:
    state: AttemptState
    ticket: AttemptTicket
    may_dispatch: bool = False
    outcome: str | None = None
    reconciliation: str | None = None
    retry_at: float | None = None


class SessionRetryBroker:
    """Atomically reserve at most three attempts in a persistent SQLite ledger.

    ``reserve`` returns ``may_dispatch=True`` only for the caller that inserted
    a new attempt. A second reservation returns the recorded ticket and state
    with dispatch disabled, even after a restart. ``inspect`` is read-only.
    ``complete`` accepts only typed, verified outcomes. A definitive transient
    failure with no external effect may retry after bounded backoff. An ambiguous
    result remains blocked until ``reconcile`` reports a definitive outcome.

    A caller recovering an interrupted reservation must reconcile it with the
    trusted service, including cancellation/fencing of delayed commands, before
    reporting VERIFIED_NOT_EXECUTED. Neither time elapsed nor process death
    establishes that the command had no effect. This is attempt accounting;
    service-side authorization and trusted reconciliation remain prerequisites.
    """

    _TRANSIENT = {OutcomeCode.TRANSIENT_NO_EFFECT, OutcomeCode.RATE_LIMITED_NO_EFFECT}
    _AMBIGUOUS = {
        OutcomeCode.COMMAND_TIMEOUT, OutcomeCode.AMBIGUOUS_RESULT, OutcomeCode.INVALID_RESPONSE,
    }

    def __init__(self, path: Path, *, clock: Callable[[], float] = time.time):
        self.path = Path(path)
        self.clock = clock
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._transaction() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS auth_operations (
                    operation_id TEXT PRIMARY KEY,
                    scope_digest TEXT NOT NULL
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS auth_attempts (
                    operation_id TEXT NOT NULL REFERENCES auth_operations(operation_id),
                    attempt_number INTEGER NOT NULL CHECK(attempt_number BETWEEN 1 AND 3),
                    attempt_id TEXT NOT NULL UNIQUE,
                    state TEXT NOT NULL,
                    reserved_at REAL NOT NULL,
                    updated_at REAL NOT NULL,
                    outcome TEXT,
                    reconciliation TEXT,
                    retry_at REAL,
                    PRIMARY KEY (operation_id, attempt_number)
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS auth_mutation_guards (
                    scope_digest TEXT PRIMARY KEY,
                    operation_id TEXT NOT NULL REFERENCES auth_operations(operation_id),
                    attempt_id TEXT NOT NULL REFERENCES auth_attempts(attempt_id)
                )
            """)

    @contextmanager
    def _transaction(self):
        connection = sqlite3.connect(self.path, timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys=ON")
        try:
            connection.execute("BEGIN IMMEDIATE")
            yield connection
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def _validate_scope(operation_id: str, scope_digest: str) -> None:
        if not isinstance(operation_id, str) or not re.fullmatch(r"[0-9a-f]{32}", operation_id):
            raise ValueError("An opaque lowercase operation ID is required")
        if not isinstance(scope_digest, str) or not re.fullmatch(r"[0-9a-f]{64}", scope_digest):
            raise ValueError("A lowercase SHA-256 authorization scope digest is required")

    def _latest(self, db, operation_id: str, scope_digest: str):
        self._validate_scope(operation_id, scope_digest)
        operation = db.execute(
            "SELECT scope_digest FROM auth_operations WHERE operation_id=?", (operation_id,)
        ).fetchone()
        if operation is None:
            return None
        if operation["scope_digest"] != scope_digest:
            raise OperationScopeError("Operation authorization scope mismatch")
        return db.execute(
            "SELECT * FROM auth_attempts WHERE operation_id=? ORDER BY attempt_number DESC LIMIT 1",
            (operation_id,),
        ).fetchone()

    @staticmethod
    def _decision(row, scope_digest: str, *, may_dispatch: bool = False) -> AttemptDecision:
        ticket = AttemptTicket(
            row["operation_id"], scope_digest, row["attempt_number"], row["attempt_id"]
        )
        return AttemptDecision(
            AttemptState(row["state"]), ticket, may_dispatch, row["outcome"],
            row["reconciliation"], row["retry_at"],
        )

    def inspect(self, operation_id: str, scope_digest: str) -> AttemptDecision | None:
        with self._transaction() as db:
            row = self._latest(db, operation_id, scope_digest)
            return self._decision(row, scope_digest) if row is not None else None

    def reserve(self, operation_id: str, scope_digest: str) -> AttemptDecision:
        with self._transaction() as db:
            row = self._latest(db, operation_id, scope_digest)
            guarded = db.execute(
                "SELECT operation_id FROM auth_mutation_guards WHERE scope_digest=?", (scope_digest,)
            ).fetchone()
            if guarded is not None:
                return self._decision(self._latest(db, guarded["operation_id"], scope_digest),
                                      scope_digest)
            now = self.clock()
            if row is None:
                db.execute("INSERT INTO auth_operations VALUES (?, ?)", (operation_id, scope_digest))
                attempt_number = 1
            else:
                ready = (
                    row["state"] == AttemptState.RETRY_WAIT
                    and row["retry_at"] <= now
                    and row["attempt_number"] < MAX_ATTEMPTS
                )
                if not ready:
                    return self._decision(row, scope_digest)
                attempt_number = row["attempt_number"] + 1
            db.execute(
                """INSERT INTO auth_attempts
                   (operation_id, attempt_number, attempt_id, state, reserved_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (operation_id, attempt_number, uuid.uuid4().hex, AttemptState.RESERVED, now, now),
            )
            return self._decision(
                self._latest(db, operation_id, scope_digest), scope_digest, may_dispatch=True
            )

    def reserve_mutation(self, operation_id: str, scope_digest: str) -> AttemptDecision:
        """Reserve one guarded mutation in a scope until a definitive outcome.

        This intentionally has no automatic retry path. A new opaque operation ID
        cannot bypass an unresolved guard, including after process restart. The
        caller may derive a coarse resource scope (e.g. platform) to serialize
        operations when the legacy transport cannot correlate effects reliably.
        """
        with self._transaction() as db:
            self._validate_scope(operation_id, scope_digest)
            guarded = db.execute(
                "SELECT operation_id FROM auth_mutation_guards WHERE scope_digest=?",
                (scope_digest,),
            ).fetchone()
            if guarded is not None:
                row = self._latest(db, guarded["operation_id"], scope_digest)
                return self._decision(row, scope_digest)
            existing = self._latest(db, operation_id, scope_digest)
            if existing is not None:
                return self._decision(existing, scope_digest)
            now = self.clock()
            attempt_id = uuid.uuid4().hex
            db.execute("INSERT INTO auth_operations VALUES (?, ?)", (operation_id, scope_digest))
            db.execute(
                """INSERT INTO auth_attempts
                   (operation_id, attempt_number, attempt_id, state, reserved_at, updated_at)
                   VALUES (?, 1, ?, ?, ?, ?)""",
                (operation_id, attempt_id, AttemptState.RESERVED, now, now),
            )
            db.execute("INSERT INTO auth_mutation_guards VALUES (?, ?, ?)",
                       (scope_digest, operation_id, attempt_id))
            return self._decision(self._latest(db, operation_id, scope_digest), scope_digest,
                                  may_dispatch=True)

    def _release_mutation(self, db, ticket: AttemptTicket, state: AttemptState) -> None:
        # A guard is released only as part of the same durable transaction as a
        # definite outcome. Pending and uncertain attempts retain the guard.
        if state in {AttemptState.SUCCEEDED, AttemptState.TERMINAL, AttemptState.EXHAUSTED}:
            db.execute("DELETE FROM auth_mutation_guards WHERE attempt_id=?", (ticket.attempt_id,))

    @staticmethod
    def _guarded(db, ticket: AttemptTicket) -> bool:
        return db.execute("SELECT 1 FROM auth_mutation_guards WHERE attempt_id=?",
                          (ticket.attempt_id,)).fetchone() is not None

    def _attempt(self, db, ticket: AttemptTicket):
        latest = self._latest(db, ticket.operation_id, ticket.scope_digest)
        if latest is None:
            raise StaleAttemptError("Operation attempt is unavailable")
        row = db.execute(
            "SELECT * FROM auth_attempts WHERE operation_id=? AND attempt_number=? AND attempt_id=?",
            (ticket.operation_id, ticket.attempt_number, ticket.attempt_id),
        ).fetchone()
        if row is None:
            raise StaleAttemptError("Operation attempt ticket does not match")
        return row, latest

    @staticmethod
    def _retry_delay(retry_after: float | None) -> float:
        if retry_after is None:
            return 0
        if type(retry_after) not in (int, float) or not math.isfinite(retry_after) or retry_after < 0:
            raise ValueError("Retry-After must be a nonnegative finite duration in seconds")
        return float(retry_after)

    def _retry_state(self, attempt_number: int, now: float, retry_after: float | None):
        delay = self._retry_delay(retry_after)
        if attempt_number >= MAX_ATTEMPTS:
            return AttemptState.EXHAUSTED, None
        # A long provider cooldown cannot be shortened to our bounded retry window.
        if delay > MAX_RETRY_DELAY_SECONDS:
            return AttemptState.TERMINAL, None
        delay = max(delay, 2 ** (attempt_number - 1))
        return AttemptState.RETRY_WAIT, now + delay

    def complete(self, ticket: AttemptTicket, outcome: OutcomeCode, *,
                 retry_after: float | None = None) -> AttemptDecision:
        """Record an authenticated service outcome, without storing its payload."""
        try:
            outcome = OutcomeCode(outcome)
        except ValueError:
            raise ValueError("Unrecognized operation outcome code") from None
        if retry_after is not None and outcome not in self._TRANSIENT:
            raise ValueError("Retry-After requires a confirmed transient failure")
        with self._transaction() as db:
            row, latest = self._attempt(db, ticket)
            if row["outcome"] == outcome:
                return self._decision(latest, ticket.scope_digest)
            if row["state"] != AttemptState.RESERVED or row["attempt_id"] != latest["attempt_id"]:
                raise StaleAttemptError("Operation attempt requires reconciliation or is resolved")
            now = self.clock()
            retry_at = None
            if outcome in self._TRANSIENT:
                if self._guarded(db, ticket):
                    self._retry_delay(retry_after)
                    state = AttemptState.TERMINAL
                else:
                    state, retry_at = self._retry_state(ticket.attempt_number, now, retry_after)
            elif outcome == OutcomeCode.VERIFIED_SUCCESS:
                state = AttemptState.SUCCEEDED
            elif outcome in self._AMBIGUOUS:
                state = AttemptState.RECONCILE
            else:
                state = AttemptState.TERMINAL
            db.execute(
                """UPDATE auth_attempts SET state=?, outcome=?, updated_at=?, retry_at=?
                   WHERE attempt_id=?""", (state, outcome, now, retry_at, ticket.attempt_id),
            )
            self._release_mutation(db, ticket, state)
            return self._decision(self._latest(db, ticket.operation_id, ticket.scope_digest),
                                  ticket.scope_digest)

    def reconcile(self, ticket: AttemptTicket, result: ReconciliationCode, *,
                  retry_after: float | None = None) -> AttemptDecision:
        """Record trusted read-only reconciliation of an unresolved reservation.

        A caller may use VERIFIED_NOT_EXECUTED only when the service confirms
        the attempt cannot execute later. Unknown and still-pending results
        never grant another attempt, even if the worker has disappeared.
        """
        try:
            result = ReconciliationCode(result)
        except ValueError:
            raise ValueError("Unrecognized reconciliation code") from None
        if retry_after is not None and result != ReconciliationCode.VERIFIED_NOT_EXECUTED:
            raise ValueError("Retry-After requires proof of a safe retry")
        with self._transaction() as db:
            row, latest = self._attempt(db, ticket)
            if row["reconciliation"] == result:
                return self._decision(latest, ticket.scope_digest)
            allowed = row["state"] in {AttemptState.RESERVED, AttemptState.RECONCILE}
            if not allowed or row["attempt_id"] != latest["attempt_id"]:
                raise StaleAttemptError("Operation attempt already resolved or superseded")
            now = self.clock()
            retry_at = None
            if result == ReconciliationCode.VERIFIED_SUCCESS:
                state = AttemptState.SUCCEEDED
            elif result == ReconciliationCode.VERIFIED_NOT_EXECUTED:
                if self._guarded(db, ticket):
                    self._retry_delay(retry_after)
                    state = AttemptState.TERMINAL
                else:
                    state, retry_at = self._retry_state(ticket.attempt_number, now, retry_after)
            elif result == ReconciliationCode.VERIFIED_TERMINAL_FAILURE:
                state = AttemptState.TERMINAL
            else:
                state = AttemptState.RECONCILE
            db.execute(
                """UPDATE auth_attempts SET state=?, reconciliation=?, updated_at=?, retry_at=?
                   WHERE attempt_id=?""", (state, result, now, retry_at, ticket.attempt_id),
            )
            self._release_mutation(db, ticket, state)
            return self._decision(self._latest(db, ticket.operation_id, ticket.scope_digest),
                                  ticket.scope_digest)
