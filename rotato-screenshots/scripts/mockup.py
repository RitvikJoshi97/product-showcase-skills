#!/usr/bin/env python3
"""Turn screenshots into finished device-mockup images with Rotato.

    python3 scripts/mockup.py --device "MacBook Pro M3 14-inch" --out out/ \\
        shots/board-light.png shots/board-dark.png shots/details.png

For each screenshot this writes:
    out/<name>.png       trimmed, padded, resized for the web (transparent PNG)
    out/<name>.webp      the same as WebP (with --webp)
    out/raw/<name>.png   Rotato's untouched render
and once:
    out/still.rotato     the editable scene, for tweaks in the Rotato app

Steps (all through Rotato's own CLI, never the GUI):
  1. create a scene for the device with the first screenshot;
  2. delete the scene's default animations (the laptop lid closes, etc.) and
     set background, reflections and canvas shape, saved as still.rotato;
  3. render every screenshot into that scene with --screen-media;
  4. trim the empty margins and resize with Pillow.

The default renderer is "realtime": Rotato's path tracers denoise away small
UI text. Render at 4k and scale down for crisp results.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROTATO = os.path.join(HERE, "rotato.sh")


def run(*args, quiet=False):
    result = subprocess.run([ROTATO, *args], capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"rotato {' '.join(args[:2])} failed:\n{result.stdout}{result.stderr}")
    if not quiet and result.stdout.strip():
        print("   " + result.stdout.strip().splitlines()[-1])
    return result.stdout


def finish(raw_path, out_path, width, pad, webp):
    """Transparent renders: trim the empty margins and pad evenly. Renders on a
    coloured background keep their canvas (its shape and the device's shadow
    are part of the design). Then resize, and optionally write WebP."""
    try:
        from PIL import Image
    except ImportError:
        print("   (Pillow isn't installed: pip install pillow. Keeping the raw render.)")
        return
    im = Image.open(raw_path).convert("RGBA")
    if im.getchannel("A").getextrema()[0] < 255:
        bbox = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
        if bbox:
            im = im.crop(bbox)
        margin = round(im.width * pad)
        canvas = Image.new("RGBA", (im.width + 2 * margin, im.height + 2 * margin), (0, 0, 0, 0))
        canvas.paste(im, (margin, margin), im)
    else:
        canvas = im.convert("RGB")
    if width and canvas.width > width:
        canvas = canvas.resize((width, round(canvas.height * width / canvas.width)), Image.LANCZOS)
    canvas.save(out_path, optimize=True)
    line = f"   {out_path}  {canvas.width}x{canvas.height}  {os.path.getsize(out_path) // 1024} KB"
    if webp:
        webp_path = os.path.splitext(out_path)[0] + ".webp"
        canvas.save(webp_path, "WEBP", quality=88, method=6)
        line += f"  (+ .webp {os.path.getsize(webp_path) // 1024} KB)"
    print(line)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("screenshots", nargs="+", help="PNG/JPG screenshots, ideally at the device's exact screen size")
    p.add_argument("--device", required=True, help='exact Rotato device name, e.g. "iPhone 17 Pro Max"')
    p.add_argument("--out", required=True, help="output folder")
    p.add_argument("--project", help="reuse an existing .rotato scene instead of creating one "
                   "(e.g. one framed by hand in Rotato); it is never modified")
    p.add_argument("--background", default="transparent", help='"transparent" (default) or #RRGGBB / #RRGGBBAA')
    p.add_argument("--aspect", help='canvas shape, e.g. "16:9", "4:3", "1:1", "4:5"')
    p.add_argument("--no-reflections", action="store_true", help="turn off screen reflections")
    p.add_argument("--keep-animations", action="store_true", help="keep the scene's default animation")
    p.add_argument("--camera", help="a composition plan that poses the camera (e.g. a close-up shot_sequence); "
                   "stills are then taken with `frame` at --time, because `render` ignores camera moves")
    p.add_argument("--time", type=float, default=0.5, help="with --camera: the moment to take (default 0.5 s)")
    p.add_argument("--size", default="4k", choices=["720p", "1080p", "2k", "4k", "8k"], help="render size (default 4k)")
    p.add_argument("--renderer", default="realtime", choices=["realtime", "pathtracing", "cycles"])
    p.add_argument("--quality", default="high", help="still quality for path tracers: low|medium|high|xhigh")
    p.add_argument("--width", type=int, default=1800, help="final width in px (0 = keep render size)")
    p.add_argument("--pad", type=float, default=0.02, help="transparent renders: padding around the device, fraction of width")
    p.add_argument("--webp", action="store_true", help="also write .webp files")
    p.add_argument("--no-trim", action="store_true", help="keep Rotato's raw render only (no trimming or resizing)")
    args = p.parse_args()

    shots = [os.path.abspath(s) for s in args.screenshots]
    for s in shots:
        if not os.path.exists(s):
            sys.exit(f"not found: {s}")
    out = os.path.abspath(args.out)
    os.makedirs(os.path.join(out, "raw"), exist_ok=True)
    still = os.path.join(out, "still.rotato")

    with tempfile.TemporaryDirectory() as work:
        source = os.path.abspath(args.project) if args.project else os.path.join(work, "source.rotato")
        if not args.project:
            print(f"1. Creating a {args.device} scene")
            run("create", source, "--device", args.device, "--screen-media", shots[0], "--timeout", "900")
        info = json.loads(run("inspect", source, "--json", quiet=True))
        for dev in info.get("devices", []):
            screen = dev.get("screen") or {}
            print(f"   screen is {screen.get('width')} x {screen.get('height')} px")

        operations = []
        ids = [a["id"] for a in info.get("animations", [])]
        if ids and not args.keep_animations:
            operations.append({"type": "animation.delete", "animation_ids": ids})
        scene = {"type": "scene.configure", "background": args.background,
                 "screen_reflections": not args.no_reflections}
        if args.aspect:
            scene["canvas_aspect_ratio"] = args.aspect
        operations.append(scene)
        plan = os.path.join(work, "still-plan.json")
        with open(plan, "w") as f:
            json.dump({"version": 1, "duration": 1, "operations": operations}, f, indent=2)

        print("2. Making a still scene (no animation, background "
              f"{args.background}{', ' + args.aspect if args.aspect else ''})")
        run("compose", source, "--plan", plan, "--output", os.path.join(work, "still.mp4"),
            "--save-project", still, "--timeout", "900")

    if args.camera:
        posed = os.path.join(out, "posed.rotato")
        print(f"2b. Posing the camera with {os.path.basename(args.camera)}")
        with tempfile.TemporaryDirectory() as work:
            run("compose", still, "--plan", os.path.abspath(args.camera), "--output", os.path.join(work, "posed.mp4"),
                "--save-project", posed, "--timeout", "900")
    print(f"3. Rendering {len(shots)} shot(s) at {args.size if not args.camera else 'native size'}"
          f" with the {args.renderer if not args.camera else 'frame'} renderer")
    for shot in shots:
        name = os.path.splitext(os.path.basename(shot))[0]
        raw = os.path.join(out, "raw", name + ".png")
        if args.camera:
            # `render` takes the scene at rest and ignores camera moves; `frame` evaluates the timeline.
            cmd = ["frame", posed, "--screen-media", shot, "--time", str(args.time), "--max-width", "0", "--output", raw]
        else:
            cmd = ["render", still, "--screen-media", shot, "--output", raw, "--size", args.size,
                   "--renderer", args.renderer, "--timeout", "1800"]
            if args.renderer != "realtime":
                cmd += ["--still-quality", args.quality]
        run(*cmd)
        if args.no_trim:
            continue
        finish(raw, os.path.join(out, name + ".png"), args.width, args.pad, args.webp)

    print(f"Done. Editable scene: {still}")


if __name__ == "__main__":
    main()
