import asyncio

import pytest

from warmups.w3_async import fetch_all, run_pool, with_cleanup, with_deadline, with_ticks

# If something never finishes, fail the test instead of hanging.
LIMIT = 2


async def test_3a_runs_together_and_keeps_order() -> None:
    all_started = asyncio.Event()
    started = 0

    async def fetch(id: int) -> str:
        nonlocal started
        started += 1
        if started == 3:
            all_started.set()
        # Nobody gets past here until all three have started.
        await all_started.wait()
        await asyncio.sleep(0.01 * (4 - id))  # later ids finish first
        return f"job {id}"

    async with asyncio.timeout(LIMIT):
        assert await fetch_all([1, 2, 3], fetch) == ["job 1", "job 2", "job 3"]


async def test_3b_returns_result_or_default() -> None:
    async def quick() -> str:
        return "done"

    async def stuck() -> str:
        await asyncio.sleep(60)
        return "too late"

    async with asyncio.timeout(LIMIT):
        assert await with_deadline(quick, 1, "default") == "done"
        assert await with_deadline(stuck, 0.01, "default") == "default"


async def test_3b_keeps_other_errors() -> None:
    async def broken() -> str:
        raise ValueError("paper jam")

    with pytest.raises(ValueError, match="paper jam"):
        await with_deadline(broken, 1, "default")


async def test_3c_cleans_up_after_success_and_error() -> None:
    cleanups = 0

    async def cleanup() -> None:
        nonlocal cleanups
        cleanups += 1

    async def good() -> str:
        return "done"

    async def broken() -> str:
        raise ValueError("paper jam")

    assert await with_cleanup(good, cleanup) == "done"
    assert cleanups == 1
    with pytest.raises(ValueError, match="paper jam"):
        await with_cleanup(broken, cleanup)
    assert cleanups == 2


async def test_3c_cleans_up_when_cancelled() -> None:
    started = asyncio.Event()
    cleanups = 0

    async def cleanup() -> None:
        nonlocal cleanups
        cleanups += 1

    async def stuck() -> None:
        started.set()
        await asyncio.sleep(60)

    async with asyncio.timeout(LIMIT):
        task = asyncio.create_task(with_cleanup(stuck, cleanup))
        await started.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
    assert cleanups == 1


async def test_3d_uses_every_worker_but_no_more() -> None:
    running = most = 0

    async def handle(job_id: int) -> str:
        nonlocal running, most
        running += 1
        most = max(most, running)
        await asyncio.sleep(0.01)
        running -= 1
        return f"printed {job_id}"

    async with asyncio.timeout(LIMIT):
        results = await run_pool(range(10), handle, workers=3)
    assert results == {n: f"printed {n}" for n in range(10)}
    assert most == 3


async def test_3d_one_bad_job_does_not_stop_the_rest() -> None:
    async def handle(job_id: int) -> str:
        if job_id == 2:
            raise ValueError("paper jam")
        return "ok"

    async with asyncio.timeout(LIMIT):
        results = await run_pool([1, 2, 3, 4], handle, workers=1)
    assert isinstance(results.pop(2), ValueError)
    assert results == {1: "ok", 3: "ok", 4: "ok"}


async def test_3d_can_be_cancelled() -> None:
    started = asyncio.Event()
    seen: list[int] = []

    async def handle(job_id: int) -> str:
        seen.append(job_id)
        started.set()
        if job_id == 1:
            await asyncio.sleep(60)
        return "ok"

    async with asyncio.timeout(LIMIT):
        task = asyncio.create_task(run_pool([1, 2], handle, workers=1))
        await started.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
    assert seen == [1], "a cancelled worker went on to the next job"


class Ticker:
    def __init__(self) -> None:
        self.count = 0
        self.third = asyncio.Event()

    async def __call__(self) -> None:
        self.count += 1
        if self.count == 3:
            self.third.set()

    async def assert_stopped(self) -> None:
        before = self.count
        await asyncio.sleep(0.05)
        assert self.count == before, "still ticking after the work ended"


async def test_3e_ticks_while_working_then_stops() -> None:
    tick = Ticker()

    async def work() -> str:
        await tick.third.wait()
        return "done"

    async with asyncio.timeout(LIMIT):
        assert await with_ticks(work, tick, 0.01) == "done"
    await tick.assert_stopped()


async def test_3e_no_tick_before_the_first_interval() -> None:
    tick = Ticker()

    async def work() -> str:
        await asyncio.sleep(0.01)
        return "done"

    async with asyncio.timeout(LIMIT):
        assert await with_ticks(work, tick, 30) == "done"
    assert tick.count == 0


async def test_3e_stops_when_work_fails() -> None:
    tick = Ticker()

    async def work() -> None:
        await tick.third.wait()
        raise ValueError("paper jam")

    async with asyncio.timeout(LIMIT):
        with pytest.raises(ValueError, match="paper jam"):
            await with_ticks(work, tick, 0.01)
    await tick.assert_stopped()


async def test_3e_cancelling_stops_both() -> None:
    tick = Ticker()
    work_cancelled = False

    async def work() -> None:
        nonlocal work_cancelled
        try:
            await asyncio.sleep(60)
        except asyncio.CancelledError:
            work_cancelled = True
            raise

    async with asyncio.timeout(LIMIT):
        task = asyncio.create_task(with_ticks(work, tick, 0.01))
        await tick.third.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
    assert work_cancelled
    await tick.assert_stopped()


async def test_3e_failed_tick_cancels_work() -> None:
    work_cancelled = False

    async def work() -> None:
        nonlocal work_cancelled
        try:
            await asyncio.sleep(60)
        except asyncio.CancelledError:
            work_cancelled = True
            raise

    async def bad_tick() -> None:
        raise ConnectionError("lost the print server")

    async with asyncio.timeout(LIMIT):
        with pytest.raises(ConnectionError):
            await with_ticks(work, bad_tick, 0.01)
    assert work_cancelled
