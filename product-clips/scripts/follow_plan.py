"""Write a Rotato camera plan for a screen recording from its framing marks.

    python3 -I follow_plan.py marks.json recording.mp4 plan.json --view 440x956 \
        --screen 0.3724,0.1308,0.2548,0.7378 --aspect 4:3 [--size 0.36] [--project scene.rotato]

The camera (owner-approved, see ../references/camera.md): one framing per moment worth seeing, zooms in a narrow
readable band, a slide (0.75 s, eased) between framings that lands just before each moment, the last framing held to
the end. Plays once.

marks.json: a list of framing marks, in time order:
  {"label", "t" (s on the recording's clock), "box": {x, y, w, h} (CSS px / points of the recorded viewport),
   optional "size" (this framing's zoom; default --size), optional "follow": s (a drag: the camera moves with it,
   starting at t), optional "payoff": true (the last framing; a slightly slower 0.9 s move; on the mark or its box)}
The first mark is the opening (a cut at 0, usually a little wider than the rest). Marks need not be taps: add one for
each screen event worth seeing (a sheet rising, results arriving) with a box around the whole thing that matters.

--screen: where the recorded viewport sits in Rotato's canvas (normalized; the scene's 16:9 unless --aspect), measured
from a wide frame with red markers (../shot-director/references/devices.md has the measured values). --background
defaults to #F3F3F5: pass the page's colour. With --project this script calls Rotato (inspect): hold any shared lock. --size is Rotato's close_up region
size (normalized canvas); Rotato shows about --seen (0.75) of it. Check every framing with check_plan.py.

--end (default widen) sets where the clip comes to rest (it stays on its last frame while other clips on the page play):
  hold    stay on the result (the last framing; a clip alone on a page);
  return  hold the result --end-hold s, then ease back to the opening framing (the result still on screen): the clip
          rests framed as it began, so a grid of cards at rest looks consistent;
  widen   the same, but back out to the opening's zoom centred on the result (when the screen has moved on since the
          opening, e.g. a list that scrolled, so the opening framing would cut the result off);
  A last mark with "rest": true (no "t" needed) overrides both: the clip settles on that framing, e.g. the whole
  result card or list with clean edges, which reads better at rest than a crop through text.
  start   (post) use end_frame.py on the rendered clip to crossfade back to its first frame.
With return, the screen media must run past the clip's end: pad it (edit_recording.py --hold-end).

--per-step reproduces the older style (close up per step, pull out to the whole device on every screen change), which
the owner found hard to follow; keep it only to regenerate old clips.
"""
import argparse
import json
import os
import subprocess

