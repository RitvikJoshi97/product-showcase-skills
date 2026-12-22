"""Render one frame per framing mark (just after the camera lands) and lay them out, to check nothing key is cut off.

    python3 -I check_plan.py scene.rotato plan.json marks.json out.jpg [--after 0.5]

Look at every frame: the thing the mark is about must be fully in frame and readable. Then render the clip.
Needs the scene first (rotato create … --screen-media edited-scene.mp4). Calls Rotato (frames): hold any shared lock.
"""
import argparse, json, os, subprocess, tempfile, glob
from PIL import Image, ImageDraw
ROTATO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "rotato-screenshots", "scripts", "rotato.sh")
ap = argparse.ArgumentParser(); ap.add_argument("scene"); ap.add_argument("plan"); ap.add_argument("marks"); ap.add_argument("out")
ap.add_argument("--after", type=float, default=0.5); ap.add_argument("--width", type=int, default=360)
a = ap.parse_args()
marks = [m for m in json.load(open(a.marks)) if "box" in m]
dur = json.load(open(a.plan))["duration"]
ts = [round(dur - 0.1, 2) if m.get("rest") else round(min(m["t"] + a.after, dur - 0.05), 2) for m in marks]   # rest: the last frame
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(["bash", ROTATO, "frames", a.scene, "--plan", a.plan, "--times", ",".join(map(str, ts)), "--output-dir", tmp],
                   check=True, capture_output=True)
    fs = sorted(glob.glob(os.path.join(tmp, "frame-*.png")))
    first = Image.open(fs[0]); w = a.width; h = round(first.height * w / first.width); cols = min(5, len(fs))
    sheet = Image.new("RGB", ((w + 6) * cols, (h + 20) * -(-len(fs) // cols)), "white"); dr = ImageDraw.Draw(sheet)
    for i, (f, m, t) in enumerate(zip(fs, marks, ts)):
        x, y = (i % cols) * (w + 6), (i // cols) * (h + 20)
        sheet.paste(Image.open(f).convert("RGB").resize((w, h)), (x, y)); dr.text((x + 4, y + h + 4), f"{t}s {m['label']} ({m.get('size', '')})", fill="black")
sheet.save(a.out, quality=86); print(a.out)
