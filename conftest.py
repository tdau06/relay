"""Fixtures shared by every test."""

import uuid
from collections.abc import AsyncIterator

import pytest
from psycopg import sql
from psycopg.conninfo import make_conninfo

from relay.config import database_url
from relay.db import Connection, connect


@pytest.fixture
async def db_url() -> AsyncIterator[str]:
    """The URL of a new, empty database that is deleted after the test.

    Crash and concurrency tests need several connections that really commit, so
    wrapping each test in a transaction and rolling it back wouldn't work.
    """
    name = f"relay_test_{uuid.uuid4().hex}"
    admin = await connect(database_url())
    async with admin:
        await admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
        try:
            yield make_conninfo(database_url(), dbname=name)
        finally:
            await admin.execute(
                sql.SQL("DROP DATABASE {} WITH (FORCE)").format(sql.Identifier(name))
            )


@pytest.fixture
async def conn(db_url: str) -> AsyncIterator[Connection]:
    """One open connection to this test's database."""
    connection = await connect(db_url)
    async with connection:
        yield connection
