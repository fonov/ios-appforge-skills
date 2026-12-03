#!/usr/bin/env bash
set -euo pipefail

ROOT="${1:-.}"

if [ ! -d "$ROOT" ]; then
  echo "Design lint root does not exist: $ROOT"
  exit 1
fi

status=0

if [ -f "$ROOT/scripts/appforge.py" ] && [ -f "$ROOT/docs/app_blueprint_contract.yaml" ]; then
  if ! python3 "$ROOT/scripts/appforge.py" lint static --app "$ROOT" --strict; then
    status=1
  fi
elif rg -n --glob '*.swift' --glob '!**/DesignSystem/Sources/**' \
  -e 'Color\(red:|Color\(hex:|foreground(Color|Style)\(\.(blue|red|green|orange|purple)|background\(\.(blue|red|green|orange|purple)' "$ROOT"; then
  status=1
fi

while IFS= read -r file; do
  line_count="$(wc -l < "$file" | tr -d ' ')"
  if [ "$line_count" -gt 700 ]; then
    echo "$file:$line_count: Swift source file exceeds AppForge 700-line split threshold"
    status=1
  fi
done < <(find "$ROOT" -path '*/.build' -prune -o -path '*/Derived' -prune -o -name '*.swift' -type f -print)

if [ "$status" -ne 0 ]; then
  echo "DESIGN_LINT_FAILED"
  echo "Align implementation with the approved schema v5 design contract, selected direction, and semantic tokens."
  exit 1
fi

echo "DESIGN_LINT_PASS"
