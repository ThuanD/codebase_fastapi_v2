# Quick Start

## Prerequisites

- **Python 3.13+**
- **Docker & Docker Compose v2**
- **uv** — `pipx install uv` or `pip install uv`

PostgreSQL and Redis are provided by `docker compose`, no need to install
them locally.

## Get the app running (5 commands)

```bash
git clone <repository-url>
cd codebase_fastapi_v2
cp .env.example .env       # adjust SECRET_KEY for anything non-throwaway
make up                    # postgres + redis + api + celery (+ flower)
make migrate               # alembic upgrade head
```

That's it. The API is on http://localhost:8000.

| URL                                  | What                                    |
| ------------------------------------ | --------------------------------------- |
| http://localhost:8000/docs           | OpenAPI / Swagger UI                    |
| http://localhost:8000/redoc          | ReDoc                                   |
| http://localhost:8000/api/v1/health/ | Combined health summary                 |
| http://localhost:8000/metrics        | Prometheus scrape endpoint              |
| http://localhost:5555                | Flower (Celery dashboard)               |

Tear down with `make down`. Tail logs with `make logs`.

## Required environment variables

Edit `.env` (copied from `.env.example`). The minimum to rotate before
exposing the app to anything real:

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@postgres:5432/fastapi_boilerplate
REDIS_URL=redis://redis:6379/0
SECRET_KEY=<at least 32 chars, rotate per environment>
CELERY_BROKER_URL=redis://redis:6379/1
CELERY_RESULT_BACKEND=redis://redis:6379/2
```

The async engine **requires** the `+asyncpg` driver in `DATABASE_URL`.

## Local development (no Docker)

```bash
make install           # uv sync --extra dev
make migrate           # against the DATABASE_URL in .env
make run               # uvicorn with --reload
```

Run Celery and Flower in extra terminals if you need them:

```bash
uv run celery -A src.app.core.celery:celery_app worker --loglevel=info
uv run celery -A src.app.core.celery:celery_app beat --loglevel=info
uv run celery -A src.app.core.celery:celery_app flower --port=5555
```

## Verify the install

```bash
make lint              # ruff
make typecheck         # mypy strict
make security          # bandit
make test-cov          # pytest with the 80% coverage gate
```

All targets are wrapped in `make help` if you forget any.

## Smoke-test the auth flow

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@example.com","password":"StrongPass1!","first_name":"Demo","last_name":"User"}'

curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@example.com","password":"StrongPass1!"}'
# -> { "access_token": "...", "refresh_token": "...", ... }

curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer <access_token>"
```

## Next

- [docs/architecture.md](docs/architecture.md) — how the layers fit together.
- [docs/deployment.md](docs/deployment.md) — production deploy and migrations.
- [docs/observability.md](docs/observability.md) — logging, health, Prometheus.
- [DEVELOPMENT.md](DEVELOPMENT.md) — extending the template.
