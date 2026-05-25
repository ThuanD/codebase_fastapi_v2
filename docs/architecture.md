# Architecture

A layered, async FastAPI application. Each layer depends only on the
layer below it.

```
HTTP layer       src/app/api/v1/endpoints/      FastAPI routes
   │
Service layer    src/app/services/              Business logic, orchestration
   │
Repository layer src/app/repositories/          DB access (async SQLAlchemy)
   │
Model layer      src/app/models/                ORM mapped models
```

Cross-cutting:

| Concern        | Where                                     |
| -------------- | ----------------------------------------- |
| Interfaces     | `src/app/interfaces/` (Protocols, Result) |
| Schemas        | `src/app/schemas/` (Pydantic v2)          |
| Middleware     | `src/app/middleware/`                     |
| Config         | `src/app/core/config.py`                  |
| Lifecycle      | `src/app/core/lifecycle.py`               |
| Security / JWT | `src/app/core/security.py`                |
| Logging        | `src/app/core/logging.py` (structlog)     |

## Async stack

- **Engine:** `postgresql+asyncpg://...` in production,
  `sqlite+aiosqlite:///:memory:` in tests.
- **Session:** `AsyncSession` from
  `src/app/core/database.py::AsyncSessionLocal`.
- **Repositories** use `select()` + `await session.execute(...)`.
- **Services / endpoints** are `async def` end-to-end. No sync DB calls
  in the request path.

## Models (SQLAlchemy 2.0)

Models declare columns with `Mapped[...]` + `mapped_column(...)` on a
`DeclarativeBase` (`src/app/models/base.py::Base`). This gives both
runtime mapping and accurate static types so repositories see real
attribute types instead of `Column[X]`.

## Result pattern

`src/app/interfaces/result.py::Result[T]` wraps success/failure without
exceptions in the service layer. Services return `Result[T]`; endpoints
translate failures into `HTTPException`. Use `.propagate()` to forward
a failed `Result` across types.

## Background tasks

Celery (`src/app/core/celery.py::celery_app`) backed by Redis. Long
running work goes through `src/app/services/tasks.py`. The
`BackgroundTaskManager` in `lifecycle.py` waits for in-flight tasks at
shutdown.

## Health & observability

- `/api/v1/health/live` — liveness (always 200 if process is up).
- `/api/v1/health/ready` — readiness (probes DB + Redis, returns 503 if
  either is down).
- `/api/v1/health/` — combined summary, always 200.
- `/metrics` — Prometheus scrape endpoint
  (`prometheus-fastapi-instrumentator`).
- `/api/v1/metrics/*` — app-internal counters / histograms.

See [observability.md](observability.md) for details.

## Testing

- Unit tests in `tests/unit/` — pure logic, no I/O.
- Integration tests in `tests/integration/` — full app via
  `httpx.AsyncClient` against the in-memory SQLite engine.
- Contract / performance tests in `tests/contract/`, `tests/performance/`.
- Coverage gate: 80% (enforced in `pyproject.toml`).
