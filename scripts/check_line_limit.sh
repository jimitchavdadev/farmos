#!/usr/bin/env bash
set -euo pipefail

MAX_LINES=200
violations=0

while IFS= read -r -d '' file; do
  lines=$(wc -l < "$file")
  if [ "$lines" -gt "$MAX_LINES" ]; then
    echo "VIOLATION: $file has $lines lines (limit: $MAX_LINES)"
    violations=$((violations + 1))
  fi
done < <(find . \
  -path './.git' -prune -o \
  -path './.venv' -prune -o \
  -path '*/node_modules' -prune -o \
  -path '*/dist' -prune -o \
  -path '*/__pycache__' -prune -o \
  -path './cov_annotate' -prune -o \
  -type f \( -name '*.py' -o -name '*.ts' -o -name '*.tsx' -o -name '*.js' -o -name '*.jsx' \
    -o -name '*.vue' -o -name '*.svelte' -o -name '*.go' -o -name '*.css' -o -name '*.html' \
    -o -name '*.sql' -o -name '*.sh' -o -name '*.yml' -o -name '*.yaml' \) \
  -print0)

if [ "$violations" -gt 0 ]; then
  echo "Total violations: $violations"
  exit 1
fi

echo "Line-limit check passed: all source/config files are <= $MAX_LINES lines."
