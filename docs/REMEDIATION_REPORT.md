# Remediation Report — FarmOS

1. Added `verify_farm_access` in `dependencies.py` and wired ownership checks into `auth.py`, `fields.py`, `operations.py`, `finance.py`, and `sync_service.py`.
2. Restricted `UserCreate.role` in `schemas/auth.py`, checked `user.is_active` in `login()`, added production `secret_key` validator in `config.py`, and bounded `_rate_buckets` in `main.py`.
3. Fixed `compute_polygon_metrics` error handling (`geo_service.py`), `/harvests` cycle-field validation (`finance.py`), and `sync_service.py` business-rule parity + per-mutation `flush()`.
4. Fixed IndexedDB partial-sync data loss (`App.tsx`), added `try/catch` error handling across `App.tsx`, `CropCalendarPanel.tsx`, `InventoryTasksPanel.tsx`, `FinanceHarvestPanel.tsx`, fixed mobile `.card` overflow (`styles.css`), and added `test_farm_ownership_isolation_and_sync_rbac` + `e2e-verify.mjs`.
