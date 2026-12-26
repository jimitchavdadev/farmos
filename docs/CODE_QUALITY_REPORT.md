# Code Quality Report — FarmOS

- `scripts/check_line_limit.sh`: Passed (all source/config files `<= 200` lines).
- `ruff check .`: Passed (0 errors).
- `tsc -b && vite build`: Passed cleanly.
- `pytest` (8/8) and `vitest` (4/4) pass without warnings or skipped assertions.
