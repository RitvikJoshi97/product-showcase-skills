"""Make a rendered clip come to rest on its own first frame: after the result, crossfade back to the opening.

    python3 -I end_frame.py clip.mp4 out.mp4 [--hold 2.5] [--fade 0.6] [--rest 0.6]

Keeps the clip up to the result (all of it, or up to --cut s), then crossfades over --fade s to the clip's first frame
and rests there --rest s. The clip then sits on the page exactly as it began (its poster), like the cards around it.
For a camera return instead (the result stays on screen, framed as it began), use follow_plan.py --end return.
"""
import argparse, json, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("clip"); ap.add_argument("out")
ap.add_argument("--cut", type=float, help="end of the result hold (default: the clip's end)")
ap.add_argument("--fade", type=float, default=0.6); ap.add_argument("--rest", type=float, default=0.6)
a = ap.parse_args()
dur = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", a.clip],
                                      capture_output=True, text=True, check=True).stdout)["format"]["duration"])
cut = min(a.cut or dur, dur)
graph = (f"[0:v]trim=0:{cut},setpts=PTS-STARTPTS[main];"
         f"[0:v]trim=0:0.04,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={a.fade + a.rest}[first];"
         f"[main][first]xfade=transition=fade:duration={a.fade}:offset={cut - a.fade:.3f},format=yuv420p[v]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.clip, "-filter_complex", graph, "-map", "[v]", "-an",
                "-c:v", "libx264", "-crf", "14", "-preset", "slow", a.out], check=True)
print(f"{a.out}: result until {cut - a.fade:.2f} s, then the first frame (ends at {cut + a.rest:.2f} s)")
