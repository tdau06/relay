# Warm-ups

Practice for days 1 and 2, before building the engine. This branch is separate from `main`,
so nothing here ends up in the finished project.

Write the code yourself with AI completions off. If you're stuck for 15 minutes, ask Claude for a
hint, not the answer. After each part passes, ask it to review your code.

| Day | File | You practice | You'll use it in Relay for |
|---|---|---|---|
| 1 | `w1_types.py` | Dataclasses, enums, protocols, `match` | Task states, and swapping the fake agent for a real one |
| 1 | `test_w2_yours.py` | pytest: tables of cases, fixtures, fake clocks | Testing timeouts without waiting for them |
| 1 | `w3_async.py`, 3a to 3c | Running things together, timeouts, cleanup | Workers that shut down properly |
| 2 | `w3_async.py`, 3d and 3e | Worker pools, a repeating background task | Workers, and renewing a claim while an agent runs |
| 2 | `w4_sql.py` | Transactions, safe updates, claiming rows | Saved history and the scheduler |

## Running them

From the `relay` folder, with Docker open:

```sh
make up                                         # start Postgres, needed for warm-up 4
uv run pytest warmups/test_w1_types.py -x       # stop at the first failure
uv run pytest warmups/test_w3_async.py -k 3a    # only exercise 3a
uv run basedpyright warmups/w1_types.py         # type check one file
uv run python -m warmups.check_w2               # do your warm-up 2 tests catch bugs?
```

The tests fail until you fill in the code. That's expected. Commit after each part:

```sh
git add warmups && git commit -m "Finish warm-up 1" && git push
```

## Useful reading

- [Dataclasses](https://docs.python.org/3/library/dataclasses.html),
  [enums](https://docs.python.org/3/library/enum.html),
  [protocols](https://typing.python.org/en/latest/spec/protocol.html)
- [pytest: parametrize](https://docs.pytest.org/en/stable/how-to/parametrize.html),
  [fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html)
- [asyncio tasks](https://docs.python.org/3/library/asyncio-task.html),
  [queues](https://docs.python.org/3/library/asyncio-queue.html)
- [psycopg basics](https://www.psycopg.org/psycopg3/docs/basic/usage.html),
  [transactions](https://www.psycopg.org/psycopg3/docs/basic/transactions.html)
- [Postgres SELECT](https://www.postgresql.org/docs/18/sql-select.html), the "Locking Clause" section

## Before day 3

You're ready for the engine when you can answer these out loud, without notes:

1. A worker dies halfway through a task. What does the next worker read, and where does it start?
2. Why does a claim expire? What goes wrong if the time is too short, or too long?
3. A worker freezes for a minute, then wakes up. What stops it from overwriting newer work?
4. Why can an interrupted step run twice, and why can't we fully prevent that?
5. What does `SKIP LOCKED` do that a plain `FOR UPDATE` doesn't?
6. In 4d, why is one UPDATE safer than a SELECT followed by an UPDATE?
