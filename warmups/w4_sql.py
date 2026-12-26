"""Warm-up 4: SQL from Python. Postgres must be running (`make up`).

Read w4_schema.sql first. The basic pattern is:

    cursor = await conn.execute("SELECT title FROM print_jobs WHERE id = %s", [job_id])
    row = await cursor.fetchone()   # a tuple, or None if no row matched

Always pass values through %s. Never put them in the SQL with an f-string.
Each statement commits by itself, unless it's inside `async with conn.transaction():`.

    uv run pytest warmups/test_w4_sql.py -x
"""

from relay.db import Connection


async def add_job(conn: Connection, title: str, pages: int) -> int:
    """4a. Insert a job and return its new id. Look up `RETURNING`."""
    raise NotImplementedError


async def pages_by_status(conn: Connection) -> dict[str, int]:
    """4b. Return the total pages for each status, such as {"queued": 12, "done": 3}.

    Let Postgres do the adding, with GROUP BY.
    """
    raise NotImplementedError


async def jobs_without_events(conn: Connection) -> list[int]:
    """4c. Return the ids of jobs with no rows in job_events, lowest first. One query."""
    raise NotImplementedError


async def finish_job(conn: Connection, job_id: int, printer: str) -> bool:
    """4d. Mark a job done, but only if it's printing on this printer.

    Return whether it changed. Use one UPDATE, and look at `cursor.rowcount`.
    Reading first and then updating leaves a gap in which another printer can
    change the row. Be ready to explain that gap.
    """
    raise NotImplementedError


async def add_event(conn: Connection, job_id: int, seq: int, kind: str) -> bool:
    """4e. Record an event. If that job already has an event with this seq, change nothing.

    Return whether a row was added. Look up `ON CONFLICT`.
    """
    raise NotImplementedError


async def finish_and_record(conn: Connection, job_id: int, seq: int) -> None:
    """4f. Mark the job done AND add a "finished" event with this seq. Both, or neither.

    If the seq is taken, let the database's error come out, and leave the job as
    it was. So use a plain INSERT here, not add_event.
    """
    raise NotImplementedError


async def claim_next(conn: Connection, printer: str) -> int | None:
    """4g. Give the lowest-id queued job to this printer, and return its id.

    Set its status to 'printing' and its printer. Return None if nothing is free.
    Two printers calling this together must get different jobs, and neither
    should wait for the other. Look up `FOR UPDATE SKIP LOCKED`. One statement
    can do it: UPDATE ... WHERE id = (SELECT ...) RETURNING id.
    """
    raise NotImplementedError
