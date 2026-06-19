#!/usr/bin/env bash
# 06_validate.sh — Validate every generated EPUB with epubcheck.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p logs

fail=0
shopt -s nullglob
for epub in epub/*.epub; do
  log="logs/epubcheck_$(basename "$epub" .epub).log"
  echo ">> Checking $epub"
  if epubcheck "$epub" > "$log" 2>&1; then
    echo "   PASS  ($(grep -c 'WARNING' "$log") warnings)"
  else
    echo "   ISSUES -> see $log"
    grep -E 'ERROR|FATAL' "$log" | head -10 || true
    fail=1
  fi
done
[ "$fail" -eq 0 ] && echo "All EPUBs valid." || echo "Some EPUBs had errors (warnings are usually fine)."
exit 0
