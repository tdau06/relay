# Relay

A crash-proof runner for AI coding agents.

Give Relay a repo, a list of coding tasks and a budget. Agents work through the tasks in
parallel, and each task whose tests pass becomes a pull request. If a worker dies partway
through, another one continues from the last saved point.

> **Status: early development.** The project setup is in place. The engine is being built now.

## Design

Each task runs as fixed steps: prepare the repo, agent rounds, run the tests, push, open the
pull request. Three ideas are meant to make that survive crashes:

- **Saved history.** Each finished step is recorded in Postgres, so a new worker starts at the
  first unfinished one.
- **Leases.** A worker claims a task for a short time and keeps renewing. If it dies, the lease
  expires and another worker takes over.
- **Claim numbers.** Every claim gets a higher number, and the database rejects writes that carry
  an old one. A frozen worker that wakes up late can't overwrite newer work.

The goal is that finished steps never run again, and interrupted steps are safe to repeat.

## Run it locally

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and
[Docker](https://docs.docker.com/get-started/get-docker/). uv installs the right Python for you.

```sh
git clone https://github.com/tdau06/relay.git
cd relay
make setup   # install dependencies, start Postgres, apply migrations
make check   # lint, type check and test
```

| Command | What it does |
|---|---|
| `make up` / `make down` | Start or stop Postgres. Your data is kept. |
| `make test` | Run the tests |
| `make format` | Fix formatting and simple lint problems |
| `make psql` | Open a SQL prompt in the dev database |

Postgres listens on port 5433. Set `DATABASE_URL` to use a different database.
