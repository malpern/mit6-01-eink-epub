#!/usr/bin/env python3
"""02_clean.py — Repair Marker's Markdown for clean EPUB conversion.

Calibrated to the actual Marker output for MIT 6.01SC. Operates ONLY on prose
(never inside ``` fenced code blocks) and applies:

  * heading repair:
      - strip **bold**/*italic* wrappers Marker puts around headings
      - "Chapter N" (possibly split across two H1 lines) -> single H1
      - numbered sections "N.N[.N[.N]]" -> H2/H3/H4 by numbering depth
      - demote stray non-chapter H1s (e.g. "# Exercise 4.13 ...") to H4 so they
        don't create bogus chapters
      - drop the redundant title-page headings (pandoc builds its own from metadata)
  * figure repair: image followed by a "**Figure N** ..." caption -> a single
    pandoc figure `![caption](img)` so the caption stays attached
  * math tidy: strip \label{...}; rescue REPL lines mis-wrapped as $$>>> ...$$
  * collapse blank-line runs

Input : the single .md produced by Marker under extracted/
Output: build/clean.md  (images referenced by basename; resolved from images/)
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "extracted"
OUT = ROOT / "build" / "clean.md"

HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
IMG = re.compile(r"^!\[(.*?)\]\(([^)]+)\)\s*$")
FIGCAP = re.compile(r"^\*{0,2}(Figure|Table|Fig\.)\s*\d", re.IGNORECASE)
SECNUM = re.compile(r"^(\d+(?:\.\d+){0,3})\s+(.*\S)$")
CHAPTER_FULL = re.compile(r"^Chapter\s+(\d+)\b\s*(.*)$", re.IGNORECASE)


def split_code_segments(text):
    """Yield (is_code, chunk) honoring ``` fenced blocks so we never edit code."""
    parts = re.split(r"(?ms)(^```.*?^```[^\n]*$)", text)
    for p in parts:
        yield (p.startswith("```"), p)


def strip_emphasis(s: str) -> str:
    s = s.strip()
    # peel a single matched **...** or *...* wrapper around the whole string
    for a, b in (("**", "**"), ("*", "*")):
        if s.startswith(a) and s.endswith(b) and len(s) > len(a) + len(b):
            s = s[len(a):-len(b)].strip()
    return s


def heading_pass(seg: str, state: dict) -> str:
    lines = seg.split("\n")
    out, i = [], 0
    while i < len(lines):
        m = HEADING.match(lines[i])
        if not m:
            out.append(lines[i]); i += 1; continue

        text = strip_emphasis(m.group(2))

        # --- Chapter headings (H1) ---
        cm = CHAPTER_FULL.match(text)
        if cm:
            num, rest = cm.group(1), cm.group(2).strip()
            if not rest:
                # title is on the following heading line ("# **Chapter 2**" then
                # "# **Learning to Program...**"); pull it up.
                j = i + 1
                while j < len(lines) and lines[j].strip() == "":
                    j += 1
                nm = HEADING.match(lines[j]) if j < len(lines) else None
                if nm:
                    rest = strip_emphasis(nm.group(2))
                    i = j
            out.append(f"# Chapter {num}" + (f" — {rest}" if rest else ""))
            state["seen_chapter"] = True
            i += 1
            continue

        # --- Title-page headings before the first chapter: drop them ---
        if not state["seen_chapter"] and m.group(1) == "#":
            i += 1
            continue

        # --- Numbered section -> level by depth ---
        sm = SECNUM.match(text)
        if sm:
            depth = sm.group(1).count(".") + 1      # 1.2 -> 2, 1.2.3 -> 3
            level = min(max(depth, 2), 4)
            out.append("#" * level + f" {sm.group(1)} {sm.group(2)}")
            i += 1
            continue

        # --- Stray H1 that's not a chapter (e.g. mis-detected exercise) -> H4 ---
        if m.group(1) == "#" and state["seen_chapter"]:
            out.append(f"#### {text}")
            i += 1
            continue

        # --- Otherwise keep level, just de-emphasized ---
        out.append(f"{m.group(1)} {text}")
        i += 1
    return "\n".join(out)


