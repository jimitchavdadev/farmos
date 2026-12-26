# Security Audit — FarmOS

- **Verified Controls**:
  - Argon2 password hashing (`pwdlib`), HS256 JWTs, `user.is_active` check on login and token validation.
  - Farm ownership checks (`verify_farm_access`) on `/farms/{id}/performance`, `/fields`, `/inputs`, `/expenses`, and scoped `GET /farms`.
  - `/sync/batch` enforces `owner`/`manager` + farm ownership on synced `expense` mutations.
  - Production `SECRET_KEY` validator rejects default dev key; bounded `_rate_buckets` map prevents unbounded memory growth.
- **Unresolved Risks**:
  - JWT stored in `localStorage`; `GET /fields`, `/crop-cycles`, `/inputs`, `/tasks`, `/expenses`, `/harvests` remain unscoped when called without `farm_id` for `agronomist`/`worker` roles.
  - `geoalchemy2` and `leaflet` remain unused dependencies in manifests.
