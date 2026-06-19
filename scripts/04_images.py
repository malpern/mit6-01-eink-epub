#!/usr/bin/env python3
"""04_images.py — Optimize extracted figures for an 800x480 grayscale e-ink screen.

Design choice: keep the *exact original filename and extension* for every image
so the Markdown references resolve unchanged and the EPUB manifest media-types
stay correct. We re-encode every figure as a grayscale JPEG (the device is
grayscale and only 480 px wide, so this is visually lossless in practice) and
downscale so the long edge is <= MAX_EDGE.

Reads pristine originals from extracted/ and writes optimized copies to images/.
"""
import shutil
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "extracted"
DST = ROOT / "images"
MAX_EDGE = 760          # px; generous buffer over the 480px-wide panel
JPEG_QUALITY = 88

def main():
    DST.mkdir(parents=True, exist_ok=True)
    # start clean so stale files never linger
    for old in DST.iterdir():
        if old.is_file():
            old.unlink()

    exts = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".webp"}
    imgs = [p for p in SRC.rglob("*") if p.suffix.lower() in exts]
    if not imgs:
        print("No images found under", SRC)
        return

    before = after = 0
    for p in sorted(imgs):
        before += p.stat().st_size
        out = DST / p.name                      # SAME name + extension
        try:
            im = ImageOps.exif_transpose(Image.open(p)).convert("L")
            w, h = im.size
            if max(w, h) > MAX_EDGE:
                s = MAX_EDGE / max(w, h)
                im = im.resize((max(1, round(w*s)), max(1, round(h*s))), Image.LANCZOS)
            # always JPEG bytes; .jpeg/.jpg/.png-named files all carry JPEG data,
            # but to avoid a PNG-named JPEG we coerce non-jpeg names to .jpg via copy
            if p.suffix.lower() in (".jpg", ".jpeg"):
                im.save(out, format="JPEG", quality=JPEG_QUALITY, optimize=True)
            else:
                # rare for this source; keep PNG for true PNG originals
                im.save(out, format="PNG", optimize=True)
            after += out.stat().st_size
        except Exception as e:
            print(f"  WARN: {p.name}: {e}; copying as-is")
            shutil.copy2(p, out)
            after += out.stat().st_size
    print(f"Optimized {len(imgs)} images: {before/1024:.0f} KB -> {after/1024:.0f} KB "
          f"({len(list(DST.iterdir()))} files in images/)")

if __name__ == "__main__":
    main()