def attach_captions(seg: str) -> str:
    lines = seg.split("\n")
    out, i = [], 0
    while i < len(lines):
        m = IMG.match(lines[i])
        if m:
            alt, src = m.group(1), Path(m.group(2)).name
            j = i + 1
            while j < len(lines) and lines[j].strip() == "":
                j += 1
            if not alt and j < len(lines) and FIGCAP.match(lines[j].strip()):
                cap = lines[j].strip().replace("]", "\\]").replace("[", "\\[")
                out.append(f"![{cap}]({src})")
                i = j + 1
                continue
            out.append(f"![{alt}]({src})")
            i += 1
            continue
        out.append(lines[i]); i += 1
    return "\n".join(out)


RUNNING_HEADER = re.compile(
    r"^\s*(6\.01.*Spring\s*2011.*|"
    r"6\.01SC\s+Introduction to Electrical Engineering.*2011|"
    r"Introduction to Electrical Engineering and Computer Science.*2011)\s*$"
)


def strip_headers(seg: str) -> str:
    """Drop the few running-header lines Marker missed (course + date banner)."""
    return "\n".join(l for l in seg.split("\n") if not RUNNING_HEADER.match(l))


def html_tidy(seg: str) -> str:
    """Normalize the inline HTML Marker emits so the build can run with raw_html
    DISABLED. Real super/subscripts become native Markdown; everything else that
    looks like a tag (BNF placeholders like <booleanExpr>, stray <math>) is left
    as plain text and will be safely escaped by pandoc.
    """
    # 1) "<sup>&</sup>lt;sup>35</sup>" garbage -> a clean "<sup>35</sup>"
    seg = re.sub(r"<sup>&</sup>lt;sup>(\d+)</sup>", r"<sup>\1</sup>", seg)
    seg = re.sub(r"&lt;sup>(\d+)</sup>", r"<sup>\1</sup>", seg)

    # 2) real super/subscripts -> native Markdown (escape spaces so they survive)
    def _sup(m):
        return "^" + m.group(1).strip().replace(" ", "\\ ") + "^"
    def _sub(m):
        return "~" + m.group(1).strip().replace(" ", "\\ ") + "~"
    seg = re.sub(r"<sup>([^<]{1,40}?)</sup>", _sup, seg)
    seg = re.sub(r"<sub>([^<]{1,40}?)</sub>", _sub, seg)

    # 3) stray literal <math>/</math> tokens are OCR artifacts (real MathML is
    #    generated at build time from $...$), so drop them.
    seg = re.sub(r"</?math[^>]*>", "", seg)

    # 4) Marker sometimes invents a link for a filename: [utility.py](http:utility.py)
    #    -> render the filename as inline code instead.
    seg = re.sub(r"\[([^\]]+)\]\(https?:[^/)][^)]*\)", r"`\1`", seg)

    # 5) drop a stray hard-break tag (only one in the source)
    seg = re.sub(r"<br\s*/?>", " ", seg)
    return seg


def math_tidy(seg: str) -> str:
    seg = re.sub(r"\\label\{[^}]*\}", "", seg)
    # Surya OCRs the Signals chapter's delay operator "R" as \Re (real-part).
    # The book never uses real-part notation (it says "real part" in words and
    # uses j for imaginary), so every \Re here is the R operator -> upright R.
    seg = re.sub(r"\\Re(?![a-zA-Z])", r"\\mathrm{R}", seg)
    # rescue REPL output mistakenly wrapped as display math
    seg = re.sub(r"\$\$\s*(>>>.*?)\s*\$\$", lambda mo: f"`{mo.group(1).strip()}`",
                 seg, flags=re.S)
    return seg


def main():
    mds = sorted(SRC.rglob("*.md"))
    if not mds:
        raise SystemExit(f"No Markdown found under {SRC}; run extraction first.")
    text = mds[0].read_text(encoding="utf-8").replace("\r\n", "\n")

    state = {"seen_chapter": False}
    rebuilt = []
    for is_code, chunk in split_code_segments(text):
        if is_code:
            rebuilt.append(chunk)
        else:
            chunk = strip_headers(chunk)
            chunk = html_tidy(chunk)
            chunk = math_tidy(chunk)
            chunk = heading_pass(chunk, state)
            chunk = attach_captions(chunk)
            rebuilt.append(chunk)
    text = "".join(rebuilt)
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    h1 = len(re.findall(r"(?m)^# ", text))
    h2 = len(re.findall(r"(?m)^## ", text))
    h3 = len(re.findall(r"(?m)^### ", text))
    figs = len(re.findall(r"(?m)^!\[.+\]\(", text))
    print(f"Wrote {OUT} ({len(text):,} chars)")
    print(f"  H1={h1}  H2={h2}  H3={h3}  captioned-figures={figs}")


if __name__ == "__main__":
    main()
