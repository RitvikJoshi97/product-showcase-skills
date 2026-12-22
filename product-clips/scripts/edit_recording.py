"""Edit a raw screen recording (iOS simulator: simctl recordVideo) for follow_plan.py.

    python3 -I edit_recording.py clip/ 0.57:10.0 12.9:26.4 [--payoff-at 23.7] [--size 1320x2868] [--scale 3]

clip/ holds raw.mov, rec-start.txt (wall time when simctl printed "Recording started") and marks.json (from the
driving UI test: label, screen, wall, box in points, optional tap/payoff). It writes:
  - edited.mp4: constant 30 fps (simctl records a variable frame rate: never seek or cut the raw file), only the
    kept segments (record-clock seconds; cut long waits such as an AI step's spinner), with a fading ring drawn at
    each tap (a tap lands about --tap-delay s after its mark);
  - marks-edited.json: the marks on edited.mp4's clock ("t"), as a starting point for framing marks (their boxes
    are the tapped element, often one line tall: framing boxes should cover what the viewer must see);
--payoff-at is on the RECORD clock (raw seconds, like the segments). Segments and marks are record-clock too.
  - with --hold-end S, the last frame is held S s longer (time the camera plan from edited.mp4);
  - edited-scene.mp4: edited.mp4 plus --scene-pad s of its last frame. Give THIS to `rotato create`: when the screen
    media ends with the composition, Rotato shows the phone's home screen for the last frames.
Keep the last segment before the recording's final still stretch: when recording stops, simctl stamps its last
frame (often the home screen, after the test quits the app) straight after the last real change. Use pauses.py to
see where the still stretches are.
"""
import argparse, json, subprocess, numpy as np
from PIL import Image, ImageDraw
ap = argparse.ArgumentParser(); ap.add_argument("dir"); ap.add_argument("segments", nargs="+")
ap.add_argument("--payoff-at", type=float); ap.add_argument("--tap-delay", type=float, default=0.45)
ap.add_argument("--size", default="1320x2868"); ap.add_argument("--scale", type=float, default=3)
ap.add_argument("--hold-end", type=float, default=0.0); ap.add_argument("--scene-pad", type=float, default=1.5)
a = ap.parse_args(); d = a.dir.rstrip("/")
segs = [tuple(map(float, s.split(":"))) for s in a.segments]
rec0 = float(open(f"{d}/rec-start.txt").read())
def edited(t):            # record clock -> edited clock (None if cut)
    out = 0.0
    for s, e in segs:
        if t < s: return out if out > 0 else 0.0
        if t <= e: return out + t - s
        out += e - s
    return out
marks = []
for m in json.load(open(f"{d}/marks.json")):
    t = m["wall"] - rec0
    if m.get("payoff") and a.payoff_at: t = a.payoff_at
    m2 = {k: v for k, v in m.items() if k != "wall"}; m2["t"] = round(edited(t), 2); m2["rec"] = round(t, 2)
    marks.append(m2)
json.dump(marks, open(f"{d}/marks-edited.json", "w"), indent=1)
taps = [(edited(m["rec"] + a.tap_delay), m["box"]) for m in marks if m.get("tap") and "box" in m]
W, H = map(int, a.size.split("x")); FPS, SC = 30, a.scale
sel = "+".join(f"between(t,{s},{e})" for s, e in segs)
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{d}/raw.mov", "-vf", f"fps={FPS},select='{sel}',setpts=N/{FPS}/TB",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "12", "-preset", "slow", "-pix_fmt", "yuv420p", f"{d}/edited.mp4"], stdin=subprocess.PIPE)
n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = n / FPS; n += 1
    live = [(t - tt, b) for tt, b in taps if 0 <= t - tt < 0.5]
    if live:
        im = Image.frombuffer("RGB", (W, H), buf).convert("RGBA"); ov = Image.new("RGBA", (W, H)); dr = ImageDraw.Draw(ov)
        for age, b in live:
            k = age / 0.5; cx, cy = (b["x"] + b["w"] / 2) * SC, (b["y"] + b["h"] / 2) * SC
            r = (16 + 22 * k) * SC; al = int(200 * (1 - k) ** 1.3)
            dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(30, 90, 50, al // 3), outline=(255, 255, 255, al), width=int(2.5 * SC))
        buf = Image.alpha_composite(im, ov).convert("RGB").tobytes()
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); dec.wait()
def pad(src, dst, secs):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", f"tpad=stop_mode=clone:stop_duration={secs}", "-c:v", "libx264",
                    "-crf", "12", "-preset", "slow", "-pix_fmt", "yuv420p", dst], check=True)
if a.hold_end > 0:
    pad(f"{d}/edited.mp4", f"{d}/edited-held.mp4", a.hold_end); __import__("os").replace(f"{d}/edited-held.mp4", f"{d}/edited.mp4")
pad(f"{d}/edited.mp4", f"{d}/edited-scene.mp4", a.scene_pad)
print(n, "frames,", round(n / FPS + a.hold_end, 2), "s;", len(taps), "taps; scene media: edited-scene.mp4")
for m in marks:
    inside = any(s <= m["rec"] <= e for s, e in segs) or m["rec"] < segs[0][0]
    print(f"  {m['t']:6.2f}  {m['label']:16s} {m.get('screen', '')}" + ("" if inside else "   (was inside a cut: moved to the next segment's start)"))
