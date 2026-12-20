# Business Logic and Workflows — FarmOS: Agricultural Operations Platform (A01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Core Domain Workflows
```mermaid
sequenceDiagram
    participant U as User
    participant FE as Frontend
    participant API as Backend API
    participant DB as Database
    U->>FE: Submit domain action / query
    FE->>API: HTTP Request (JSON)
    API->>API: Validate & compute domain rules
    API->>DB: Persist / Query state
    DB-->>API: Rows / Result
    API-->>FE: JSON Response
    FE-->>U: Updated UI state
```

## 2. Implemented Feature Summary
# FarmOS — Project Status

## Current Phase & Milestone
- **Phase**: Phase 10 — Final Verification & Git Delivery (Completed)
- **Active Branch**: `dev` merged into `main`

## Completed Functionality
- JWT authentication + Argon2 password hashing + RBAC (`owner`, `manager`, `agronomist`, `worker`)
- Farm & GeoJSON Polygon field registration with Shapely area/centroid calculation
- Crop cycle scheduling and phenological stage progression (`planned` -> `harvested`)
- Transactional input inventory deduction & automatic expense posting
- Worker task lifecycle with idempotent labour expense generation on completion
- Harvest recording & farm/field performance KPI calculation (`cost_per_ha`, `yield_per_ha`, `gross_margin`)
- Celery background tasks (`refresh_farm_kpis_task`, `scan_low_stock_alerts_task`) & Redis caching with graceful fallback
- React + TypeScript UI with SVG field map, crop calendar, inventory/tasks, finance/harvests, and IndexedDB offline mutation queue
- Seed script (`backend/app/db/seed.py`) with 3 fields (`66.26 ha`), 3 crop cycles, 4 inputs, 3 tasks, 3 expenses, and 1 harvest

## Verified Tests & Checks
- `backend`: `pytest --cov=app` -> 7/7 tests passed, 92% line coverage
- `backend`: `ruff check .` -> 0 errors
- `frontend`: `vitest run` -> 4/4 component tests passed
- `frontend`: `tsc -b && vite build` -> clean production bundle (`252.22 kB` JS)
- `live API smoke test`: seeded DB, logged in as `manager@farmos.org`, verified `/api/v1/health` and `/api/v1/farms/1/performance`
- `line limit`: `scripts/check_line_limit.sh` -> 0 violations (all source/config files <= 200 lines)

## Blockers & Environment Notes
- `docker compose config -q` validated successfully, but `docker compose up -d --build` on this host kernel failed during container network setup (`failed to add the host veth pair interfaces: operation not supported` on bridge network). Live stack verification ran directly via `uvicorn` + `sqlite+aiosqlite` + `vitest` + `vite build`.

## Next Exact Action
- Deploy on a container host with kernel `veth` bridge support enabled (see [DEPLOYMENT.md](DEPLOYMENT.md)) to exercise PostGIS + Redis + Celery containers end-to-end.

