#!/usr/bin/env bash
# 05_build_epub.sh — Build the full EPUB and per-chapter EPUBs with pandoc.
# Reflowable EPUB3, MathML equations, hierarchical TOC, e-ink CSS, grayscale images.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

CSS="build/epub.css"
META="build/metadata.yaml"
COVER="build/cover.png"
CLEAN="build/clean.md"
CHAPDIR="build/chapters"
OUT="epub"
mkdir -p "$OUT"

# Common pandoc options. --split-level=1 makes each H1 its own EPUB content file
# (better paging + reliable page breaks on small readers). --mathml keeps equations
# reflowable + font-resizable rather than baking them into images.
COMMON=(
  --from=markdown-raw_html+tex_math_dollars+pipe_tables+backtick_code_blocks+implicit_figures+superscript+subscript
  --to=epub3
  --mathml
  --toc --toc-depth=3
  --split-level=1
  --css="$CSS"
  --resource-path="images:build:."
  --epub-cover-image="$COVER"
)

echo ">> Building full EPUB ..."
pandoc "$CLEAN" "${COMMON[@]}" \
  --metadata-file="$META" \
  -o "$OUT/MIT6_01_Intro_EECS_full.epub"
echo "   -> $OUT/MIT6_01_Intro_EECS_full.epub"

echo ">> Building per-chapter EPUBs ..."
shopt -s nullglob
for md in "$CHAPDIR"/chap[0-9][0-9]_*.md; do
  base="$(basename "$md" .md)"
  [ "$base" = "chap00_front" ] && continue   # front matter isn't a chapter
  # Per-chapter title comes from the file's own H1; still attach shared author/lang.
  title="$(grep -m1 '^# ' "$md" | sed 's/^# //')"
  pandoc "$md" "${COMMON[@]}" \
    --metadata title="${title:-MIT 6.01SC}" \
    --metadata author="MIT 6.01SC — Spring 2011" \
    --metadata lang="en-US" \
    -o "$OUT/$base.epub"
  echo "   -> $OUT/$base.epub  ($title)"
done

echo ">> Done. EPUBs:"
ls -la "$OUT"/*.epub
