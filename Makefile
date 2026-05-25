.DEFAULT_GOAL := help
.PHONY: help install lock lint format typecheck security test test-cov run \
        up down logs migrate seed shell clean

UV ?= uv
COMPOSE ?= docker compose -f docker/compose.yaml

help:  ## Show this help
	@awk 'BEGIN {FS = ":.*##"; printf "Targets:\n"} \
	/^[a-zA-Z_-]+:.*?##/ {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install:  ## Install dev dependencies via uv
	$(UV) sync --extra dev

lock:  ## Regenerate uv.lock
	$(UV) lock

lint:  ## Ruff lint
	$(UV) run ruff check src/ tests/

format:  ## Ruff format
	$(UV) run ruff format src/ tests/

typecheck:  ## Mypy strict
	$(UV) run mypy -p src.app

security:  ## Bandit security scan
	$(UV) run bandit -r src/ -c pyproject.toml

test:  ## Run tests
	$(UV) run pytest

test-cov:  ## Run tests with coverage gate
	$(UV) run pytest --cov=src --cov-report=term-missing --cov-report=html

run:  ## Run the API locally with reload
	$(UV) run uvicorn src.app.main:app --reload --host 0.0.0.0 --port 8000

up:  ## Start all services via docker compose
	$(COMPOSE) up -d

down:  ## Stop all services
	$(COMPOSE) down

logs:  ## Tail compose logs
	$(COMPOSE) logs -f

migrate:  ## Apply alembic migrations to the configured DB
	$(UV) run alembic upgrade head

seed:  ## Seed initial data
	$(UV) run python scripts/seed_data.py

shell:  ## Open a python shell with the app context
	$(UV) run python

clean:  ## Remove build / cache artifacts
	rm -rf .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage coverage.xml
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