LEAD = 0.18                                          # land this long before the moment
PAN, OUT, IN, PAYOFF = 0.75, 0.6, 0.75, 0.9          # move durations (s): unhurried but brisk (owner feedback)
ROTATO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "rotato-screenshots", "scripts", "rotato.sh")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("marks"); ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--view", required=True, help="recorded viewport, CSS px / points, e.g. 440x956")
    ap.add_argument("--status", type=float, default=0, help="px padded above the viewport (a status bar)")
    ap.add_argument("--screen", required=True, help="x,y,w,h of the viewport in the wide frame (normalized)")
    ap.add_argument("--size", type=float, default=0.36, help="default zoom (close_up region size)")
    ap.add_argument("--seen", type=float, default=0.75, help="fraction of the region Rotato actually shows")
    ap.add_argument("--roll", type=float, default=0, help="camera roll, e.g. 90 for a landscape iPad")
    ap.add_argument("--background", default="#F3F3F5")
    ap.add_argument("--aspect", help='canvas shape, e.g. "4:3" for a phone in a card')
    ap.add_argument("--project", help="the scene: its lid animations are deleted so a laptop is open from frame 0")
    ap.add_argument("--per-step", action="store_true", help="the older style (see above)")
    ap.add_argument("--end", choices=["hold", "return", "widen"], default="widen", help="where the clip rests (see above)")
    ap.add_argument("--end-hold", type=float, default=2.5, help="with --end return: seconds on the result first")
    ap.add_argument("--rest", type=float, default=0.6, help="with --end return: seconds at rest after returning")
    a = ap.parse_args()
    vw, vh = (float(n) for n in a.view.split("x"))
    sx, sy, sw, sh = (float(n) for n in a.screen.split(","))
    move = {"type": "orbit", "roll_degrees": a.roll} if a.roll else None

    def to_canvas(x, y):
        return sx + x / vw * sw, sy + (y + a.status) / (vh + a.status) * sh

    def region(box, size):
        seen = a.seen * size
        cx, cy = to_canvas(box["x"] + box["w"] / 2, box["y"] + box["h"] / 2)
        # keep the view on the screen; a view bigger than the screen is centred on it
        cx = min(max(cx, sx + seen / 2), sx + sw - seen / 2) if seen < sw else sx + sw / 2
        cy = min(max(cy, sy + seen / 2), sy + sh - seen / 2) if seen < sh else sy + sh / 2
        return {"x": round(cx - size / 2, 4), "y": round(cy - size / 2, 4), "width": size, "height": size}

    def shot(**kw):
        if move: kw["camera_move"] = move
        return kw

    def framing(m, transition, easing, size=None):
        s = shot(subject={"frame_region": region(m["box"], size or m.get("size") or a.size)}, framing="close_up",
                 padding=0.04, maximum_zoom=6, transition=transition,
                 focus={"id": m["label"].replace(" ", "-"), **({} if transition == "cut" else {"entry": "continue_motion"})})
        if easing: s["easing"] = easing
        return s

    def whole_device(transition):
        return shot(subject="device", framing="wide", transition=transition, easing="In Out Sine",
                    focus={"id": "device", "screen_point": {"x": 0.5, "y": 0.5}, **({} if transition == "cut" else {"entry": "redirect"})})

    marks = [m for m in json.load(open(a.marks)) if "box" in m]
    rest_mark = marks.pop() if marks and marks[-1].get("rest") else None   # an explicit resting framing
    for m in marks:   # "payoff" may sit on the mark (as the template and edit_recording write it) or on its box
        if m.get("payoff"): m["box"] = dict(m["box"], payoff=True)
    length = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.video],
                                  capture_output=True, text=True, check=True).stdout)
    moves = []

    def add(start, duration, s):
        prev_end = moves[-1][0] + moves[-1][1] if moves else 0.0
        moves.append((max(start, prev_end + 0.02), duration, s))

    if not a.per_step:
        moves.append((0.0, 1 / 600, framing(marks[0], "cut", None)))
        for m in marks[1:]:
            d = PAYOFF if m["box"].get("payoff") else PAN
            s = framing(m, "reframe", "In Out Sine")   # reframe: a "pan" between close-ups once moved the wrong way
            if m.get("follow"): add(m["t"], m["follow"], s)
            else: add(m["t"] - LEAD - d, d, s)
    else:
        moves.append((0.0, 1 / 600, whole_device("cut")))
        for i, m in enumerate(marks):
            payoff = m["box"].get("payoff", False)
            if i == 0:
                add(m["t"] - LEAD - IN, IN, framing(m, "reframe", "Out Sine", a.size)); continue
            prev = marks[i - 1]
            if m.get("follow"):
                add(m["t"], m["follow"], framing(m, "pan", "In Out Sine", a.size))
            elif m.get("screen") != prev.get("screen"):
                add(prev["t"] + 0.3, OUT, whole_device("reframe"))
                add(m["t"] - LEAD - IN, PAYOFF if payoff else IN, framing(m, "reframe", "Out Sine", a.size))
            else:
                d = PAYOFF if payoff else PAN
                add(m["t"] - LEAD - d, d, framing(m, "pan", "In Out Sine", a.size))

    end_at = length
    if a.end in ("return", "widen") and not a.per_step:
        back = moves[-1][0] + moves[-1][1] + a.end_hold
        rest = dict(rest_mark, label="rest") if rest_mark else dict(marks[0], label="rest") if a.end == "return" else \
            dict(marks[-1], label="rest", size=marks[0].get("size") or a.size, box={k: v for k, v in marks[-1]["box"].items() if k != "payoff"})
        add(back, PAYOFF, framing(rest, "reframe", "In Out Sine"))
        end_at = moves[-1][0] + PAYOFF + a.rest
        if end_at > length + 1e-3:
            raise SystemExit(f"the clip now ends at {end_at:.2f} s but the recording is {length:.2f} s: pad it "
                             f"(edit_recording.py --hold-end {end_at - length + 0.2:.1f}) and pass the padded video")
    shots = []
    for i, (start, duration, s) in enumerate(moves):
        nxt = moves[i + 1][0] if i + 1 < len(moves) else end_at
        if s["transition"] != "cut": s["move_duration"] = round(duration, 3)
        else: s.pop("easing", None)
        s["hold"] = round(max(0.0, nxt - start - duration), 3)
        shots.append(s)
    ops = []
    if a.project:
        info = json.loads(subprocess.run(["bash", ROTATO, "inspect", a.project, "--json"], capture_output=True, text=True, check=True).stdout)
        lids = [x["id"] for x in info.get("animations", []) if x.get("track") == "device.lid"]
        if lids: ops.append({"type": "animation.delete", "animation_ids": lids})
    scene = {"type": "scene.configure", "background": a.background, "screen_reflections": True}
    if a.aspect: scene["canvas_aspect_ratio"] = a.aspect
    ops += [scene, {"type": "shot_sequence", "start": 0, "shots": shots}]
    total = sum(s.get("move_duration", 1 / 600) + s["hold"] for s in shots)
    json.dump({"version": 1, "duration": round(total + 0.05, 3), "operations": ops}, open(a.out, "w"), indent=1)
    print(f"{len(shots)} shots, {round(total + 0.05, 2)} s -> {a.out}")
    for start, duration, s in moves:
        print(f"  {start:6.2f}s {s['transition']:7s} {s['framing']:9s} {s['focus']['id']}")


if __name__ == "__main__":
    main()
