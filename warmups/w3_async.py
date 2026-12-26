"""Warm-up 3: asyncio.

One thread runs many tasks. A task gives way to others only at an `await`, so
while one waits for a printer, the rest can move.

    uv run pytest warmups/test_w3_async.py -x
"""

from collections.abc import Awaitable, Callable, Iterable


async def fetch_all[T](ids: Iterable[int], fetch: Callable[[int], Awaitable[T]]) -> list[T]:
    """3a. Call `fetch` on every id at the same time. Return results in the order of `ids`.

    Look up `asyncio.gather` and `asyncio.TaskGroup`. Either works here. Find
    out how they differ when one call raises.
    """
    raise NotImplementedError


async def with_deadline[T](work: Callable[[], Awaitable[T]], seconds: float, default: T) -> T:
    """3b. Return the result of `work()`, or `default` if it takes longer than `seconds`.

    Other errors from `work` should come out unchanged. Look up `asyncio.timeout`.
    """
    raise NotImplementedError


async def with_cleanup[T](
    work: Callable[[], Awaitable[T]], cleanup: Callable[[], Awaitable[None]]
) -> T:
    """3c. Return the result of `work()`, and always run `cleanup()` once afterwards.

    "Always" covers success, an error, and being cancelled. The error or the
    cancellation must still reach the caller, so don't swallow it.
    """
    raise NotImplementedError


async def run_pool(
    job_ids: Iterable[int], handle: Callable[[int], Awaitable[str]], workers: int
) -> dict[int, str | Exception]:
    """3d. Handle every job, with at most `workers` of them running at once.

    Map each job id to what `handle` returned, or to the exception it raised.
    One bad job must not stop the others. Start `workers` tasks that all pull
    from one `asyncio.Queue`. Catch `Exception`, not `BaseException`: find out
    why that matters for cancellation.
    """
    raise NotImplementedError


async def with_ticks[T](
    work: Callable[[], Awaitable[T]], tick: Callable[[], Awaitable[None]], every: float
) -> T:
    """3e. Run `work()`, and call `tick()` every `every` seconds until it ends.

    - The first tick comes after one full interval, not straight away.
    - Ticking stops when work returns, raises or is cancelled.
    - If `tick` raises, cancel the work and raise the tick's own error (not an
      ExceptionGroup).

    This is the hardest one. Draw the timeline on paper first. Look up
    `asyncio.create_task`, `asyncio.wait` and its FIRST_COMPLETED option.
    """
    raise NotImplementedError
