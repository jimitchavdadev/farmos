# FarmOS — Deployment & Operations

## Container Architecture (`docker-compose.yml`)
- `postgres`: `postgis/postgis:16-3.4-alpine` with healthcheck
- `redis`: `redis:7-alpine` with healthcheck
- `api`: Multi-stage `python:3.12-slim` non-root FastAPI container (`/api/v1/health` healthcheck)
- `celery-worker`: Background worker consuming queue `farmos`
- `web`: Multi-stage `node:22-alpine` -> `nginx:1.27-alpine` container proxying `/api/` to `api:8000`

## Environment Configuration
Copy `.env.example` to `.env` and replace `SECRET_KEY` (minimum 32 characters) and PostgreSQL credentials before starting in production:
```bash
docker compose up -d --build
docker compose exec api alembic upgrade head
docker compose exec api python -m app.db.seed
```

## Operational Recovery
- Database migrations are reversible via `alembic downgrade -1`.
- KPI Redis cache entries expire automatically in 60 seconds (`farmos:kpi:{farm_id}`) and fall back gracefully to live SQL queries if Redis is unavailable.
