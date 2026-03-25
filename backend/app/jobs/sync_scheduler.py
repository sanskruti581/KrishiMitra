from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable


ScheduledJob = Callable[[], Awaitable[object]]


class SyncScheduler:
    def __init__(self) -> None:
        self._jobs: dict[str, ScheduledJob] = {}

    def register(self, name: str, job: ScheduledJob) -> None:
        self._jobs[name] = job

    async def run_once(self) -> dict[str, object]:
        results: dict[str, object] = {}
        for name, job in self._jobs.items():
            results[name] = await job()
        return results

    async def run_forever(self, interval_seconds: int) -> None:
        while True:
            await self.run_once()
            await asyncio.sleep(interval_seconds)
