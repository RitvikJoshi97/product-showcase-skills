"""List the still stretches in a recording, to choose where to cut (python3 -I pauses.py raw.mov [--min 0.8]).

Converts to constant 30 fps first (simctl recordings have a variable frame rate). Prints each stretch where nothing
on screen changes. Keep about 0.3 s either side of each tap and about 1.3 s on anything the viewer should read
(search results, a result), and cut the rest of each pause.
"""
import argparse, subprocess, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--min", type=float, default=0.8)
a = ap.parse_args()
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vf", "fps=30,scale=110:239,format=gray", "-f", "rawvideo", "-"],
                     capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 239, 110).astype(np.int16)
diff = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2)); start = None
for i, v in enumerate(list(diff) + [99]):
    if v < 0.15:
        start = i if start is None else start
    else:
        if start is not None and (i - start) / 30 >= a.min: print(f"still {start / 30:6.2f} - {i / 30:6.2f}  ({(i - start) / 30:.1f} s)")
        start = None
print(f"length {len(fr) / 30:.2f} s")
