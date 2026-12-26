import asyncio
from pathlib import Path

import psycopg
import pytest

from relay.db import Connection, connect, migrate


async def table_exists(conn: Connection, name: str) -> bool:
    cursor = await conn.execute("SELECT to_regclass(%s) IS NOT NULL", [name])
    row = await cursor.fetchone()
    assert row is not None
    return row[0]


async def test_applies_new_files_once_in_name_order(conn: Connection, tmp_path: Path) -> None:
    (tmp_path / "0002_add_color.sql").write_text("ALTER TABLE widgets ADD COLUMN color text;")
    (tmp_path / "0001_widgets.sql").write_text("CREATE TABLE widgets (id int);")

    assert await migrate(conn, tmp_path) == ["0001_widgets.sql", "0002_add_color.sql"]
    assert await migrate(conn, tmp_path) == []

    (tmp_path / "0003_gadgets.sql").write_text("CREATE TABLE gadgets (id int);")
    assert await migrate(conn, tmp_path) == ["0003_gadgets.sql"]


async def test_failing_migration_changes_nothing(conn: Connection, tmp_path: Path) -> None:
    (tmp_path / "0001_widgets.sql").write_text("CREATE TABLE widgets (id int);")
    (tmp_path / "0002_broken.sql").write_text("CREATE TABLE oops (id not_a_type);")

    with pytest.raises(psycopg.errors.UndefinedObject):
        await migrate(conn, tmp_path)

    assert not await table_exists(conn, "widgets")


async def test_two_processes_can_migrate_at_once(db_url: str, tmp_path: Path) -> None:
    (tmp_path / "0001_widgets.sql").write_text("CREATE TABLE widgets (id int);")
    first, second = await connect(db_url), await connect(db_url)
    async with first, second:
        results = await asyncio.gather(migrate(first, tmp_path), migrate(second, tmp_path))

    assert sorted(results) == [[], ["0001_widgets.sql"]]


async def test_real_migrations_apply(conn: Connection) -> None:
    await migrate(conn)
    assert await migrate(conn) == []
