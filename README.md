# MIT 6.01SC Textbook → E-ink EPUB

Converts the MIT OpenCourseWare **6.01SC — Introduction to EECS I** textbook
(Spring 2011, 320-page PDF) into clean, reflowable EPUBs optimized for a 4-inch
**Xteink X4** e-paper reader (800×480, grayscale).

## What you get

```
epub/
  MIT6_01_Intro_EECS_full.epub   # complete book, hierarchical TOC
  chap01.epub … chap08.epub      # one EPUB per chapter
images/                          # grayscale, downscaled figures
report/conversion_report.md      # quality report + chapters to review
```

## Pipeline

| Step | Script | Tool | Purpose |
|------|--------|------|---------|
| 0 | `00_download.sh` | curl | Fetch the source PDF (only if changed) |
| 1 | `01_extract.sh` | **Marker** (Surya ML models) | PDF → Markdown + images, LaTeX equations |
| 2 | `02_clean.py` | Python | Strip headers/footers/page numbers, fix headings, lists, captions |
| 3 | `03_split.py` | Python | Split into 8 per-chapter Markdown files |
| 4 | `04_images.py` | Pillow | Grayscale + downscale figures for 800×480 |
| 5 | `05_build_epub.sh` | **pandoc** | Markdown → EPUB3 (MathML, TOC, e-ink CSS) |
| 6 | `06_validate.sh` | **epubcheck** | Validate every EPUB |

Run the whole thing:

```bash
bash scripts/run_all.sh          # incremental: re-extracts only if the PDF changed
bash scripts/run_all.sh --force  # force a full re-extraction
```

## Why these tools

- **Marker** over Docling/plain `pdftotext`: best-in-class reading-order
  detection, emits **LaTeX for equations** and extracts figures as image files —
  exactly what a technical textbook needs. Docling is a strong alternative but
  Marker's equation/figure handling is stronger for this kind of source.
- **pandoc** for EPUB: produces standards-clean **reflowable EPUB3**, converts
  LaTeX math to **MathML** (semantic + font-resizable, not baked-in images),
  builds a hierarchical nav TOC, and supports per-file chapter splitting.
- **epubcheck**: the reference EPUB validator.

## Design choices for the X4 (800×480 grayscale, 4")

- **Reflowable**, not fixed-layout — text wraps to the small panel.
- **No hard-coded body font size** — the reader's font-size control works.
- Equations are **MathML** so they scale with the font (see report for the
  reader-support caveat and the image-fallback option).
- Images are **grayscale**, long edge ≤ 760px — sharp but small on disk.
- Code blocks **wrap** (`white-space: pre-wrap`) so Python listings don't run
  off the screen.
- Running headers, footers, and page numbers are removed.

## Requirements

- `pandoc`, `epubcheck` (Homebrew: `brew install pandoc epubcheck`)
- A Python **3.12** venv at `.venv/` with Marker. To (re)create it:
  ```bash
  python3.12 -m venv .venv && source .venv/bin/activate
  pip install -r requirements.txt        # marker-pdf + deps
  ```
  Use Python 3.12+, not 3.10 — older macOS wheels hit a dyld/scipy load error on
  macOS 26. `TORCH_DEVICE=mps` is used on Apple Silicon for GPU acceleration.
- `.venv/`, `extracted/`, `build/`, `logs/` are git-ignored (large/regenerable);
  the EPUBs, images, scripts, and report are the deliverables.

See **`report/conversion_report.md`** for the full quality scorecard and the
short list of equations flagged for optional manual review.

## Re-running when the source changes

`run_all.sh` stores a SHA-256 of the PDF after extraction. On the next run it
re-downloads (curl `-z` conditional), compares the hash, and only re-runs the
expensive Marker step if the PDF actually changed. Build + validate always run.
