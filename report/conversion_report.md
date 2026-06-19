# Conversion & Quality Report — MIT 6.01SC → E-ink EPUB

**Source:** `MIT6_01SCS11_textbook.pdf` (MIT OpenCourseWare, 6.01SC Spring 2011), 320 pages, 5.2 MB
**Target device:** Xteink X4 — 4″ e-paper, 800×480, grayscale
**Date:** 2026-06-19
**Result:** ✅ 1 complete EPUB + 8 per-chapter EPUBs, all passing `epubcheck` with **0 errors / 0 warnings**

---

## 1. Tools used

| Stage | Tool | Version | Why |
|-------|------|---------|-----|
| Extraction | **Marker** (`marker-pdf`, Surya ML models) | 1.10.2 | Best-in-class reading order; emits **LaTeX equations** + extracts figures |
| Runtime | Python venv (Homebrew 3.12) on Apple Silicon, `TORCH_DEVICE=mps` | — | The system Python 3.10 had a broken `scipy` binary incompatible with macOS 26's dyld; a fresh 3.12 venv fixed it |
| Cleanup | Custom Python (`02_clean.py`, `03_split.py`) | — | Heading/figure/equation/HTML repair |
| Images | Pillow | 10.4 | Grayscale + downscale to ≤760 px |
| EPUB build | **pandoc** | 3.10 | Reflowable EPUB3, **MathML**, hierarchical TOC, chapter splitting |
| Validation | **epubcheck** | 5.3.0 | Reference EPUB validator |

**Tool comparison:** Marker was chosen over Docling and plain `pdftotext`/`pymupdf`. For a technical textbook the differentiators are (a) equations and (b) figures. Marker recovered **1,030 equations as LaTeX→MathML** and **217 figures** with reading order intact; `pdftotext` would have flattened equations to garbled text and dropped figures, and Docling's equation handling is weaker on this source. The cost is speed (≈98 min on MPS for 320 pages, full OCR pass).

---

## 2. Files generated

```
epub/MIT6_01_Intro_EECS_full.epub        3.6 MB   complete book
epub/chap01_course-overview.epub         206 KB
epub/chap02_learning-to-program…​.epub    117 KB
epub/chap03_programs-and-data.epub       976 KB
epub/chap04_state-machines.epub          330 KB
epub/chap05_signals-and-systems.epub     1.3 MB
epub/chap06_circuits.epub                786 KB
epub/chap07_probabilistic-state…​.epub    276 KB
epub/chap08_long-term-decision…​.epub     368 KB
images/                                  217 grayscale figures (4.2 MB)
build/clean.md                           repaired single-file Markdown
build/chapters/                          per-chapter Markdown
scripts/                                 rerunnable pipeline (00–06 + run_all)
report/conversion_report.md              this file
README.md                                workflow documentation
```

---

## 3. Quality scorecard

| Dimension | Grade | Evidence |
|-----------|:-----:|----------|
| **Validation** | A | 9/9 EPUBs pass epubcheck 5.3.0, 0 errors / 0 warnings |
| **Text accuracy** | A | 103,511 words vs 106,208 in the PDF text layer = **97%** retained; the 3% delta is removed running-headers, page numbers, and the PDF's own TOC |
| **Structure / TOC** | A | 8 chapters, correct H1→H2→H3 hierarchy, 246-entry nav TOC (depth 3) |
| **Equations** | A‑ | **1,028 / 1,030** equations rendered as MathML (99.8%); 2 malformed-OCR equations fall back to raw TeX (see §4) |
| **Figures + captions** | A | 217 figures present; 18 detected "Figure N" captions attached as `<figure>`/`<figcaption>` |
| **Code blocks** | A | 460 `<pre>` blocks, indentation preserved, wrap on a 480 px screen |
| **E-ink fit** | A | Grayscale, reflowable, reader-resizable fonts, figures ≤760 px and verified legible; full book 3.6 MB |
| **Headers/footers removed** | A | 0 running-header leaks in body text |

### Per-chapter content

