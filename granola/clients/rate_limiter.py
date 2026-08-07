import asyncio
from time import monotonic


class SustainedRateLimiter:
    """Apply a conservative, process-wide sustained request rate."""

    def __init__(self, requests_per_second: float) -> None:
        if requests_per_second <= 0:
            raise ValueError("requests_per_second must be greater than zero")
        self._minimum_interval = 1 / requests_per_second
        self._next_request_at = 0.0
        self._lock = asyncio.Lock()

    async def wait(self) -> None:
        async with self._lock:
            current_time = monotonic()
            delay = self._next_request_at - current_time
            if delay > 0:
                await asyncio.sleep(delay)
                current_time = monotonic()
            self._next_request_at = current_time + self._minimum_interval
