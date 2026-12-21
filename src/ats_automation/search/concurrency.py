"""Bounded adaptive admission control for asynchronous search operations.

Workers retain their identity and analyst sessions. The gate controls how
many operations may execute concurrently without cancelling in-flight jobs.
"""
from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import Callable


class AdaptiveGate:
    def __init__(self, *, initial: int = 3, minimum: int = 1, maximum: int = 6,
                 grow_after: int = 6, on_change: Callable[[dict], None] | None = None):
        if not 1 <= minimum <= initial <= maximum <= 20 or grow_after < 1:
            raise ValueError("Invalid adaptive concurrency bounds")
        self.minimum = minimum
        self.maximum = maximum
        self.limit = initial
        self.grow_after = grow_after
        self.active = 0
        self.waiting = 0
        self.successes = 0
        self.on_change = on_change
        self._condition = asyncio.Condition()

    async def acquire(self) -> None:
        async with self._condition:
            self.waiting += 1
            try:
                await self._condition.wait_for(lambda: self.active < self.limit)
                self.active += 1
            finally:
                self.waiting -= 1

    async def release(self, *, transient_failure: bool = False) -> None:
        async with self._condition:
            if self.active <= 0:
                raise RuntimeError("Adaptive gate released without acquisition")
            self.active -= 1
            previous = self.limit
            if transient_failure:
                self.successes = 0
                self.limit = max(self.minimum, self.limit // 2)
                reason = "transient_failure"
            else:
                self.successes += 1
                reason = "sustained_success"
                if self.successes >= self.grow_after and self.waiting:
                    self.limit = min(self.maximum, self.limit + 1)
                    self.successes = 0
            self._condition.notify_all()
            if previous != self.limit and self.on_change:
                self.on_change({"previous": previous, "limit": self.limit, "reason": reason,
                                "active": self.active, "waiting": self.waiting})

    @asynccontextmanager
    async def slot(self):
        await self.acquire()
        receipt = {"transient_failure": False}
        try:
            yield receipt
        except asyncio.CancelledError:
            raise
        except (TimeoutError, ConnectionError):
            receipt["transient_failure"] = True
            raise
        finally:
            await self.release(transient_failure=receipt["transient_failure"])


def transient_reason(reason: str) -> bool:
    """Only transport/provider saturation errors trigger throttling."""
    value = reason.casefold()
    return any(marker in value for marker in (
        "429", "rate_limit", "rate limit", "timeout", "timed out", "connectionerror",
        "connectionreset", "temporarily unavailable", "http_500", "http_502", "http_503", "http_504", "overloaded",
    ))
