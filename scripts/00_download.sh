#!/usr/bin/env bash
# 00_download.sh — Download the MIT 6.01SC textbook PDF (only if missing/changed).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p source

URL="https://ocw.mit.edu/courses/6-01sc-introduction-to-electrical-engineering-and-computer-science-i-spring-2011/b2d8cb0bb07414a21f5ec444fd00d608_MIT6_01SCS11_textbook.pdf"
PDF="source/MIT6_01SCS11_textbook.pdf"

echo ">> Downloading textbook PDF ..."
# -z: only download if remote is newer than local copy.
curl -L --fail -o "$PDF" ${PDF:+-z "$PDF"} "$URL" || curl -L --fail -o "$PDF" "$URL"
ls -la "$PDF"
shasum -a 256 "$PDF" | tee source/MIT6_01SCS11_textbook.pdf.sha256
