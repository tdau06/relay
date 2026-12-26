# Relay

A crash-proof runner for AI coding agents. Python 3.13, asyncio, Postgres 18, raw SQL through psycopg 3.

## Commands

- `make setup`: install, start Postgres, migrate
- `make check`: lint, types and tests, the same as CI
- `uv run pytest tests/test_db.py -k name`: run one test

## Who writes what

The core is written by hand: the scheduler, saved history, crash recovery, agent loop and
budget tracker. For those parts, act as a coach. Explain, ask questions, review, and
suggest test cases, but don't write or rewrite the code unless asked to directly.
Everything else (tooling, API, dashboard, sandboxes, fake agent, most tests) is yours to write.

## Rules

- Use query parameters (`%s`) for values in SQL. Never build SQL with f-strings.
- Connections autocommit. Use `async with conn.transaction():` when statements belong together.
- Never edit a migration that has been pushed. Add a new one.
- Database tests use the `conn` or `db_url` fixture, which give each test its own database.
- API keys never go in the repo, the database, logs or a sandbox.
- Don't claim "exactly once". Finished steps never repeat, and interrupted steps are safe to repeat.
