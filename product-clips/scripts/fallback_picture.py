"""A light picture for a clip's slow-connection fallback: the card's previous image (or any frame) as a small WebP.

    python3 -I fallback_picture.py old-card.png fallback-<name>.webp [--background "#FAFAFA"] [--width 960] [--quality 80]

Transparent images are flattened onto the page background. Expect 4–20 KB (text-heavy pictures sit at the top).
"""
import argparse, os
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--background", default="#FAFAFA"); ap.add_argument("--width", type=int, default=960); ap.add_argument("--quality", type=int, default=80)
a = ap.parse_args()
im = Image.open(a.src)
if im.mode in ("RGBA", "LA", "P"):
    im = im.convert("RGBA"); bg = Image.new("RGBA", im.size, a.background); bg.alpha_composite(im); im = bg
im = im.convert("RGB")
if im.width > a.width: im = im.resize((a.width, round(im.height * a.width / im.width)), Image.LANCZOS)
im.save(a.out, "WEBP", quality=a.quality, method=6); print(a.out, im.size, os.path.getsize(a.out) // 1024, "KB")
