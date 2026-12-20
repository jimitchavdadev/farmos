# Database and Data Model — FarmOS: Agricultural Operations Platform (A01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Database Technology
- Infrastructure images: postgis/postgis:16-3.4-alpine, redis:7-alpine

## 2. Detected Entities / Tables
- `fields`
- `crop_cycles`
- `expenses`
- `harvest_records`
- `sync_queue_logs`
- `inputs`
- `input_usages`
- `worker_tasks`
- `users`
- `farms`

## 3. Entity Relationship Diagram
```mermaid
erDiagram
    fields {
        int id PK
    }
    crop_cycles {
        int id PK
    }
    expenses {
        int id PK
    }
    harvest_records {
        int id PK
    }
    sync_queue_logs {
        int id PK
    }
    inputs {
        int id PK
    }
    input_usages {
        int id PK
    }
    worker_tasks {
        int id PK
    }
    users {
        int id PK
    }
    farms {
        int id PK
    }
```

## 4. Migrations & Seed Data
- Schema creation and seed data are executed during service startup or via project migration commands documented in `DEVELOPMENT_AND_SETUP.md`.
