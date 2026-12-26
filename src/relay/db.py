"""Postgres connections and schema migrations."""

from pathlib import Path

import psycopg
from psycopg.rows import TupleRow

type Connection = psycopg.AsyncConnection[TupleRow]

MIGRATIONS_DIR = Path(__file__).parent / "migrations"

# Any fixed number works. It stops two processes from migrating at the same time.
_MIGRATION_LOCK = 7_235_291


async def connect(url: str) -> Connection:
    """Open a connection in autocommit mode.

    Each statement commits on its own. When several statements must succeed or
    fail together, wrap them in `async with conn.transaction():`.
    """
    return await psycopg.AsyncConnection.connect(url, autocommit=True)


async def migrate(conn: Connection, directory: Path = MIGRATIONS_DIR) -> list[str]:
    """Apply each new .sql file in name order, and return the names applied.

    All new files run in one transaction, so a failing migration changes nothing.
    """
    async with conn.transaction():
        await conn.execute("SELECT pg_advisory_xact_lock(%s)", [_MIGRATION_LOCK])
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                name       text PRIMARY KEY,
                applied_at timestamptz NOT NULL DEFAULT now()
            )
            """
        )
        cursor = await conn.execute("SELECT name FROM schema_migrations")
        done = {row[0] for row in await cursor.fetchall()}

        applied: list[str] = []
        # Blocking reads are fine here: migrations run before any other work starts.
        for path in sorted(directory.glob("*.sql")):  # noqa: ASYNC240
            if path.name in done:
                continue
            await conn.execute(path.read_bytes())
            await conn.execute("INSERT INTO schema_migrations (name) VALUES (%s)", [path.name])
            applied.append(path.name)
    return applied
