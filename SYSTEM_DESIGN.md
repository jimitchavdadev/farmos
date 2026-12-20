# FarmOS — System Design

## Architecture Overview
FarmOS follows a modular three-tier architecture:
1. **Presentation Layer (`frontend/`)**: React 19 + TypeScript SPA using IndexedDB (`idb`) for offline mutation buffering and REST JSON over HTTPS/HTTP to FastAPI.
2. **Application & Worker Layer (`backend/`)**:
   - **FastAPI API (`app/api/v1/`)**: Async route handlers separated into `auth`, `fields`, `operations`, `finance`, and `health`.
   - **Service Layer (`app/services/`)**: Encapsulates geodesic area computation (`geo_service.py`), transactional stock/labour accounting (`operations_service.py`), KPI aggregation (`analytics_service.py`), and idempotent sync (`sync_service.py`).
   - **Celery Worker (`app/tasks/`)**: Asynchronous KPI refresh and low-stock alert scanning backed by Redis.
3. **Data Layer**: PostgreSQL 16 + PostGIS 3.4 for relational + spatial data; Redis 7 for KPI caching and Celery broker/backend.

## Key Data Flows
- **Input Usage**: `POST /api/v1/inputs/usage` validates farm match and stock sufficiency -> decrements `inputs.quantity_on_hand` -> creates `input_usages` row -> creates `expenses(category='input')` in one atomic transaction.
- **Task Completion**: `PATCH /api/v1/tasks/{id}` transitions status to `completed` -> computes `actual_hours * hourly_rate` -> inserts `expenses(category='labour', source_ref='task:{id}')` if not already posted.
- **Offline Sync**: Client buffers mutations in IndexedDB -> `POST /api/v1/sync/batch` checks `sync_queue_logs.client_mutation_id` -> applies new mutations and skips duplicates cleanly.
