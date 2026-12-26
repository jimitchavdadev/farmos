# End-to-End Test Report — FarmOS

- **Ruff (`ruff check .`)**: **PASS** (0 errors)
- **Pytest (`pytest -v`)**: **PASS** (8/8 tests across `test_auth_and_farms.py`, `test_fields_and_cycles.py`, `test_operations_and_finance.py`, `test_sync_and_geo.py`)
- **Vitest (`npm test`)**: **PASS** (4/4 tests in `src/test/App.test.tsx`)
- **Frontend Build (`tsc -b && vite build`)**: **PASS**
- **Live PostgreSQL + Chromium E2E (`frontend/e2e-verify.mjs`)**: **PASS**
  - Seeded PostgreSQL 16 (`farmos_audit`) via `python3 -m app.db.seed`.
  - Signed in as `manager@farmos.org`, added `East Audit Parcel` polygon field, reloaded page to verify PostgreSQL persistence.
  - Switched through all 4 tabs (`Fields & Map`, `Crop Calendar`, `Inputs & Tasks`, `Finance & Harvests`), queued an offline task completion in IndexedDB, synced via `/api/v1/sync/batch`, verified zero overflow at `768x1024` and `375x812`, zero console/page errors, and captured `test-results/farmos-desktop.png` & `farmos-mobile.png`.
