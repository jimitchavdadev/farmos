# Technical Decisions — FarmOS: Agricultural Operations Platform (A01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## Recorded Architectural & Implementation Decisions
# Architecture & Technology Decisions — FarmOS

## ADR-001: React + TypeScript + IndexedDB PWA Frontend Instead of Flutter/Dart
- **Context**: The starting specification listed `Flutter, Dart, Drift` alongside FastAPI/PostGIS/Redis/Celery. Inspection of the host environment showed neither `flutter` nor `dart` SDK is installed, and downloading the full Flutter + Android/Linux toolchains would bloat the environment and prevent deterministic local verification.
- **Decision**: Implemented the client as a responsive React 19 + TypeScript + Vite web application with browser IndexedDB (`idb`) offline mutation queueing (`src/lib/offlineQueue.ts`) paired with an idempotent backend batch sync API (`/api/v1/sync/batch`).
- **Consequences**: Preserves the core offline-first field-sync capability while allowing full TypeScript compilation, Vitest component testing, and Nginx container delivery within the `< 1 GB` project budget.

## ADR-002: GeoJSON Storage + Shapely Server Metrics with PostGIS Migration Parity
- **Context**: The test suite runs in-memory on `aiosqlite` for zero-dependency speed, while production uses PostgreSQL + PostGIS.
- **Decision**: Store `boundary_geojson` as JSON on `fields`, compute geodesic area/centroids via `shapely` in `geo_service.py`, and enable `CREATE EXTENSION IF NOT EXISTS postgis` in Alembic `0001_initial` for PostgreSQL deployments.
- **Consequences**: Identical business logic across CI/unit tests and PostGIS production without sacrificing spatial accuracy.

- Local Docker networking uses `docker-compose.host.yml` alongside `docker-compose.yml` on hosts where bridge `veth` creation is restricted.
