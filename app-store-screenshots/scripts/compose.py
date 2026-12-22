#!/usr/bin/env python3
"""Compose one wide App Store canvas from device mockups and headlines, then slice it.

    python3 -I compose.py path/to/panels.json

Paths in the config are relative to the config file. Writes out/<size>/NN.png (RGB, no
alpha) and out/canvas.jpg (a preview with gaps, as the store shows them).
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

cfg_path = os.path.abspath(sys.argv[1])
root = os.path.dirname(cfg_path)
cfg = json.load(open(cfg_path))
path = lambda p: os.path.join(root, p)
W, H = 1320, 2868                      # layout units: the 6.9" iPhone size
panels = cfg["panels"]
canvas_w = W * len(panels)

def gradient(stops, w, h):
    column = Image.new("RGB", (1, h))
    colours = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in stops]
    for y in range(h):
        k = y / (h - 1) * (len(colours) - 1)
        i = min(int(k), len(colours) - 2)
        column.putpixel((0, y), tuple(round(a + (b - a) * (k - i)) for a, b in zip(colours[i], colours[i + 1])))
    return column.resize((w, h))

canvas = gradient(cfg["background"], canvas_w, H).convert("RGBA")

# Soft glows, placed in canvas coordinates so they run across the seams.
for glow in cfg.get("glows", []):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    x, y, r = glow["x"] * W, glow["y"] * H, glow["r"]
    ImageDraw.Draw(layer).ellipse([x - r, y - r, x + r, y + r], fill=glow["colour"])
    canvas.alpha_composite(layer.filter(ImageFilter.GaussianBlur(r * 0.45)))

# Phones first, then text, so a phone that crosses a seam never covers a headline.
for index, panel in enumerate(panels):
    phone = panel["phone"]
    im = Image.open(path(phone["image"])).convert("RGBA")
    width = round(phone.get("width", 0.84) * W)
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im = im.rotate(phone.get("tilt", 0), resample=Image.BICUBIC, expand=True)
    x = round((index + phone.get("x", 0.5)) * W - im.width / 2)
    y = round(phone.get("y", 0.62) * H - im.height / 2)
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    shadow.paste((10, 5, 40, 120), (x, y + 50), im.getchannel("A"))
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(45)))
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    layer.paste(im, (x, y))
    canvas.alpha_composite(layer)

draw = ImageDraw.Draw(canvas)

def font(italic, size, weight):
    f = ImageFont.truetype(path(cfg["fonts"]["italic" if italic else "regular"]), size)
    try:
        f.set_variation_by_axes([weight])
    except OSError:
        pass                           # not a variable font
    return f

def line(text, centre, top, size, colour):
    """*asterisks* mark italic words. Shrinks a line that would not fit."""
    parts = [(t, i % 2 == 1) for i, t in enumerate(text.split("*")) if t]
    while True:
        fonts = [font(italic, size, cfg.get("weight", 700)) for _, italic in parts]
        total = sum(draw.textlength(t, font=f) for (t, _), f in zip(parts, fonts))
        if total <= W - 140:
            break
        size -= 4
    x = centre - total / 2
    for (t, _), f in zip(parts, fonts):
        draw.text((x, top + size), t, font=f, fill=colour, anchor="ls")
        x += draw.textlength(t, font=f)

for index, panel in enumerate(panels):
    centre = (index + 0.5) * W
    top = 190
    if panel.get("brand"):
        brand = cfg["brand"]
        icon = Image.open(path(brand["icon"])).convert("RGBA").resize((110, 110), Image.LANCZOS)
        mask = Image.new("L", icon.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, 110, 110], 26, fill=255)
        f = font(False, 62, 700)
        left = round(centre - (110 + 30 + draw.textlength(brand["name"], font=f)) / 2)
        canvas.paste(icon, (left, 120), mask)
        draw.text((left + 140, 175), brand["name"], font=f, fill=cfg["text"], anchor="lm")
        top = 290
    for row, text in enumerate(panel["headline"]):
        line(text, centre, top + row * 150, 122, cfg["text"])
    if panel.get("subtitle"):
        line(panel["subtitle"], centre, top + len(panel["headline"]) * 150 + 40, 58, cfg["subtitle"])

rgb = canvas.convert("RGB")
for name, size in cfg.get("sizes", {"6.9": [W, H]}).items():
    folder = path(os.path.join("out", name))
    os.makedirs(folder, exist_ok=True)
    for index in range(len(panels)):
        tile = rgb.crop((index * W, 0, (index + 1) * W, H))
        # Scale to cover, then trim the sliver where the aspect ratios differ.
        k = max(size[0] / W, size[1] / H)
        tile = tile.resize((round(W * k), round(H * k)), Image.LANCZOS)
        left, upper = (tile.width - size[0]) // 2, (tile.height - size[1]) // 2
        out = os.path.join(folder, f"{index + 1:02d}.png")
        tile.crop((left, upper, left + size[0], upper + size[1])).save(out, optimize=True)
        print(out, Image.open(out).size, Image.open(out).mode)

preview = Image.new("RGB", (canvas_w + 40 * (len(panels) - 1), H), "white")
for index in range(len(panels)):
    preview.paste(rgb.crop((index * W, 0, (index + 1) * W, H)), (index * (W + 40), 0))
preview.resize((preview.width // 3, H // 3), Image.LANCZOS).save(path("out/canvas.jpg"), quality=90)
