"""Cut more dead time out of an edited recording and shift its framing marks to match.

    python3 -I trim_clip.py edited.mp4 marks.json out.mp4 out-marks.json --cut 9.6:12.4 --cut 15.0:16.2 [--pad 3.5]

Times are on edited.mp4's clock. Marks inside a cut move to the cut's start (and are reported). --pad writes
out-scene.mp4 too: out.mp4 plus that many seconds of its last frame, for Rotato's screen media (it must outlast the
plan). Use pauses.py on edited.mp4 to find what's still left to cut; keep ~0.3 s around taps and ~1.3 s on reading.
"""
import argparse, json, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("marks"); ap.add_argument("out"); ap.add_argument("out_marks")
ap.add_argument("--cut", action="append", default=[]); ap.add_argument("--pad", type=float, default=0)
a = ap.parse_args()
cuts = sorted(tuple(map(float, c.split(":"))) for c in a.cut)
dur = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", a.video],
                                      capture_output=True, text=True, check=True).stdout)["format"]["duration"])
keep, t = [], 0.0
for s, e in cuts:
    if s > t: keep.append((t, s))
    t = max(t, e)
keep.append((t, dur))
def shift(x):
    out = 0.0
    for s, e in keep:
        if x < s: return out
        if x <= e: return out + x - s
        out += e - s
    return out
sel = "+".join(f"between(t,{s:.3f},{e:.3f})" for s, e in keep)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", f"select='{sel}',setpts=N/30/TB", "-r", "30",
                "-c:v", "libx264", "-crf", "12", "-preset", "slow", "-pix_fmt", "yuv420p", a.out], check=True)
marks = json.load(open(a.marks))
for m in marks:
    t0 = m["t"]; m["t"] = round(shift(t0), 2)
    if any(s < t0 < e for s, e in cuts): print(f"  {m.get('label')}: {t0} was inside a cut, now {m['t']}")
json.dump(marks, open(a.out_marks, "w"), indent=1)
new = sum(e - s for s, e in keep)
if a.pad:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.out, "-vf", f"tpad=stop_mode=clone:stop_duration={a.pad}", "-c:v", "libx264",
                    "-crf", "12", "-preset", "slow", "-pix_fmt", "yuv420p", a.out.replace(".mp4", "-scene.mp4")], check=True)
print(f"{dur:.2f} s -> {new:.2f} s ({a.out})")
