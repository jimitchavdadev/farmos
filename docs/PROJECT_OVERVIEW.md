# Project Overview — FarmOS: Agricultural Operations Platform (A01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Purpose & Problem Statement
- **Project ID:** `A01`
- **Category:** 5. Agriculture & Food Systems
- **Directory:** `A/farmos`
- **Execution Notes:** Recovered & verified: FastAPI+PostGIS+Celery+React, tsc+vite build passed, origin/main pushed, 416M (<1GB)

FarmOS: Agricultural Operations Platform is a self-contained software system built to solve domain operational, analytical, and workflow coordination challenges in **5. Agriculture & Food Systems**.

## 2. Core Value Proposition & Main Features
Observed implemented stack and capabilities:
- **Backend dependencies:** PyJWT, alembic, asyncpg, celery, email-validator, fastapi, geoalchemy2, psycopg2-binary, pwdlib[argon2], pydantic
- **Frontend dependencies:** @testing-library/jest-dom, @testing-library/react, @types/leaflet, @types/react, @types/react-dom, @vitejs/plugin-react, idb, jsdom, leaflet, lucide-react
- **Infrastructure containers:** postgis/postgis:16-3.4-alpine, redis:7-alpine
- **API Endpoints detected:** 23
- **Data Entities / Tables detected:** 10

## 3. Target Users & Roles
- **Operators / Analysts:** Inspect domain telemetry, records, and operational metrics via the web/mobile UI.
- **Coordinators / Administrators:** Submit records, trigger domain workflows, and verify approvals or reconciliations.

## 4. Current Development Status
- Tracker Status: `COMPLETED` (Last verified: 2026-12-20)
- Summary from `PROJECT_STATUS.md` / `EXECUTION_TRACKER.md`: Recovered & verified: FastAPI+PostGIS+Celery+React, tsc+vite build passed, origin/main pushed, 416M (<1GB)
