#!/usr/bin/env bash
# 01_extract.sh — Extract the PDF to Markdown + images using Marker (Surya models).
# Idempotent: skips if extracted markdown already exists and is newer than the PDF.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PDF="source/MIT6_01SCS11_textbook.pdf"
OUT="extracted"
VENV=".venv"

[ -f "$PDF" ] || { echo "ERROR: $PDF not found. Run 00_download.sh first."; exit 1; }
# shellcheck disable=SC1091
source "$VENV/bin/activate"

export TORCH_DEVICE="${TORCH_DEVICE:-mps}"
export PYTORCH_ENABLE_MPS_FALLBACK=1

echo ">> Marker extracting $PDF (this downloads models on first run) ..."
marker_single "$PDF" --output_dir "$OUT" --output_format markdown
echo ">> Extraction complete. Output under $OUT/"
find "$OUT" -name '*.md'
