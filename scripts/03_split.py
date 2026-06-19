#!/usr/bin/env python3
"""03_split.py — Split build/clean.md into one Markdown file per chapter.

Splits on top-level (#) headings. Front matter before the first H1 (if any) is
written as chap00_front.md. Each chapter keeps its own H1 so per-chapter EPUBs
get a proper title and TOC.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "build" / "clean.md"
DST = ROOT / "build" / "chapters"


def slug(n, title):
    t = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40]
    return f"chap{n:02d}" + (f"_{t}" if t else "")


def main():
    DST.mkdir(parents=True, exist_ok=True)
    for old in DST.glob("*.md"):
        old.unlink()
    text = SRC.read_text(encoding="utf-8")

    # Split only on real chapter headings ("# Chapter N — Title"). This is
    # robust against stray "# ..." lines that occur inside fenced code blocks
    # (e.g. a Python "# or" comment), which must NOT start a new chapter.
    matches = list(re.finditer(r"(?m)^# Chapter\s+\d+\b.*$", text))
    if not matches:
        raise SystemExit("No '# Chapter N' headings found in clean.md")

    # front matter
    if matches[0].start() > 0:
        front = text[: matches[0].start()].strip()
        if front:
            (DST / "chap00_front.md").write_text(front + "\n", encoding="utf-8")

    written = []
    for idx, m in enumerate(matches, start=1):
        start = m.start()
        end = matches[idx].start() if idx < len(matches) else len(text)
        title = m.group(0).lstrip("# ").strip()
        # derive chapter number from "Chapter N ..." when present
        cm = re.match(r"Chapter\s+(\d+)", title, re.IGNORECASE)
        num = int(cm.group(1)) if cm else idx
        # drop "Chapter N — " prefix for the slug
        slug_src = re.sub(r"^Chapter\s+\d+\s*[—:-]*\s*", "", title)
        fname = slug(num, slug_src) + ".md"
        (DST / fname).write_text(text[start:end].strip() + "\n", encoding="utf-8")
        written.append(fname)

    print(f"Wrote {len(written)} chapter files to {DST}:")
    for w in written:
        print("  ", w)


if __name__ == "__main__":
    main()
