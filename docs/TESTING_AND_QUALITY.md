# Testing and Quality — FarmOS: Agricultural Operations Platform (A01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Test Files Detected
- `backend/tests/conftest.py`
- `backend/tests/test_auth_and_farms.py`
- `backend/tests/test_fields_and_cycles.py`
- `backend/tests/test_operations_and_finance.py`
- `backend/tests/test_sync_and_geo.py`
- `frontend/src/test/App.test.tsx`

## 2. Verified Test Execution Results
# FarmOS — Testing Strategy & Verification Evidence

## Test Layers
1. **Backend Unit & API Integration (`pytest` + `httpx.AsyncClient` + `aiosqlite`)**:
   - Auth registration, duplicate email `409`, wrong password `401`, RBAC `403`, unauthenticated `401`.
   - GeoJSON polygon area/centroid calculation and invalid geometry `422` rejection.
   - Crop cycle date validation (`422`) and stage transition (`flowering`).
   - Transactional input usage, stock overdraw `409`, task completion labour expense posting, harvest recording, and farm KPI aggregation.
   - Idempotent offline `/api/v1/sync/batch` deduplication across `expense`, `task_status`, and `harvest` mutations.
2. **Frontend Component Tests (`vitest` + `@testing-library/react` + `jsdom`)**:
   - `AuthPanel` demo fill and form rendering.
   - `FieldMapPanel` SVG polygon rendering and hectare display.
   - `CropCalendarPanel` & `InventoryTasksPanel` low-stock badge and offline queue mode.
   - `FinanceHarvestPanel` field profitability breakdown table.
3. **Live API Smoke Verification**:
   - Seeded `smoke_farmos.db`, launched `uvicorn`, verified `GET /api/v1/health` (`200 OK`), authenticated `POST /api/v1/auth/login`, and verified `GET /api/v1/farms/1/performance` (`66.26 ha`, `$29,646.0` gross margin).

## Observed Results
- Backend pytest: **7 passed in 5.64s**, **92% coverage** (`791` statements, `63` missed).
- Backend ruff lint: **0 errors**.
- Frontend vitest: **4 passed in 1.59s**.
- Frontend build: `tsc -b && vite build` succeeded (`dist/assets/index-*.js 252.22 kB`).
- Line-limit check: `./scripts/check_line_limit.sh` passed with **0 violations**.

## Known Limitations
- Containerized `docker compose up` could not create bridge veth interfaces on this host kernel (`operation not supported`), so PostGIS/Celery container runtime execution was not verified on this host; `docker compose config -q` validated cleanly and SQLAlchemy/Alembic SQLite+PostGIS parity was maintained.

