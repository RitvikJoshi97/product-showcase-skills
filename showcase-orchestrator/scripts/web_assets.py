#!/usr/bin/env python3
"""Make web-ready assets from finished mockups and Rotato movies.

    python3 web_assets.py --out site-assets/ hero.png features/*.png clip.mp4 \\
        --alt hero.png="An invoice list on a MacBook" --sizes 640,1280,1920

Images (.png/.jpg/.webp):  <name>-<w>.webp for each size (never upscaled), a
    <name>-<w>.png fallback at the largest size (keeps transparency), and the
    intrinsic width/height for layout without shifts.
Movies (.mp4/.mov):        <name>.mp4 (H.264, no audio, faststart, yuv420p),
    <name>.webm (VP9), <name>-poster.webp (first frame, or --poster-time), and
    the duration. Transparent ProRes 4444 / HEVC-alpha input gets a VP9 WebM
    with alpha plus an H.264 MP4 flattened onto --video-bg.
UI clips (recorded product flows):  --ui --no-webm --crf 28 --video-width 1280 --play-once
    --ui encodes with -preset veryslow -tune animation (crisp text, ~550-950 KB for 12-25 s);
    --no-webm skips the WebM (for flat UI the MP4 was smaller); --play-once writes <name>-end.webp
    (the last frame, for reduced motion and phones) and play-once markup instead of a loop.
Writes manifest.json and snippets.html (<picture> and <video> markup).

Needs Pillow (pip install pillow) for images and ffmpeg/ffprobe for movies.
"""
import argparse
import html
import json
import os
import shutil
import subprocess
import sys

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}
VIDEO_EXT = {".mp4", ".mov", ".m4v"}


def kb(path):
    return f"{os.path.getsize(path) // 1024} KB"


def do_image(src, out, sizes, alt, quality, fallback_too=True):
    from PIL import Image
    name = os.path.splitext(os.path.basename(src))[0]
    im = Image.open(src)
    has_alpha = im.mode in ("RGBA", "LA") or "transparency" in im.info
    im = im.convert("RGBA" if has_alpha else "RGB")
    # Requested widths that fit, plus the image's own width when a larger one
    # was asked for (never upscale).
    widths = {w for w in sizes if w <= im.width}
    if max(sizes) > im.width or not widths:
        widths.add(im.width)
    widths = sorted(widths)
    variants = []
    for w in widths:
        h = round(im.height * w / im.width)
        resized = im if w == im.width else im.resize((w, h), Image.LANCZOS)
        path = os.path.join(out, f"{name}-{w}.webp")
        resized.save(path, "WEBP", quality=quality, method=6)
        variants.append({"width": w, "height": h, "webp": os.path.basename(path), "size": kb(path)})
    largest = widths[-1]
    if not fallback_too:
        print(f"  {name}: {', '.join(v['webp'] + ' ' + v['size'] for v in variants)}")
        return {"type": "image", "name": name, "alt": alt or "", "transparent": has_alpha, "variants": variants,
                "fallback": variants[-1]["webp"], "width": variants[-1]["width"], "height": variants[-1]["height"]}
    fallback = os.path.join(out, f"{name}-{largest}.{'png' if has_alpha else 'jpg'}")
    big = im if largest == im.width else im.resize((largest, round(im.height * largest / im.width)), Image.LANCZOS)
    if has_alpha:
        big.save(fallback, optimize=True)
    else:
        big.save(fallback, quality=88, optimize=True, progressive=True)
    print(f"  {name}: {', '.join(v['webp'] + ' ' + v['size'] for v in variants)}; fallback {kb(fallback)}")
    return {"type": "image", "name": name, "alt": alt or "", "transparent": has_alpha,
            "variants": variants, "fallback": os.path.basename(fallback),
            "width": variants[-1]["width"], "height": variants[-1]["height"]}


def probe(src):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,pix_fmt,codec_name:format=duration", "-of", "json", src],
                         capture_output=True, text=True, check=True)
    data = json.loads(out.stdout)
    stream = data["streams"][0]
    return stream, float(data["format"].get("duration", 0))


