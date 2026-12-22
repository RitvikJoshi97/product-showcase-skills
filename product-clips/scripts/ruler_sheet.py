"""Contact sheet of a recording with a ruler in the recorded viewport's units, to place framing boxes.

    python3 -I ruler_sheet.py edited.mp4 out.jpg --view 440x956 --times 3,6,9,10.5,12.5

Up to ~6 frames per sheet stay readable. Each frame gets a red tick every 100 units (CSS px / points) down its left side, labelled in hundreds. Read off where
a sheet, a list or a result sits, and write a framing mark's box from it.
"""
import argparse, os, subprocess, tempfile
from PIL import Image, ImageDraw
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--view", required=True); ap.add_argument("--times", required=True); ap.add_argument("--height", type=int, default=680)
a = ap.parse_args()
vw, vh = (float(n) for n in a.view.split("x")); ts = [float(t) for t in a.times.split(",")]
h = a.height; w = round(h * vw / vh); pad = 30
sheet = Image.new("RGB", ((w + pad) * len(ts), h + 22), "white"); dr = ImageDraw.Draw(sheet)
with tempfile.TemporaryDirectory() as tmp:
    for i, t in enumerate(ts):
        f = os.path.join(tmp, "f.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", a.video, "-frames:v", "1", "-vf", f"scale={w}:{h}", f], check=True)
        x = i * (w + pad); sheet.paste(Image.open(f), (x + pad - 4, 0)); dr.text((x + pad, h + 5), f"{t}s", fill="black")
        for u in range(0, int(vh) + 1, 100):
            y = round(u / vh * h); dr.line((x + pad - 14, y, x + pad - 5, y), fill="red"); dr.text((x, y - 5), str(u // 100), fill="red")
sheet.save(a.out, quality=88); print(a.out)
