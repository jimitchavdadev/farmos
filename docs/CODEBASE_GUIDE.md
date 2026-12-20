# Codebase Guide — FarmOS: Agricultural Operations Platform (A01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Directory & File Inventory
Total tracked source/config files (excluding `node_modules`, `.next`, `.git`, build caches): **110**

```text
.dockerignore
.env.example
.gitignore
API.md
CHANGELOG.md
DATABASE.md
DECISIONS.md
DEPLOYMENT.md
DEVELOPMENT.md
PROJECT_STATUS.md
README.md
ROADMAP.md
SYSTEM_DESIGN.md
TESTING.md
docker-compose.yml
backend/.coverage
backend/Dockerfile
backend/alembic.ini
backend/pyproject.toml
backend/requirements-dev.txt
backend/requirements.txt
backend/.ruff_cache/.gitignore
backend/.ruff_cache/CACHEDIR.TAG
backend/.ruff_cache/0.17.8/10312992612066644795
backend/.ruff_cache/0.17.8/10974760743289202365
backend/.ruff_cache/0.17.8/1108402893704494835
backend/.ruff_cache/0.17.8/11607406927714804434
backend/.ruff_cache/0.17.8/1182440872784718883
backend/.ruff_cache/0.17.8/123688023676245513
backend/.ruff_cache/0.17.8/12691161291265840506
backend/.ruff_cache/0.17.8/12788716380784118999
backend/.ruff_cache/0.17.8/12796858766503164126
backend/.ruff_cache/0.17.8/13103293975325693571
backend/.ruff_cache/0.17.8/14328110278211332772
backend/.ruff_cache/0.17.8/14452413916539489521
backend/.ruff_cache/0.17.8/1502800906803975329
backend/.ruff_cache/0.17.8/15073492852584998442
backend/.ruff_cache/0.17.8/15579441565892711940
backend/.ruff_cache/0.17.8/2487094189733966185
backend/.ruff_cache/0.17.8/3331276274577603916
backend/.ruff_cache/0.17.8/3361941565479630407
backend/.ruff_cache/0.17.8/3396813332506383580
backend/.ruff_cache/0.17.8/3572785784431379706
backend/.ruff_cache/0.17.8/3719316990620654331
backend/.ruff_cache/0.17.8/400493854023008082
backend/.ruff_cache/0.17.8/6355630053085792203
backend/.ruff_cache/0.17.8/669304172076065023
backend/.ruff_cache/0.17.8/8931596147377675510
backend/.ruff_cache/0.17.8/9767689807122689403
backend/alembic/env.py
backend/alembic/script.py.mako
backend/alembic/versions/0001_initial_schema.py
backend/app/main.py
backend/app/api/dependencies.py
backend/app/api/v1/router.py
backend/app/api/v1/endpoints/auth.py
backend/app/api/v1/endpoints/fields.py
backend/app/api/v1/endpoints/finance.py
backend/app/api/v1/endpoints/health.py
backend/app/api/v1/endpoints/operations.py
backend/app/core/config.py
backend/app/core/database.py
backend/app/core/logging.py
backend/app/core/redis_client.py
backend/app/core/security.py
backend/app/db/seed.py
backend/app/db/seed_data.py
backend/app/models/__init__.py
backend/app/models/field.py
backend/app/models/finance.py
backend/app/models/operations.py
backend/app/models/user.py
backend/app/schemas/auth.py
backend/app/schemas/field.py
backend/app/schemas/finance.py
backend/app/schemas/operations.py
backend/app/services/analytics_service.py
backend/app/services/geo_service.py
backend/app/services/operations_service.py
backend/app/services/sync_service.py
... (30 more files)
```

## 2. Entry Points & Key Files
- **Frontend entry/pages:**
- `frontend/src/App.tsx`
- **Test suites:**
- `backend/tests/conftest.py`
- `backend/tests/test_auth_and_farms.py`
- `backend/tests/test_fields_and_cycles.py`
- `backend/tests/test_operations_and_finance.py`
- `backend/tests/test_sync_and_geo.py`
- `frontend/src/test/App.test.tsx`

## 3. Dependency Management
- **Backend packages:** PyJWT, alembic, asyncpg, celery, email-validator, fastapi, geoalchemy2, psycopg2-binary, pwdlib[argon2], pydantic, pydantic-settings, python-multipart, redis, shapely, sqlalchemy[asyncio], uvicorn[standard]
- **Frontend packages:** @testing-library/jest-dom, @testing-library/react, @types/leaflet, @types/react, @types/react-dom, @vitejs/plugin-react, idb, jsdom, leaflet, lucide-react, react, react-dom, typescript, vite, vitest