| Chapter | Words | Figures | Equations (≈) | Code blocks |
|---------|------:|--------:|--------------:|------------:|
| 1 Course Overview | 6,628 | 3 | 8 | 4 |
| 2 Learning to Program in Python | 8,035 | 0 | 1 | 86 |
| 3 Programs and Data | 20,558 | 48 | 5 | 164 |
| 4 State Machines | 17,888 | 15 | 107 | 112 |
| 5 Signals and Systems | 17,557 | 77 | 1,006 | 12 |
| 6 Circuits | 10,874 | 54 | 558 | 0 |
| 7 Probabilistic State Estimation | 9,530 | 9 | 202 | 30 |
| 8 Long-term decision-making & search | 12,736 | 10 | 9 | 52 |

---

## 4. Conversion issues found & how they were handled

**Fixed automatically (in the pipeline, so re-runs stay clean):**

1. **Malformed footnote HTML** — Marker OCR'd footnote markers as `<sup>&</sup>lt;sup>35</sup>` (20×), which produced *fatal* XHTML well-formedness errors. → normalized to native Markdown super/subscripts; the build now runs with raw-HTML disabled, so all stray tag-like text is safely escaped.
2. **Cascading NCX errors** — the malformed HTML also corrupted heading IDs, causing 120+ "fragment identifier not defined" errors. Resolved by the fix above.
3. **`\Re` for the delay operator (322×)** — Surya read the Signals chapter's **R** operator as `\Re` (real-part ℜ). Verified the book never uses real-part notation; rewrote `\Re` → `\mathrm{R}`. **This affected nearly every equation in Ch. 5 — the single highest-impact correction.**
4. **Heading levels** — Marker emitted bold-wrapped headings at flat levels; rebuilt the hierarchy by section numbering (`1.2.1`→H3, `1.3.1.1`→H4) and merged chapter titles split across two lines (Ch. 2, 7, 8).
5. **Figure captions** — "**Figure N** …" paragraphs were merged into the preceding image as proper figure captions.
6. **Artifacts** — invented link `[utility.py](http:utility.py)` → inline code; stray `<math>`/`<br>` tokens removed; `\label{}` stripped from equations; a few REPL lines mis-wrapped as `$$>>> …$$` rescued to code.
7. **Running headers** — 2 banner lines Marker missed were removed.

**Remaining — flagged for optional manual review:**

| Where | Issue | Severity |
|-------|-------|----------|
| **Ch. 7** (Probabilistic State Estimation) | One `\begin{split}` probability matrix is malformed in the OCR (missing `\end{array}`) and renders as raw TeX instead of MathML | Low — 1 equation, meaning still readable |
| **Ch. 5** (Signals) | A footnote superscript (#27) OCR'd as broken TeX `^{\mbox{…}}`; renders as raw TeX | Cosmetic — 1 spot |
| **Ch. 5** (Signals) | Complex numbers `a+bj` render in *fraktur* (`\mathfrak`) rather than italic — an OCR style quirk, mathematically correct | Cosmetic |
| **Ch. 1, 2** | A handful of unnumbered sub-subsection headings (e.g. "Circuits", "Digital circuits") sit at H2 rather than H3 — Marker gave them no section number to infer depth from | Cosmetic |

**Chapters needing the most scrutiny if you want pixel-perfect math:** **Ch. 5** and **Ch. 7** (the math-dense chapters). Everything else is clean. For daily reading these two issues are isolated single equations, not blockers.

---

## 5. Design decisions for the X4 (800×480 grayscale)

- **Reflowable EPUB3** (not fixed-layout) so text wraps to the 480 px panel.
- **No hard-coded body font size** → the reader's font-size control works; headings scale in `em`.
- **MathML** equations scale with the font instead of being baked into images. *Caveat:* if the X4's reader engine doesn't support MathML, equations may show as their plain-text fallback; an image-rendered-equation variant can be produced from the same Markdown if needed.
- **Grayscale images, long edge ≤760 px** — sharp on a 480 px screen, small on disk (4.2 MB total).
- **Code wraps** (`white-space: pre-wrap`) so Python listings never run off-screen.
- **Per-chapter EPUBs** keep individual files small (117 KB–1.3 MB) for fast page turns on modest e-ink hardware.

---

## 6. Reproducibility

`bash scripts/run_all.sh` reruns the entire pipeline. It stores a SHA-256 of the PDF and only re-runs the expensive Marker extraction when the source actually changes (`--force` to override). See `README.md`.
