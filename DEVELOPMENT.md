# FarmOS — Local Development Guide

## Prerequisites
- Python 3.12+ (verified on Python 3.14.10)
- Node.js 20+ and npm (verified on Node v26.15.0)
- Optional: Docker & Docker Compose for PostGIS + Redis containers

## Backend Setup
```bash
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements-dev.txt
cp .env.example .env
```

Run migrations (PostgreSQL) or seed directly (SQLite/PostgreSQL):
```bash
cd backend
DATABASE_URL="sqlite+aiosqlite:///./farmos.db" ../.venv/bin/python3 -m app.db.seed
DATABASE_URL="sqlite+aiosqlite:///./farmos.db" ../.venv/bin/uvicorn app.main:app --reload --port 8101
```

## Frontend Setup
```bash
cd frontend
npm install
npm run dev   # http://localhost:5101
```

## Code Quality Checks
```bash
cd backend && ../.venv/bin/ruff check .
cd backend && ../.venv/bin/python3 -m pytest --cov=app --cov-report=term-missing
cd frontend && npm test && npm run build
./scripts/check_line_limit.sh
```
