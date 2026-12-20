# API and Integrations — FarmOS: Agricultural Operations Platform (A01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. API Architecture
JSON-over-HTTP REST API serving the frontend application and automated test clients.

## 2. Detected Endpoints
- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`
- `GET /farms`
- `POST /farms`
- `GET /fields`
- `POST /fields`
- `GET /crop-cycles`
- `POST /crop-cycles`
- `PATCH /crop-cycles/{cycle_id}/stage`
- `GET /expenses`
- `POST /expenses`
- `GET /harvests`
- `POST /harvests`
- `GET /farms/{farm_id}/performance`
- `POST /sync/batch`
- `GET /health`
- `GET /inputs`
- `POST /inputs`
- `POST /inputs/usage`
- `GET /tasks`
- `POST /tasks`
- `PATCH /tasks/{task_id}`

## 3. Validation & Error Responses
- Malformed JSON or missing required parameters return `400 Bad Request` or `422 Unprocessable Entity`.
- Missing resources return `404 Not Found`.
