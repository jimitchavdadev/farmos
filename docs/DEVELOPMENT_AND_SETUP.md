# Development and Setup — FarmOS: Agricultural Operations Platform (A01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Environment Variables (`.env.example`)
- `APP_ENV`
- `LOG_LEVEL`
- `SECRET_KEY`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `DATABASE_URL`
- `SYNC_DATABASE_URL`
- `REDIS_URL`
- `CELERY_BROKER_URL`
- `CELERY_RESULT_BACKEND`
- `CORS_ORIGINS`
- `VITE_API_BASE_URL`
- `POSTGRES_PORT`
- `REDIS_PORT`
- `API_PORT`
- `WEB_PORT`

## 2. Setup Instructions (from `README.md`)
# FarmOS — Agricultural Operations Platform

FarmOS is an end-to-end farm operations management platform built to unify field parcel mapping, crop cycle planning, input inventory control, worker task scheduling, expense accounting, harvest yield tracking, and offline-first field synchronization.

## Problem & Solution
Agricultural operations often fragment field maps, input spreadsheets, labour logs, and harvest tickets across disconnected tools. FarmOS provides a single operational ledger where:
- **GeoJSON Parcel Mapping**: Computes parcel areas in hectares and centroids from polygon coordinates.
- **Transactional Operations**: Applying fertilizer/seed automatically decrements stock and records an input expense; completing worker tasks with actual hours posts labour expenses idempotently.
- **Offline Field Queue**: Stores task/expense/harvest mutations in browser IndexedDB (`idb`) and flushes them via an idempotent `/api/v1/sync/batch` endpoint keyed by `client_mutation_id`.
- **Performance Analytics**: Aggregates per-farm and per-field cost/ha, yield/ha, gross margin, and low-stock reorder alerts.

## Tech Stack
- **Backend**: FastAPI, SQLAlchemy 2.0 (async), GeoAlchemy2, Shapely, Alembic, Celery, Redis, PyJWT, Argon2 (`pwdlib`)
- **Database**: PostgreSQL 16 + PostGIS 3.4 (production/Docker), SQLite+aiosqlite (isolated unit tests & zero-infra local smoke runs)
- **Frontend**: React 19, TypeScript, Vite, IndexedDB (`idb`), Vitest + React Testing Library
- **Infrastructure**: Docker Compose (`postgis`, `redis`, `api`, `celery-worker`, `web` Nginx)

## Quick Start (Local)
1. **Backend**:
   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r backend/requirements-dev.txt
   cd backend
   DATABASE_URL="sqlite+aiosqlite:///./farmos.db" ../.venv/bin/python3 -m app.db.seed
   DATABASE_URL="sqlite+aiosqlite:///./farmos.db" ../.venv/bin/uvicorn app.main:app --port 8101
   ```
2. **Frontend**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
3. Open `http://localhost:5101` and click **Fill Seed Demo** (`manager@farmos.org` / `FarmOSDemo2026!`) or register a new account.

## Documentation Index
- [SYSTEM_DESIGN.md](SYSTEM_DESIGN.md) | [DATABASE.md](DATABASE.md) | [API.md](API.md)
- [DEVELOPMENT.md](DEVELOPMENT.md) | [TESTING.md](TESTING.md) | [DEPLOYMENT.md](DEPLOYMENT.md)
- [ROADMAP.md](ROADMAP.md) | [DECISIONS.md](DECISIONS.md) | [PROJECT_STATUS.md](PROJECT_STATUS.md) | [CHANGELOG.md](CHANGELOG.md)