def do_video(src, out, alt, poster_time, max_width, video_bg, crf, ui=False, webm_too=True, end_still=False, drop=0):
    name = os.path.splitext(os.path.basename(src))[0]
    stream, duration = probe(src)
    # ProRes 4444 decodes with alpha (yuva444p...). ffmpeg can't read HEVC's
    # alpha layer, so export transparent Rotato movies as prores-alpha.
    alpha = (stream.get("pix_fmt") or "").startswith(("yuva", "rgba", "argb", "bgra", "ya"))
    scale = f"scale='min({max_width},iw)':-2:flags=lanczos"
    if drop:   # Rotato sometimes renders frame 0 before the screen media has loaded: a blank screen (and poster)
        scale = f"trim=start_frame={drop},setpts=PTS-STARTPTS," + scale
    mp4 = os.path.join(out, f"{name}.mp4")
    webm = os.path.join(out, f"{name}.webm")
    poster = os.path.join(out, f"{name}-poster.webp")
    ff = ["ffmpeg", "-y", "-v", "error", "-i", src]
    tune = ["-preset", "veryslow", "-tune", "animation"] if ui else ["-preset", "slow"]
    h264 = ["-an", "-c:v", "libx264", "-crf", str(crf)] + tune + ["-movflags", "+faststart", mp4]
    if alpha:  # MP4 can't carry alpha: flatten onto the page background
        graph = (f"color=c={video_bg}:s={stream['width']}x{stream['height']}[bg];"
                 f"[bg][0:v]overlay=shortest=1,{scale},format=yuv420p")
        subprocess.run(ff + ["-filter_complex", graph] + h264, check=True)
    else:
        subprocess.run(ff + ["-vf", f"{scale},format=yuv420p"] + h264, check=True)
    webm_too = webm_too or alpha   # only VP9 carries alpha
    if webm_too:
        subprocess.run(ff + ["-vf", f"{scale},format={'yuva420p' if alpha else 'yuv420p'}", "-an",
                             "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", str(crf + 8), "-row-mt", "1", webm], check=True)
    # The poster goes through PNG: not every ffmpeg build has a WebP encoder.
    poster_png = poster[:-5] + ".png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(poster_time), "-i", src, "-frames:v", "1",
                    "-vf", scale, poster_png], check=True)
    from PIL import Image
    Image.open(poster_png).save(poster, "WEBP", quality=85, method=6)
    os.remove(poster_png)
    end = None
    if end_still:   # the clip's last frame: what reduced-motion visitors and phones see
        end = os.path.join(out, f"{name}-end.webp")
        end_png = end[:-5] + ".png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-sseof", "-0.1", "-i", src, "-frames:v", "1", "-update", "1",
                        "-vf", scale, end_png], check=True)
        Image.open(end_png).save(end, "WEBP", quality=85, method=6)
        os.remove(end_png)
    encoded, _ = probe(mp4)
    print(f"  {name}: mp4 {kb(mp4)}" + (f", webm {kb(webm)}" if webm_too else "") + (" (alpha)" if alpha else "")
          + f", poster {kb(poster)}" + (f", end {kb(end)}" if end else "") + f", {duration:.1f}s")
    return {"type": "video", "name": name, "alt": alt or "", "transparent": alpha, "mp4": os.path.basename(mp4),
            "webm": os.path.basename(webm) if webm_too else None, "poster": os.path.basename(poster),
            "end": os.path.basename(end) if end else None, "play_once": end_still,
            "width": encoded["width"], "height": encoded["height"], "duration": round(duration, 2)}


