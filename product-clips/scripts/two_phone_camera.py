"""A camera across two phones side by side, for a story between two people (one shares, the other receives).

    python3 -I two_phone_camera.py left.mp4 right.mp4 marks.json out.mp4 --screen 705.2,565.2,1467.6,3187.6 \
        [--view 440x956] [--crop 300,500] [--size 1280x960] [--background "#F3F3F5"]

Rotato's CLI makes one-device scenes, so render each phone on its own (a static, straight-on "wide" shot on the same
background, 2:3 canvas, --size 8k gives 2880x4320) and let this script do the camera. --screen is the phone screen's
rectangle in those renders (px; measure with markers). --crop trims each render's left margin (left, right render)
to bring the phones closer.

marks.json: [{"t": s, "phone": "left" | "right" | "both", "box": {x, y, w, h} (points of the recorded viewport),
              "width": view width in screen widths (1.06 = close; 1.18 = a whole sheet), "cut": true (first only)}]
The view lands LEAD s before each mark's t after an ease-in-out move of --move s; "both" frames both phones whole.
Same rules as follow_plan.py: one framing per moment worth seeing, few and small zoom changes, end held on the payoff.
--end return: after --end-hold s on the result, ease back to the first mark's framing (both phones) and rest there;
the output stops --rest s later (pad the renders' screen media to cover it).
"""
import argparse, json, math, subprocess
import numpy as np
from PIL import Image

LEAD = 0.18
ap = argparse.ArgumentParser()
ap.add_argument("left"); ap.add_argument("right"); ap.add_argument("marks"); ap.add_argument("out")
ap.add_argument("--screen", required=True); ap.add_argument("--view", default="440x956"); ap.add_argument("--crop", default="300,500")
ap.add_argument("--size", default="1280x960"); ap.add_argument("--fps", type=int, default=30); ap.add_argument("--move", type=float, default=0.75)
ap.add_argument("--crf", type=int, default=14)
ap.add_argument("--end", choices=["hold", "return"], default="hold"); ap.add_argument("--end-hold", type=float, default=2.5)
ap.add_argument("--rest", type=float, default=0.6)
ap.add_argument("--drop", type=int, default=1, help="skip this many frames at the start of each render: Rotato sometimes "
                "draws frame 0 before the screen media has loaded (a blank white screen)")
a = ap.parse_args()
sx, sy, sw, sh = map(float, a.screen.split(",")); vw, vh = map(float, a.view.split("x"))
cl, cr = map(int, a.crop.split(",")); OW, OH = map(int, a.size.split("x")); AR = OH / OW

def probe(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height:format=duration", "-of", "json", f],
                       capture_output=True, text=True, check=True).stdout
    j = json.loads(o); s = j["streams"][0]; return s["width"], s["height"], float(j["format"]["duration"])
W, H, dur = probe(a.left)
offs = {"left": -cl, "right": (W - cl) - cr}            # x offset of each render's origin in the composite
CW = (W - cl) + (W - cr)

def rect(m):
    if m["phone"] == "both":
        w = CW; h = w * AR
        return (CW / 2, H / 2, max(w, H / AR))
    b = m["box"]; ox = offs[m["phone"]]
    cx = ox + sx + sw / 2
    cy = sy + (b["y"] + b["h"] / 2) / vh * sh
    w = m.get("width", 1.06) * sw; h = w * AR
    cy = min(max(cy, h / 2), H - h / 2)
    return (cx, cy, w)

marks = json.load(open(a.marks))
keys = []                                               # (start, end, from_rect, to_rect)
cur = rect(marks[0])
for m in marks[1:]:
    to = rect(m); end = m["t"] - LEAD; start = max(end - a.move, keys[-1][1] + 0.02 if keys else 0)
    keys.append((start, max(end, start + 0.2), cur, to)); cur = to

stop_at = None
if a.end == "return":
    back = keys[-1][1] + a.end_hold
    keys.append((back, back + 0.9, cur, rect(marks[0]))); stop_at = back + 0.9 + a.rest
    if stop_at > dur + 1e-3: raise SystemExit(f"renders are {dur:.2f} s but the clip needs {stop_at:.2f} s: pad the screen media")

def view_at(t):
    r = rect(marks[0])
    for s, e, f, to in keys:
        if t < s: return r
        if t <= e:
            k = (t - s) / (e - s); k = 0.5 - 0.5 * math.cos(math.pi * k)
            return (f[0] + (to[0] - f[0]) * k, f[1] + (to[1] - f[1]) * k, math.exp(math.log(f[2]) + (math.log(to[2]) - math.log(f[2])) * k))
        r = to
    return r

def dec(f):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=10**8)
L, R = dec(a.left), dec(a.right)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(a.fps), "-i", "-",
                        "-c:v", "libx264", "-crf", str(a.crf), "-preset", "slow", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
n = 0; fsz = W * H * 3
for _ in range(a.drop): L.stdout.read(fsz); R.stdout.read(fsz)
while True:
    lb, rb = L.stdout.read(fsz), R.stdout.read(fsz)
    if len(lb) < fsz or len(rb) < fsz or (stop_at and n / a.fps >= stop_at): break
    lf = np.frombuffer(lb, np.uint8).reshape(H, W, 3); rf = np.frombuffer(rb, np.uint8).reshape(H, W, 3)
    comp = np.concatenate([lf[:, cl:], rf[:, cr:]], axis=1)
    cx, cy, w = view_at(n / a.fps); h = w * AR
    x0, y0 = cx - w / 2, cy - h / 2
    im = Image.fromarray(comp)
    if x0 < 0 or y0 < 0 or x0 + w > CW or y0 + h > H:   # the view is bigger than the composite: pad with its edge colour
        bg = Image.new("RGB", (int(math.ceil(w)), int(math.ceil(h))), tuple(int(v) for v in comp[2, 2]))
        bg.paste(im, (int(-x0), int(-y0))); im = bg; x0 = y0 = 0
    im = im.resize((OW, OH), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))
    enc.stdin.write(im.tobytes()); n += 1
enc.stdin.close(); enc.wait(); L.terminate(); R.terminate()
print(n, "frames,", round(n / a.fps, 2), "s ->", a.out)
