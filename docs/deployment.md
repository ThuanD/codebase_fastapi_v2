# Deployment

## Local development (docker compose)

```bash
cp .env.example .env       # adjust SECRET_KEY etc.
make up                    # docker compose -f docker/compose.yaml up -d
make migrate               # alembic upgrade head
make logs                  # follow logs
make down                  # stop everything
```

Services started: `postgres`, `redis`, `api` (uvicorn on :8000),
`celery-worker`, `celery-beat`, `flower` (:5555).

## Production (docker compose)

```bash
cp .env.example .env.production
# edit .env.production with real SECRET_KEY, DB credentials, ALLOWED_ORIGINS, ...
docker compose -f docker/compose.prod.yaml up -d
docker compose -f docker/compose.prod.yaml exec api alembic upgrade head
```

The production file additionally runs `nginx` as a reverse proxy
(expects `docker/nginx.conf` and `docker/ssl/` to exist).

## Environment variables

Source of truth: `.env.example`. Minimum required:

| Variable                | Notes                                                |
| ----------------------- | ---------------------------------------------------- |
| `DATABASE_URL`          | Must use `postgresql+asyncpg://...` (async driver).  |
| `REDIS_URL`             | `redis://host:6379/0`                                |
| `SECRET_KEY`            | ≥ 32 chars. **Rotate per environment.**              |
| `CELERY_BROKER_URL`     | Usually the same Redis as cache (different db).      |
| `CELERY_RESULT_BACKEND` | Same Redis cluster.                                  |
| `ALLOWED_ORIGINS`       | JSON array, e.g. `["https://app.example.com"]`.      |

## Migrations

Migrations are **not** auto-applied on container start — by design, so
the deploy operator stays in control.

```bash
# Locally
make migrate

# In a running container
docker compose exec api alembic upgrade head

# Create a new migration after model changes
uv run alembic revision --autogenerate -m "describe change"
```

## Docker image

Multi-stage build (`Dockerfile`):

- Stage 1 (`builder`): installs deps with `uv sync --no-dev`.
- Stage 2 (`production`): copies the resolved venv + source, runs as a
  non-root `appuser`, includes a `HEALTHCHECK` against
  `/api/v1/health/live`.

`.dockerignore` keeps `.git`, `.venv`, `tests/`, caches, and any `.env*`
file (except `.env.example`) out of the image.

## CI

`.github/workflows/ci.yml`:

- Lint (ruff), format check, mypy strict (`mypy -p src.app`).
- Bandit security scan (config in `pyproject.toml::[tool.bandit]`).
- Pytest with 80% coverage gate, against ephemeral postgres + redis
  service containers.
- Build the Docker image and smoke-test it against the live API.

`.github/workflows/codeql.yml` runs CodeQL on push, PR, and weekly.

## Graceful shutdown

`src/app/core/lifecycle.py` installs signal handlers (SIGTERM, SIGINT).
On shutdown the app:

1. Stops accepting new connections.
2. Waits up to 30s for in-flight HTTP requests.
3. Waits for background tasks to finish.
4. Tells Celery workers to stop.
5. Disposes the async engine and closes Redis connections.

Use `docker stop --time 60 <container>` (or a Kubernetes
`terminationGracePeriodSeconds` ≥ 60) so the shutdown sequence has time
to complete.
