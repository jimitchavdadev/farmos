# Security and Reliability — FarmOS: Agricultural Operations Platform (A01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Input Validation & Data Protection
- Server-side validation enforces required fields and numeric/domain bounds on write endpoints.
- Parameterized SQL / ORM queries prevent SQL injection.
- Environment configuration is separated into `.env` (gitignored) and `.env.example`.

## 2. Environment Variables Referenced
- `APP_ENV`
- `LOG_LEVEL`
- `SECRET_KEY`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `DATABASE_URL`
- `SYNC_DATABASE_URL`
- `REDIS_URL`
- `CELERY_BROKER_URL`
- `CELERY_RESULT_BACKEND`
- `CORS_ORIGINS`
- `VITE_API_BASE_URL`
- `POSTGRES_PORT`
- `REDIS_PORT`
- `API_PORT`
- `WEB_PORT`

## 3. Reliability & Known Limitations
- Local development uses containerized databases via `docker-compose.yml` and `docker-compose.host.yml`.
- Production hardening (TLS termination, secret vault integration, external SSO) is `PLANNED` unless explicitly configured in the project's auth module.
