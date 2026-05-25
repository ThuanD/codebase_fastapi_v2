# Observability

## Logging

Structured JSON logs via [structlog](https://www.structlog.org/),
configured in `src/app/core/logging.py::configure_logging()`.

Each request gets a `correlation_id` (UUID) from
`CorrelationMiddleware`; downstream log lines inside the request
include it under `extra.correlation_id`.

Log lines are written to stdout — pick them up with your log shipper
(Loki, ELK, CloudWatch, ...).

## Health checks

| Endpoint                  | Purpose            | Use                                    |
| ------------------------- | ------------------ | -------------------------------------- |
| `/api/v1/health/live`     | Liveness probe     | "Is the process running?" — always 200 |
| `/api/v1/health/ready`    | Readiness probe    | Probes DB + Redis; 200 / 503           |
| `/api/v1/health/`         | Combined summary   | Returns 200 with per-component status  |

Wire `/api/v1/health/live` to the Kubernetes liveness probe and
`/api/v1/health/ready` to the readiness probe.

## Metrics

Two complementary surfaces:

### `/metrics` — Prometheus scrape

Exposed via
[`prometheus-fastapi-instrumentator`](https://github.com/trallnag/prometheus-fastapi-instrumentator)
in `src/app/main.py`. Standard RED metrics:

- `http_requests_total{method,handler,status}`
- `http_request_duration_seconds_bucket{...}` (histogram)
- `http_request_size_bytes`, `http_response_size_bytes`
- Python runtime gauges (GC, fds, memory).

The scrape endpoint itself and `/api/v1/health/live` are excluded from
the RED time series to keep cardinality low.

Sample Prometheus scrape config:

```yaml
scrape_configs:
  - job_name: fastapi
    metrics_path: /metrics
    static_configs:
      - targets: ["api:8000"]
```

### `/api/v1/metrics/*` — app-internal

Domain-shaped views over the in-memory `MetricsCollector`
(`src/app/services/metrics.py`):

| Path                          | Returns                                              |
| ----------------------------- | ---------------------------------------------------- |
| `/api/v1/metrics/overview`    | All counters, gauges, histograms, active timers.     |
| `/api/v1/metrics/requests`    | HTTP request counts + duration summaries.            |
| `/api/v1/metrics/database`    | DB query counts + duration summaries.                |
| `/api/v1/metrics/cache`       | Cache hits / misses / hit-rate.                      |
| `/api/v1/metrics/tasks`       | Background-task started / completed / failed counts. |
| `/api/v1/metrics/system`      | Gauges + active timer counts.                        |
| `/api/v1/metrics/health`      | Whether metrics collection is active.                |
| `DELETE /api/v1/metrics/reset`| Reset all in-memory metrics.                         |

These are recorded by the middleware in `src/app/middleware/metrics.py`
(http_requests_total, db_queries_total, cache_hits_total,
bg_tasks_*_total) and are useful for ad-hoc debugging without a
Prometheus deployment.

## Audit log

`src/app/middleware/audit.py` + `src/app/services/audit.py` emit
structured `AUDIT_EVENT` log lines for every HTTP request with
`user_id`, `ip`, `user_agent`, `resource`, `action`, and HTTP status.
Forward these to your SIEM if you need security auditing.

## Tracing

Not wired by default. If you need distributed tracing, add OpenTelemetry:

```bash
uv add opentelemetry-distro opentelemetry-instrumentation-fastapi \
       opentelemetry-instrumentation-sqlalchemy \
       opentelemetry-instrumentation-redis
```

then `FastAPIInstrumentor.instrument_app(app)` next to the Prometheus
instrumentation in `src/app/main.py`.
