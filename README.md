# FarmOS — Agricultural Operations & Accounting Platform

FarmOS is a full-stack agricultural operations platform built with **FastAPI**, **SQLAlchemy 2.0 (async) + PostgreSQL**, **Shapely**, **Redis / Celery**, and **React 19 + TypeScript + IndexedDB**. It manages farms, GeoJSON field polygons, crop cycles, input stock deductions, worker tasks with idempotent labour accounting, harvest records, profitability KPIs, and offline-first mutation synchronization.

## Table of Contents

- [Problem Statement](#problem-statement)
- [Key Capabilities](#key-capabilities)
- [Application Screenshots](#application-screenshots)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Database & API Overview](#database--api-overview)
- [Authentication & Security](#authentication--security)
- [Project Structure](#project-structure)
- [Local Setup, Running & Testing](#local-setup-running--testing)
- [Verified Test Results](#verified-test-results)
- [Known Limitations & Roadmap](#known-limitations--roadmap)
- [Documentation Index](#documentation-index)
- [Contributing](#contributing)

## Problem Statement

Farm operations span field mapping, agronomic scheduling, chemical/seed inventory, field-crew labour, and harvest accounting—often in low-connectivity fields. FarmOS unifies operational records and automated expense posting in PostgreSQL while queuing field mutations in IndexedDB when offline.

## Key Capabilities

- **GeoJSON Field Mapping (`FieldMapPanel.tsx`):** Validates polygon geometry via Shapely (`geo_service.py`), computes area in hectares and centroid coordinates, and renders an interactive SVG parcel map.
- **Crop Cycles & Phenology (`CropCalendarPanel.tsx`):** Schedules planting/harvest windows and advances growth stages (`planned` -> `harvested`).
- **Input Inventory & Worker Labour (`InventoryTasksPanel.tsx`):** Atomically deducts input stock (`409` on overdraw) and posts `input` and idempotent `labour` (`task:{id}`) expenses.
- **Finance, Harvests & KPIs (`FinanceHarvestPanel.tsx`):** Computes `cost_per_ha`, `yield_per_ha`, `gross_margin`, and per-field profitability; closes crop cycles on harvest.
- **Offline Queue & Sync (`offlineQueue.ts` + `POST /api/v1/sync/batch`):** Queues mutations in IndexedDB, enforces RBAC and business-rule parity on sync, and retains failed items on partial sync errors.

## Application Screenshots

Captured from the live PostgreSQL 16 + FastAPI + React 19 stack during Chromium E2E execution (`frontend/e2e-verify.mjs`):

| Desktop Operations & Profitability View | Mobile Responsive Layout (`375x812`) |
|---|---|
| ![FarmOS Desktop Dashboard](./docs/assets/screenshots/dashboard.png) | ![FarmOS Mobile Dashboard](./docs/assets/screenshots/mobile-dashboard.png) |

| Screenshot | What It Demonstrates | Verification Scenario |
|---|---|---|
| [`dashboard.png`](./docs/assets/screenshots/dashboard.png) | Signed in as `manager@farmos.org`, added field polygon, persisted in PostgreSQL, queued & synced offline task, viewed field profitability | `frontend/e2e-verify.mjs` |
| [`mobile-dashboard.png`](./docs/assets/screenshots/mobile-dashboard.png) | Mobile single-column layout with scrollable card tables and zero horizontal overflow | `frontend/e2e-verify.mjs` |

## Technology Stack

- **Backend:** Python 3.14, FastAPI, Uvicorn, SQLAlchemy 2.0 (asyncpg / psycopg2), Alembic, Shapely, Pydantic v2, PyJWT, pwdlib (Argon2)
- **Async / Caching:** Redis (`redis.asyncio` with graceful fallback), Celery (`celery_app.py`)
- **Frontend:** React 19, TypeScript 5.7, Vite 6, `idb` (IndexedDB), Vitest 3.2
- **Unused Manifest Deps:** `geoalchemy2` (backend) and `leaflet` (frontend) are declared in manifests but not used at runtime.

## System Architecture

```mermaid
flowchart LR
  UI["React 19 SPA (frontend/src/)"] -->|Bearer JWT + REST| API["FastAPI API (backend/app/)"]
  UI <-->|Offline Queue| IDB["IndexedDB (offlineQueue.ts)"]
  API --> DB["PostgreSQL 16 (SQLAlchemy Async)"]
  API -.->|Optional Cache| RED["Redis (redis_client.py)"]
  API --> GEO["Shapely Geometry (geo_service.py)"]
```

## Database & API Overview

- **Tables (`0001_initial_schema.py`):** `users`, `farms`, `fields`, `crop_cycles`, `inputs`, `input_usages`, `worker_tasks`, `expenses`, `harvest_records`, `sync_queue_logs`.
- **Endpoints (`/api/v1`):** `GET /health`, `POST /auth/register`, `POST /auth/login`, `GET /auth/me`, `GET/POST /farms`, `GET/POST /fields`, `GET/POST /crop-cycles`, `PATCH /crop-cycles/{id}/stage`, `GET/POST /inputs`, `POST /inputs/usage`, `GET/POST /tasks`, `PATCH /tasks/{id}`, `GET/POST /expenses`, `GET/POST /harvests`, `GET /farms/{id}/performance`, `POST /sync/batch`.

## Authentication & Security

- Argon2 password hashing and HS256 JWTs; `user.is_active` enforced on login and token validation.
- Public `/auth/register` restricts roles to `manager|agronomist|worker` (default `worker`, blocking `owner` self-registration).
- `verify_farm_access` isolates `owner`/`manager` access to farms they own; `/sync/batch` enforces `owner`/`manager` + farm ownership on synced `expense` mutations.
- Production `Settings` validator rejects the default dev `SECRET_KEY`; `_rate_buckets` map is bounded to prevent unbounded memory growth.

## Project Structure

```text
farmos/
├── backend/
│   ├── alembic/              # 0001_initial_schema.py
│   ├── app/
│   │   ├── api/              # dependencies.py & v1/endpoints/{auth,fields,operations,finance,health}.py
│   │   ├── core/             # config.py, database.py, logging.py, redis_client.py, security.py
│   │   ├── db/               # seed.py & seed_data.py
│   │   ├── models/ & schemas/
│   │   ├── services/         # analytics_service.py, geo_service.py, operations_service.py, sync_service.py
│   │   └── tasks/            # celery_app.py & farm_tasks.py
│   └── tests/                # 4 pytest suites (8 tests)
├── frontend/
│   ├── src/                  # App.tsx, components/, lib/{api,offlineQueue}.ts, styles.css
│   └── e2e-verify.mjs
├── docs/                     # Audit reports & screenshots
└── scripts/check_line_limit.sh
```

## Local Setup, Running & Testing

```bash
# 1. Backend
python3 -m venv .venv && .venv/bin/pip install -r backend/requirements-dev.txt
cd backend && ../.venv/bin/python3 -m app.db.seed
../.venv/bin/python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8101

# 2. Frontend
cd frontend && npm ci && npm test && npm run build && npm run dev
```

## Verified Test Results

- `ruff check .`: **0 errors**
- `pytest -v`: **8/8 passed** (health, auth/RBAC, farm ownership isolation & sync RBAC, polygon geo & crop cycles, inventory/labour/KPIs, offline sync idempotency)
- `cd frontend && npm test && npm run build`: **4/4 Vitest passed**, clean Vite build (`253.34 kB` JS)
- `node frontend/e2e-verify.mjs`: **Passed** against PostgreSQL 16 (seed login, field polygon creation & reload persistence, all 4 tabs, IndexedDB offline queue & sync, mobile/tablet overflow check, 0 console/page errors)
- `bash scripts/check_line_limit.sh`: **Passed** (`<= 200` lines/file)

## Known Limitations & Roadmap

- **Limitations:** `Field.boundary_geojson` uses JSON + Shapely rather than PostGIS `Geometry` queries; UI uses SVG map instead of Leaflet; Celery tasks (`farm_tasks.py`) are not dispatched by API endpoints; Redis KPI cache is bypassed via `?refresh=true` in `fetchWorkspaceData`.
- **Roadmap:** Wire PostGIS spatial queries, Leaflet parcel editor, cache invalidation on writes, and farm-membership scoping for `agronomist`/`worker` roles.

## Documentation Index

- [Audit Report](./docs/AUDIT_REPORT.md)
- [Feature Verification Matrix](./docs/FEATURE_VERIFICATION_MATRIX.md)
- [Defect Register](./docs/DEFECT_REGISTER.md)
- [E2E Test Report](./docs/E2E_TEST_REPORT.md)
- [Security Audit](./docs/SECURITY_AUDIT.md)
- [Final Quality Report](./docs/FINAL_QUALITY_REPORT.md)

## Contributing

Branch from `dev`, keep all files under 200 lines (`bash scripts/check_line_limit.sh`), and ensure `ruff`, `pytest`, `vitest`, and `vite build` pass.

## License

Copyright 2026 Jimit Chavda. Licensed under the [Apache License, Version 2.0](LICENSE).
