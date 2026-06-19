#!/usr/bin/env bash
# run_all.sh — End-to-end pipeline: PDF -> Markdown -> clean -> EPUBs -> validate.
#
# Reruns automatically when the source PDF changes: a SHA-256 of the PDF is stored
# after a successful extraction; if it differs (or --force is given), the heavy
# Marker step re-runs, otherwise it is skipped and only the build steps run.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
S="scripts"
FORCE=0
[ "${1:-}" = "--force" ] && FORCE=1

stamp="extracted/.pdf.sha256"
pdf="source/MIT6_01SCS11_textbook.pdf"

bash "$S/00_download.sh"

cur="$(shasum -a 256 "$pdf" | awk '{print $1}')"
old="$(cat "$stamp" 2>/dev/null || echo none)"

if [ "$FORCE" -eq 1 ] || [ "$cur" != "$old" ] || ! ls extracted/*/*.md >/dev/null 2>&1; then
  echo ">> PDF changed or no extraction present -> running Marker."
  bash "$S/01_extract.sh"
  echo "$cur" > "$stamp"
else
  echo ">> PDF unchanged -> skipping Marker extraction."
fi

# shellcheck disable=SC1091
source .venv/bin/activate 2>/dev/null || true
python "$S/02_clean.py"
python "$S/03_split.py"
python "$S/04_images.py"
bash "$S/05_build_epub.sh"
bash "$S/06_validate.sh"
echo ">> Pipeline complete. See epub/ for output and report/ for the quality report."
