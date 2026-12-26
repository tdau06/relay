import asyncio
from collections.abc import AsyncIterator
from pathlib import Path

import psycopg
import pytest

from relay.db import Connection, connect
from warmups.w4_sql import (
    add_event,
    add_job,
    claim_next,
    finish_and_record,
    finish_job,
    jobs_without_events,
    pages_by_status,
)

SCHEMA = (Path(__file__).parent / "w4_schema.sql").read_bytes()
LIMIT = 5


@pytest.fixture
async def shop(conn: Connection) -> Connection:
    """A connection to an empty print shop."""
    await conn.execute(SCHEMA)
    return conn


@pytest.fixture
async def other(shop: Connection, db_url: str) -> AsyncIterator[Connection]:
    """A second connection to the same shop."""
    async with await connect(db_url) as connection:
        yield connection


async def insert_job(
    conn: Connection, status: str = "queued", printer: str | None = None, pages: int = 1
) -> int:
    cursor = await conn.execute(
        "INSERT INTO print_jobs (title, pages, status, printer) "
        "VALUES ('essay', %s, %s, %s) RETURNING id",
        [pages, status, printer],
    )
    row = await cursor.fetchone()
    assert row is not None
    return row[0]


async def get_job(conn: Connection, job_id: int) -> tuple[str, str | None]:
    cursor = await conn.execute("SELECT status, printer FROM print_jobs WHERE id = %s", [job_id])
    row = await cursor.fetchone()
    assert row is not None
    return row[0], row[1]


async def get_events(conn: Connection, job_id: int) -> list[tuple[int, str]]:
    cursor = await conn.execute(
        "SELECT seq, kind FROM job_events WHERE job_id = %s ORDER BY seq", [job_id]
    )
    return [(row[0], row[1]) for row in await cursor.fetchall()]


async def test_4a_adds_a_job(shop: Connection) -> None:
    title = "Robert'); DROP TABLE print_jobs;--"
    job_id = await add_job(shop, title, 3)
    cursor = await shop.execute("SELECT id, title, pages, status FROM print_jobs")
    assert await cursor.fetchall() == [(job_id, title, 3, "queued")]


async def test_4b_adds_up_pages(shop: Connection) -> None:
    assert await pages_by_status(shop) == {}
    await insert_job(shop, pages=5)
    await insert_job(shop, pages=7)
    await insert_job(shop, "done", pages=3)
    assert await pages_by_status(shop) == {"queued": 12, "done": 3}


async def test_4c_finds_jobs_without_events(shop: Connection) -> None:
    first, second, third = [await insert_job(shop) for _ in range(3)]
    await shop.execute("INSERT INTO job_events VALUES (%s, 1, 'started')", [second])
    await shop.execute("INSERT INTO job_events VALUES (%s, 2, 'finished')", [second])
    assert await jobs_without_events(shop) == [first, third]


async def test_4d_finishes_only_its_own_job(shop: Connection) -> None:
    job_id = await insert_job(shop, "printing", "north")
    bystander = await insert_job(shop, "printing", "north")

    assert await finish_job(shop, job_id, "south") is False
    assert await get_job(shop, job_id) == ("printing", "north")

    assert await finish_job(shop, job_id, "north") is True
    assert (await get_job(shop, job_id))[0] == "done"
    assert (await get_job(shop, bystander))[0] == "printing"

    assert await finish_job(shop, job_id, "north") is False, "it was already done"


async def test_4e_repeating_an_event_changes_nothing(shop: Connection) -> None:
    job_id = await insert_job(shop)
    assert await add_event(shop, job_id, 1, "started") is True
    assert await add_event(shop, job_id, 1, "something else") is False
    assert await add_event(shop, job_id, 2, "finished") is True
    assert await get_events(shop, job_id) == [(1, "started"), (2, "finished")]


async def test_4f_does_both(shop: Connection, other: Connection) -> None:
    job_id = await insert_job(shop, "printing", "north")
    await finish_and_record(shop, job_id, 1)
    # Read through another connection, which only sees committed changes.
    assert (await get_job(other, job_id))[0] == "done"
    assert await get_events(other, job_id) == [(1, "finished")]


async def test_4f_or_neither(shop: Connection) -> None:
    taken = await insert_job(shop, "printing", "north")
    await shop.execute("INSERT INTO job_events VALUES (%s, 1, 'started')", [taken])
    with pytest.raises(psycopg.errors.UniqueViolation):
        await finish_and_record(shop, taken, 1)
    assert (await get_job(shop, taken))[0] == "printing"
    assert await get_events(shop, taken) == [(1, "started")]


async def test_4g_claims_the_oldest_queued_job(shop: Connection) -> None:
    await insert_job(shop, "done")
    first, second = await insert_job(shop), await insert_job(shop)
    assert await claim_next(shop, "north") == first
    assert await get_job(shop, first) == ("printing", "north")
    assert await claim_next(shop, "south") == second
    assert await claim_next(shop, "north") is None


async def test_4g_does_not_wait_for_another_claim(shop: Connection, other: Connection) -> None:
    first, second = await insert_job(shop), await insert_job(shop)
    async with asyncio.timeout(LIMIT):
        async with shop.transaction():
            assert await claim_next(shop, "north") == first
            # The first claim isn't committed yet, so its row is still locked.
            assert await claim_next(other, "south") == second
            assert await claim_next(other, "south") is None


async def test_4g_many_printers_share_the_work(shop: Connection, db_url: str) -> None:
    expected = [await insert_job(shop) for _ in range(40)]

    async def printer(name: str) -> list[int]:
        claimed: list[int] = []
        async with await connect(db_url) as conn:
            while (job_id := await claim_next(conn, name)) is not None:
                claimed.append(job_id)
        return claimed

    async with asyncio.timeout(LIMIT):
        results = await asyncio.gather(*(printer(f"printer {n}") for n in range(5)))
    assert sorted(job_id for claimed in results for job_id in claimed) == expected
