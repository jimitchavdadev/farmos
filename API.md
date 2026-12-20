# FarmOS — REST API Reference

Base URL: `/api/v1`

## Authentication
Bearer JWT (`Authorization: Bearer <token>`), obtained via `POST /api/v1/auth/login` (`OAuth2PasswordRequestForm`: `username`, `password`).

## Endpoints
| Method | Path | Auth / Role | Purpose |
|---|---|---|---|
| GET | `/health` | Public | Database & Redis connectivity status |
| POST | `/auth/register` | Public | Register user (`owner`, `manager`, `agronomist`, `worker`) |
| POST | `/auth/login` | Public | Issue JWT access token |
| GET | `/auth/me` | Authenticated | Current user profile |
| GET / POST | `/farms` | Auth / `owner,manager` | List or create farms |
| GET / POST | `/fields` | Auth / `owner,manager,agronomist` | List or create GeoJSON Polygon fields |
| GET / POST | `/crop-cycles` | Auth / `owner,manager,agronomist` | List or schedule crop cycles |
| PATCH | `/crop-cycles/{id}/stage` | `owner,manager,agronomist` | Update phenological stage |
| GET / POST | `/inputs` | Auth / `owner,manager,agronomist` | Manage agricultural inputs |
| POST | `/inputs/usage` | Auth | Apply input & record `input` expense |
| GET / POST | `/tasks` | Auth / `owner,manager,agronomist` | List or assign worker tasks |
| PATCH | `/tasks/{id}` | Auth | Update task status & post labour cost |
| GET / POST | `/expenses` | Auth / `owner,manager` | List or add manual expenses |
| GET / POST | `/harvests` | Auth | Record harvest & close crop cycle |
| GET | `/farms/{id}/performance` | Auth | Farm & field-level financial/yield KPIs |
| POST | `/sync/batch` | Auth | Idempotent offline mutation batch sync |

## Error Conventions
- `401 Unauthorized`: missing or invalid JWT
- `403 Forbidden`: insufficient role permissions
- `404 Not Found`: resource missing
- `409 Conflict`: duplicate email or insufficient input stock
- `422 Unprocessable Entity`: Pydantic schema or polygon validation failure
