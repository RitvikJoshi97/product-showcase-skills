"""A contact sheet of an encoded clip, plus a list of its biggest frame-to-frame changes (cuts, jumps, snaps).

    python3 -I contact_sheet.py clip.mp4 sheet.jpg [--every 1.0] [--width 320] [--cols 6]

The sheet is the review of framing; the change list stands in for watching at normal speed when you can't (an
agent): a clip should change smoothly (slides of ~0.75 s), so any single-frame jump other than a screen change in
the recording deserves a look.
"""
import argparse, json, os, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw
ap = argparse.ArgumentParser(); ap.add_argument("clip"); ap.add_argument("out")
ap.add_argument("--every", type=float, default=1.0); ap.add_argument("--width", type=int, default=320); ap.add_argument("--cols", type=int, default=6)
a = ap.parse_args()
dur = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", a.clip],
                                      capture_output=True, text=True, check=True).stdout)["format"]["duration"])
ts = [round(t * a.every, 2) for t in range(int(dur / a.every) + 1)] + [round(dur - 0.05, 2)]
with tempfile.TemporaryDirectory() as tmp:
    ims = []
    for t in ts:
        f = os.path.join(tmp, "f.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", a.clip, "-frames:v", "1", "-vf", f"scale={a.width}:-2", f], check=True)
        ims.append(Image.open(f).convert("RGB"))
w, h = ims[0].size; rows = -(-len(ims) // a.cols)
sheet = Image.new("RGB", ((w + 6) * a.cols, (h + 20) * rows), "white"); dr = ImageDraw.Draw(sheet)
for i, (im, t) in enumerate(zip(ims, ts)):
    x, y = (i % a.cols) * (w + 6), (i // a.cols) * (h + 20); sheet.paste(im, (x, y)); dr.text((x + 4, y + h + 4), f"{t}s", fill="black")
sheet.save(a.out, quality=86)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.clip, "-vf", "scale=96:72,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 72, 96).astype(np.int16)
d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2)); fps = len(fr) / dur
top = sorted(range(len(d)), key=lambda i: -d[i])[:5]
print(a.out, f"({len(ims)} frames)"); print("biggest frame-to-frame changes:", ", ".join(f"{i / fps:.2f}s ({d[i]:.1f})" for i in sorted(top)))
