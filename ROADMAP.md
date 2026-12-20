# FarmOS — Roadmap

## Phase 1–3: Foundation & Core Domain (Delivered)
- [x] Auth, RBAC, and Farm multi-tenancy models
- [x] GeoJSON field boundary validation & area calculation
- [x] Crop cycle scheduling & stage transitions

## Phase 4–6: Operations, Accounting & Offline Sync (Delivered)
- [x] Input stock management with atomic deduction + expense ledger entry
- [x] Worker task assignment & completion-driven labour costing
- [x] Harvest grading & moisture tracking
- [x] Idempotent `/api/v1/sync/batch` + browser IndexedDB offline queue

## Phase 7–10: QA, Documentation & Delivery (Delivered)
- [x] Pytest async API/integration test suite (92% coverage)
- [x] Vitest + React Testing Library UI component suite
- [x] Dockerfiles, Compose stack, and complete project documentation
- [ ] Post-delivery: Interactive Leaflet tile editing & live PostGIS spatial overlap warnings
