# Changelog — FarmOS

## [1.0.0] - 2026-12-20
### Added
- FastAPI async backend with JWT/Argon2 auth, RBAC, GeoJSON polygon metrics, crop cycles, input inventory, worker tasks, expenses, harvests, KPI analytics, and idempotent offline batch sync.
- Alembic initial PostGIS migration (`0001_initial`) and deterministic demo seed (`seed.py`).
- Celery background tasks for KPI refresh and low-stock alert scanning.
- React 19 + TypeScript + Vite frontend with SVG parcel map, crop calendar, inventory/task controls, profitability breakdown, and IndexedDB offline mutation queue.
- Dockerfiles, Docker Compose stack, line-limit enforcement script, and full documentation suite.
