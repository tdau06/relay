.PHONY: setup up down migrate psql test lint format types check

setup: ## Install dependencies, start Postgres, apply migrations
	uv sync
	$(MAKE) up migrate

up: ## Start Postgres and wait until it is ready
	docker compose up -d --wait

down: ## Stop Postgres (data is kept)
	docker compose down

migrate:
	uv run relay migrate

psql: ## Open a SQL prompt in the dev database
	docker compose exec postgres psql -U relay relay

test:
	uv run pytest

lint:
	uv run ruff check .
	uv run ruff format --check .

format:
	uv run ruff check --fix .
	uv run ruff format .

types:
	uv run basedpyright

check: lint types test ## Everything CI runs
