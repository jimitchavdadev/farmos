# Defect Register — FarmOS

| ID | Severity | Affected Feature | Description & Root Cause | Fix Applied | Verification | Status |
|---|---|---|---|---|---|---|
| FO-001 | P0 | Multi-Tenant Auth (IDOR) | Endpoints never checked `farm.owner_id == current_user.id`; `GET /farms` returned all farms. | Added `verify_farm_access` and scoped `GET /farms` for `owner`/`manager`. | `test_auth_and_farms.py` | Fixed |
| FO-002 | P0 | Offline Sync Data Loss | `App.tsx` called `clearMutations` for all queued IDs even when `res.errors` had failures. | Filtered `succeededIds` excluding failed `client_mutation_id`s and surfaced `role="alert"`. | Code review + `tsc` + E2E | Fixed |
| FO-003 | P1 | Offline Sync RBAC & Parity | `/sync/batch` bypassed `expense` RBAC and skipped labour expenses & cycle completion. | Enforced `owner`/`manager` + farm ownership on synced expenses, added labour/cycle parity, added `db.flush()`. | `test_auth_and_farms.py`, `test_sync_and_geo.py` | Fixed |
| FO-004 | P1 | Public Role Escalation & Login | `/auth/register` allowed `"owner"` self-registration; `/auth/login` ignored `is_active`. | Restricted self-reg to `manager\|agronomist\|worker` (default `worker`); checked `is_active`. | `test_auth_and_farms.py` | Fixed |
| FO-005 | P1 | Validation & Geo 500 | Non-numeric GeoJSON raised unhandled `500`; `/harvests` skipped `cycle.field_id == field.id`. | Caught `shape()` errors as `ValueError` (`422`); added `400` cycle-field check. | `pytest` | Fixed |
| FO-006 | P2 | Frontend Errors & Mobile UI | Missing `try/catch` in panels; `.card` lacked `min-width: 0; overflow-x: auto` causing mobile overflow; misleading `"PostGIS"` label. | Added `try/catch` + `[role="alert"]`, fixed `.card` CSS, updated label to `(GeoJSON)`. | `e2e-verify.mjs` (desktop + mobile) | Fixed |
