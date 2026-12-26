"""The `relay` command."""

import argparse
import asyncio
import sys

import psycopg

from relay.config import database_url
from relay.db import connect, migrate


async def _migrate() -> None:
    conn = await connect(database_url())
    async with conn:
        applied = await migrate(conn)
    for name in applied:
        print(f"applied {name}")
    if not applied:
        print("database is up to date")


def main() -> None:
    parser = argparse.ArgumentParser(prog="relay")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("migrate", help="apply new database migrations")
    parser.parse_args()

    try:
        asyncio.run(_migrate())
    except psycopg.OperationalError as error:
        sys.exit(f"Could not use the database. Is Postgres running (`make up`)?\n{error}")