def snippet(item, base, hero=False):
    alt = html.escape(item["alt"] or "", quote=True)
    # The hero is above the fold: load it at once; everything else lazily.
    loading = 'loading="eager" fetchpriority="high"' if hero else 'loading="lazy"'
    if item["type"] == "image":
        srcset = ", ".join(f"{base}{v['webp']} {v['width']}w" for v in item["variants"])
        return (f'<picture>\n  <source type="image/webp" srcset="{srcset}" sizes="(min-width: 1200px) 1100px, 92vw">\n'
                f'  <img src="{base}{item["fallback"]}" width="{item["width"]}" height="{item["height"]}"\n'
                f'       alt="{alt}" {loading} decoding="async">\n</picture>')
    webm = f'  <source src="{base}{item["webm"]}" type="video/webm">\n' if item.get("webm") else ""
    if item.get("play_once"):
        # Plays once when half in view (IntersectionObserver calls play()), stays on its last frame.
        # Under prefers-reduced-motion, and on phones if wanted, show the end still instead.
        return (f'<video class="clip" data-play-once width="{item["width"]}" height="{item["height"]}"\n'
                f'       poster="{base}{item["poster"]}" muted playsinline preload="metadata" aria-label="{alt}">\n'
                f'{webm}  <source src="{base}{item["mp4"]}" type="video/mp4">\n</video>\n'
                f'<img class="clip-still" src="{base}{item["end"]}" width="{item["width"]}" height="{item["height"]}" alt="{alt}" loading="lazy">')
    # Muted autoplay loops are allowed by browsers; honour reduced motion in CSS/JS.
    return (f'<video width="{item["width"]}" height="{item["height"]}" poster="{base}{item["poster"]}"\n'
            f'       autoplay muted loop playsinline preload="metadata" aria-label="{alt}">\n'
            f'{webm}  <source src="{base}{item["mp4"]}" type="video/mp4">\n</video>')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("inputs", nargs="+")
    p.add_argument("--out", required=True)
    p.add_argument("--sizes", default="640,1280,1920", help="image widths (default 640,1280,1920)")
    p.add_argument("--quality", type=int, default=86, help="WebP quality (default 86)")
    p.add_argument("--alt", action="append", default=[], help='file=alt text; repeat per file')
    p.add_argument("--poster-time", type=float, default=0, help="seconds into the movie for the poster")
    p.add_argument("--video-width", type=int, default=1920, help="max video width (default 1920)")
    p.add_argument("--video-bg", default="#ffffff", help="background for flattening transparent movies into MP4")
    p.add_argument("--crf", type=int, default=22, help="H.264 quality, lower is better (default 22)")
    p.add_argument("--ui", action="store_true", help="UI clips: -preset veryslow -tune animation")
    p.add_argument("--no-webm", action="store_true", help="MP4 only (unless the movie has alpha)")
    p.add_argument("--play-once", action="store_true", help="play-once clip markup, plus <name>-end.webp")
    p.add_argument("--drop-frames", type=int, help="drop this many frames at the start (default 1 with --play-once: "
                   "Rotato's frame 0 can show a blank screen)")
    p.add_argument("--base-url", default="", help="prefix for URLs in snippets.html, e.g. /assets/")
    p.add_argument("--no-fallback", action="store_true", help="WebP only, no PNG/JPG fallback (every current browser reads WebP)")
    p.add_argument("--hero", help="file name of the above-the-fold image (loaded eagerly, high priority)")
    args = p.parse_args()

    os.makedirs(args.out, exist_ok=True)
    alts = dict(a.split("=", 1) for a in args.alt)
    sizes = [int(s) for s in args.sizes.split(",")]
    items = []
    for src in args.inputs:
        ext = os.path.splitext(src)[1].lower()
        alt = alts.get(os.path.basename(src)) or alts.get(src)
        if ext in IMAGE_EXT:
            items.append(do_image(src, args.out, sizes, alt, args.quality, not args.no_fallback))
        elif ext in VIDEO_EXT:
            if not shutil.which("ffmpeg"):
                sys.exit("ffmpeg is needed for movies (brew install ffmpeg)")
            items.append(do_video(src, args.out, alt, args.poster_time, args.video_width, args.video_bg, args.crf,
                                  args.ui, not args.no_webm, args.play_once,
                                  args.drop_frames if args.drop_frames is not None else (1 if args.play_once else 0)))
        else:
            print(f"  skipping {src}: unsupported type")
    missing = [i["name"] for i in items if not i["alt"]]
    if missing:
        print(f"! no alt text for: {', '.join(missing)} (add --alt file=\"...\")")
    # Runs into the same folder add to the manifest (one run for laptop sizes, one for phone sizes...).
    manifest = os.path.join(args.out, "manifest.json")
    if os.path.exists(manifest):
        names = {i["name"] for i in items}
        items = [i for i in json.load(open(manifest)) if i["name"] not in names] + items
    with open(manifest, "w") as f:
        json.dump(items, f, indent=2)
    with open(os.path.join(args.out, "snippets.html"), "w") as f:
        hero = os.path.splitext(os.path.basename(args.hero))[0] if args.hero else None
        f.write("\n\n".join(snippet(i, args.base_url, i["name"] == hero) for i in items) + "\n")
    print(f"Wrote {len(items)} asset(s), manifest.json and snippets.html to {args.out}")


if __name__ == "__main__":
    main()
