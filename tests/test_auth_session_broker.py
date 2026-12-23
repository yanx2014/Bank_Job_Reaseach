"""Synthetic retry accounting; no browser, network, or credential vault calls."""
from __future__ import annotations

import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from threading import Barrier
from uuid import uuid4

from ats_automation.search.session_broker import (
    AttemptState,
    MAX_ATTEMPTS,
    MAX_RETRY_DELAY_SECONDS,
    OperationScopeError,
    OutcomeCode,
    ReconciliationCode,
    SessionRetryBroker,
    StaleAttemptError,
)


class SessionRetryBrokerTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "attempts.sqlite3"
        self.now = 1_000.0
        self.operation_id = uuid4().hex
        self.scope = "a" * 64
        self.broker = self.reopen()

    def reopen(self):
        return SessionRetryBroker(self.path, clock=lambda: self.now)

    def reserve(self):
        return self.broker.reserve(self.operation_id, self.scope)

    def test_three_total_attempts_persist_across_restart(self):
        self.assertIsNone(self.broker.inspect(self.operation_id, self.scope))
        for expected_attempt in range(1, MAX_ATTEMPTS + 1):
            decision = self.reserve()
            self.assertTrue(decision.may_dispatch)
            self.assertEqual(decision.ticket.attempt_number, expected_attempt)
            result = self.broker.complete(decision.ticket, OutcomeCode.TRANSIENT_NO_EFFECT)
            self.broker = self.reopen()
            if expected_attempt < MAX_ATTEMPTS:
                self.assertEqual(result.state, AttemptState.RETRY_WAIT)
                self.assertEqual(result.retry_at, self.now + 2 ** (expected_attempt - 1))
                self.assertFalse(self.reserve().may_dispatch)
                self.now = result.retry_at
            else:
                self.assertEqual(result.state, AttemptState.EXHAUSTED)
        self.now += 10_000
        self.assertFalse(self.reserve().may_dispatch)
        self.assertEqual(self.reserve().state, AttemptState.EXHAUSTED)
        with closing(sqlite3.connect(self.path)) as db:
            attempts = db.execute("SELECT COUNT(*) FROM auth_attempts").fetchone()[0]
        self.assertEqual(attempts, 3)

    def test_concurrent_reservations_grant_only_one_dispatch(self):
        gate = Barrier(8)

        def reserve_concurrently(_):
            broker = self.reopen()
            gate.wait(timeout=10)
            return broker.reserve(self.operation_id, self.scope)

        with ThreadPoolExecutor(max_workers=8) as pool:
            decisions = list(pool.map(reserve_concurrently, range(8)))
        self.assertEqual(sum(decision.may_dispatch for decision in decisions), 1)
        self.assertEqual(len({decision.ticket for decision in decisions}), 1)
        self.assertEqual(decisions[0].state, AttemptState.RESERVED)

    def test_timeout_cannot_retry_until_authoritative_reconciliation(self):
        ticket = self.reserve().ticket
        decision = self.broker.complete(ticket, OutcomeCode.COMMAND_TIMEOUT)
        self.assertEqual(decision.state, AttemptState.RECONCILE)
        self.broker = self.reopen()
        self.now += 60_000
        self.assertFalse(self.reserve().may_dispatch)
        with self.assertRaises(StaleAttemptError):
            self.broker.complete(ticket, OutcomeCode.TRANSIENT_NO_EFFECT)
        for result in (ReconciliationCode.STILL_PENDING, ReconciliationCode.UNKNOWN):
            self.assertEqual(self.broker.reconcile(ticket, result).state, AttemptState.RECONCILE)
            self.assertFalse(self.reserve().may_dispatch)
        result = self.broker.reconcile(ticket, ReconciliationCode.VERIFIED_NOT_EXECUTED)
        self.assertFalse(self.reserve().may_dispatch)
        self.now = result.retry_at
        self.assertTrue(self.reserve().may_dispatch)
        self.assertEqual(self.reserve().ticket.attempt_number, 2)

    def test_interrupted_reservation_can_be_reconciled_without_redispatch(self):
        ticket = self.reserve().ticket
        self.broker = self.reopen()
        decision = self.reserve()
        self.assertFalse(decision.may_dispatch)
        self.assertEqual(decision.ticket, ticket)
        result = self.broker.reconcile(ticket, ReconciliationCode.VERIFIED_SUCCESS)
        self.assertEqual(result.state, AttemptState.SUCCEEDED)
        self.assertEqual(self.broker.reconcile(ticket, ReconciliationCode.VERIFIED_SUCCESS), result)
        self.assertEqual(self.reserve(), result)

    def test_reconciled_last_attempt_exhausts_budget(self):
        for _ in range(MAX_ATTEMPTS - 1):
            result = self.broker.complete(self.reserve().ticket, OutcomeCode.TRANSIENT_NO_EFFECT)
            self.now = result.retry_at
        ticket = self.reserve().ticket
        self.broker.complete(ticket, OutcomeCode.AMBIGUOUS_RESULT)
        result = self.broker.reconcile(ticket, ReconciliationCode.VERIFIED_NOT_EXECUTED)
        self.assertEqual(result.state, AttemptState.EXHAUSTED)
        self.assertFalse(self.reserve().may_dispatch)

    def test_success_and_duplicate_completions_are_idempotent(self):
        ticket = self.reserve().ticket
        result = self.broker.complete(ticket, OutcomeCode.VERIFIED_SUCCESS)
        self.assertEqual(result.state, AttemptState.SUCCEEDED)
        self.broker = self.reopen()
        self.assertEqual(self.broker.complete(ticket, OutcomeCode.VERIFIED_SUCCESS), result)
        self.assertEqual(self.reserve(), result)
        with self.assertRaises(StaleAttemptError):
            self.broker.complete(ticket, OutcomeCode.TRANSIENT_NO_EFFECT)

    def test_terminal_outcomes_stop_without_second_attempt(self):
        outcomes = (
            OutcomeCode.USER_CANCELLED, OutcomeCode.MFA_REQUIRED, OutcomeCode.CAPTCHA,
            OutcomeCode.TERMS_REQUIRED, OutcomeCode.ACCESS_DENIED, OutcomeCode.INVALID_DOMAIN,
            OutcomeCode.IDENTITY_UNKNOWN,
            OutcomeCode.ACCOUNT_NOT_FOUND, OutcomeCode.SESSION_EXPIRED,
            OutcomeCode.PERMANENT_FAILURE,
        )
        for outcome in outcomes:
            with self.subTest(outcome=outcome):
                operation_id = uuid4().hex
                first = self.broker.reserve(operation_id, self.scope)
                result = self.broker.complete(first.ticket, outcome)
                self.assertEqual(result.state, AttemptState.TERMINAL)
                self.assertEqual(self.broker.reserve(operation_id, self.scope), result)

    def test_reconciliation_terminal_failure_is_final(self):
        ticket = self.reserve().ticket
        self.broker.complete(ticket, OutcomeCode.COMMAND_TIMEOUT)
        result = self.broker.reconcile(ticket, ReconciliationCode.VERIFIED_TERMINAL_FAILURE)
        self.assertEqual(result.state, AttemptState.TERMINAL)
        self.assertFalse(self.reserve().may_dispatch)

    def test_invalid_response_requires_reconciliation(self):
        ticket = self.reserve().ticket
        result = self.broker.complete(ticket, OutcomeCode.INVALID_RESPONSE)
        self.assertEqual(result.state, AttemptState.RECONCILE)
        self.assertFalse(self.reserve().may_dispatch)

    def test_mutation_guard_persists_across_new_operation_and_restart(self):
        first = self.broker.reserve_mutation(self.operation_id, self.scope)
        self.assertTrue(first.may_dispatch)
        self.broker.complete(first.ticket, OutcomeCode.COMMAND_TIMEOUT)
        self.broker = self.reopen()
        second = self.broker.reserve_mutation(uuid4().hex, self.scope)
        self.assertFalse(second.may_dispatch)
        self.assertEqual(second.ticket, first.ticket)
        self.assertEqual(second.state, AttemptState.RECONCILE)
        self.assertFalse(self.broker.reserve(uuid4().hex, self.scope).may_dispatch)

    def test_mutation_guard_can_only_release_after_definitive_result(self):
        first = self.broker.reserve_mutation(self.operation_id, self.scope)
        self.broker.complete(first.ticket, OutcomeCode.COMMAND_TIMEOUT)
        self.broker.reconcile(first.ticket, ReconciliationCode.UNKNOWN)
        self.assertFalse(self.broker.reserve_mutation(uuid4().hex, self.scope).may_dispatch)
        result = self.broker.reconcile(first.ticket, ReconciliationCode.VERIFIED_NOT_EXECUTED)
        self.assertEqual(result.state, AttemptState.TERMINAL)
        self.assertFalse(self.broker.reserve_mutation(self.operation_id, self.scope).may_dispatch)
        second = self.broker.reserve_mutation(uuid4().hex, self.scope)
        self.assertTrue(second.may_dispatch)
        result = self.broker.complete(second.ticket, OutcomeCode.USER_CANCELLED)
        self.assertEqual(result.state, AttemptState.TERMINAL)
        self.assertTrue(self.broker.reserve_mutation(uuid4().hex, self.scope).may_dispatch)

    def test_retry_after_is_honored_and_excessive_cooldown_stops(self):
        first = self.reserve().ticket
        result = self.broker.complete(first, OutcomeCode.RATE_LIMITED_NO_EFFECT, retry_after=120)
        self.assertEqual(result.retry_at, self.now + 120)
        self.now += 119
        self.assertFalse(self.reserve().may_dispatch)
        self.now += 1
        second = self.reserve().ticket
        result = self.broker.complete(second, OutcomeCode.RATE_LIMITED_NO_EFFECT,
                                      retry_after=MAX_RETRY_DELAY_SECONDS + 1)
        self.assertEqual(result.state, AttemptState.TERMINAL)
        self.now += 600
        self.assertFalse(self.reserve().may_dispatch)

    def test_invalid_retry_after_does_not_change_reservation(self):
        ticket = self.reserve().ticket
        for invalid in (-1, float("nan"), float("inf"), "20", True):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.broker.complete(ticket, OutcomeCode.TRANSIENT_NO_EFFECT, retry_after=invalid)
        self.assertEqual(self.reserve().state, AttemptState.RESERVED)

    def test_mismatched_scope_and_stale_ticket_are_denied(self):
        first = self.reserve().ticket
        with self.assertRaises(OperationScopeError):
            self.broker.reserve(self.operation_id, "b" * 64)
        with self.assertRaises(StaleAttemptError):
            self.broker.complete(replace(first, attempt_id=uuid4().hex), OutcomeCode.VERIFIED_SUCCESS)
        result = self.broker.complete(first, OutcomeCode.TRANSIENT_NO_EFFECT)
        self.now = result.retry_at
        second = self.reserve().ticket
        with self.assertRaises(StaleAttemptError):
            self.broker.complete(first, OutcomeCode.VERIFIED_SUCCESS)
        # A duplicate old receipt is harmless and does not change the new reservation.
        result = self.broker.complete(first, OutcomeCode.TRANSIENT_NO_EFFECT)
        self.assertEqual(result.ticket, second)
        self.assertEqual(result.state, AttemptState.RESERVED)
        self.assertFalse(result.may_dispatch)

    def test_ledger_rejects_raw_input_or_response_values(self):
        with self.assertRaises(ValueError):
            self.broker.reserve("raw-account@example.invalid", self.scope)
        with self.assertRaises(ValueError):
            self.broker.reserve(self.operation_id, "raw-scope@example.invalid")
        ticket = self.reserve().ticket
        with self.assertRaisesRegex(ValueError, "^Unrecognized operation outcome code$"):
            self.broker.complete(ticket, "unknown secret-bearing response body")
        with self.assertRaisesRegex(ValueError, "^Unrecognized reconciliation code$"):
            self.broker.reconcile(ticket, "unknown secret-bearing response body")
        self.broker.complete(ticket, OutcomeCode.VERIFIED_SUCCESS)
        self.assertNotIn(b"example.invalid", self.path.read_bytes())
        self.assertNotIn(b"unknown secret-bearing response body", self.path.read_bytes())
