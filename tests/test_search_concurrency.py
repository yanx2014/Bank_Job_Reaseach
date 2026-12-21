from __future__ import annotations

import asyncio
import unittest

from ats_automation.search.concurrency import AdaptiveGate, transient_reason


class AdaptiveConcurrencyTests(unittest.IsolatedAsyncioTestCase):
    async def test_backpressure_and_throttling(self):
        events = []
        gate = AdaptiveGate(initial=3, maximum=6, on_change=events.append)
        for _ in range(3):
            await gate.acquire()
        delayed = asyncio.create_task(gate.acquire())
        await asyncio.sleep(0)
        self.assertFalse(delayed.done())
        await gate.release(transient_failure=True)
        self.assertEqual(gate.limit, 1)
        self.assertEqual(gate.active, 2)
        self.assertFalse(delayed.done())
        await gate.release()
        self.assertFalse(delayed.done())
        await gate.release()
        await asyncio.wait_for(delayed, 1)
        await gate.release()
        self.assertEqual([event["reason"] for event in events], ["transient_failure"])

    async def test_grows_under_sustained_demand_and_respects_maximum(self):
        gate = AdaptiveGate(initial=1, maximum=3, grow_after=1)
        await gate.acquire()
        children = [asyncio.create_task(gate.acquire()) for _ in range(3)]
        await asyncio.sleep(0)
        await gate.release()
        self.assertEqual(gate.limit, 2)
        await asyncio.sleep(0)
        await gate.release()
        self.assertEqual(gate.limit, 3)
        await asyncio.wait_for(asyncio.gather(*children), 1)
        while gate.active:
            await gate.release()
        self.assertEqual(gate.limit, 3)

    async def test_slot_releases_on_error_and_cancel(self):
        gate = AdaptiveGate(initial=3, maximum=3)
        with self.assertRaises(TimeoutError):
            async with gate.slot():
                raise TimeoutError
        self.assertEqual(gate.active, 0)
        self.assertEqual(gate.limit, 1)
        async with gate.slot() as state:
            self.assertFalse(state["transient_failure"])
        self.assertEqual(gate.active, 0)
        self.assertTrue(transient_reason("HTTP 429"))
        self.assertFalse(transient_reason("challenge"))
        self.assertFalse(transient_reason("missing_required_information"))
