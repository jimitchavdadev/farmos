# FarmOS — Database Schema & Data Model

## Entities & Relationships
- `users` (1) -> (N) `farms` (`owner_id`)
- `farms` (1) -> (N) `fields`, `inputs`, `expenses`
- `fields` (1) -> (N) `crop_cycles`, `worker_tasks`, `harvest_records`
- `crop_cycles` (1) -> (N) `input_usages`, `harvest_records`
- `inputs` (1) -> (N) `input_usages`
- `sync_queue_logs`: standalone idempotency registry keyed by unique `client_mutation_id`.

## Key Columns & Constraints
- `users.email`: unique, indexed (`String(255)`).
- `fields.boundary_geojson`: JSON GeoJSON Polygon (`area_ha`, `centroid_lat`, `centroid_lng` computed server-side).
- `inputs.quantity_on_hand` / `reorder_threshold`: floats; negative deduction prevented in `operations_service.py` (`409 Conflict`).
- `sync_queue_logs.client_mutation_id`: unique index ensuring at-most-once execution per offline mutation.

## Migrations & Seed Data
- Initial migration: `backend/alembic/versions/0001_initial_schema.py` (enables `postgis` extension on PostgreSQL).
- Local demonstration seed: `backend/app/db/seed.py` (clearly marked demo accounts `manager@farmos.org` and `worker@farmos.org`, 3 fields, 3 cycles, 4 inputs, 3 tasks, 3 expenses, 1 harvest).
