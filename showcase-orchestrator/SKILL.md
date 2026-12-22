---
name: showcase-orchestrator
description: Produce finished, high-quality product visuals for a landing page, README or launch — hero device mockups, feature stills and play-once clips of the product being used — end to end, from understanding the product to web-optimised files and ready-to-paste markup. Use when asked to "make visuals/assets for our website", "create a hero image and feature clips", "showcase this app on the front page" or "update the screenshots everywhere". Coordinates feature-showcase-script, shot-director, rotato-screenshots and product-clips, and reviews every output.
---

# Showcase orchestrator

Runs the whole pipeline and owns the quality bar. The other skills do the parts:

| Stage | Skill | Output |
|---|---|---|
| Story per feature | `feature-showcase-script` | `showcase/<feature>-script.md` |
| Devices, shots, motion | `shot-director` | `showcase/shots.md` |
| Capture + render | `rotato-screenshots` (stills), `product-clips` (recorded clips) | mockup PNGs, MP4s, `.rotato` scenes |
| Web delivery | this skill, `scripts/web_assets.py` | WebP/PNG sizes, MP4+WebM+poster, `snippets.html`, `manifest.json` |

Work in a `showcase/` folder in the product repo (or where the user says). Keep
everything reproducible: seed data, capture configs, plans and scenes, not just
final pixels.

## 0. Preflight (about 2 minutes)

- `bash ../rotato-screenshots/scripts/rotato.sh --version`. Is Rotato installed? Note the version.
- Tools: Python 3 + Pillow, ffmpeg/ffprobe, Node + Playwright (web capture),
  Xcode simulators / adb (mobile). Report what's missing and the effect on the plan.
- Find the destination: the site's repo and asset folder, image component (Next.js
  `<Image>`, Astro `<Picture>`, plain `<picture>`), brand colours, page background
  colour, existing visuals to replace, and file-size budgets.
- Never touch the user's real app data: make a demo data set, and run the app against
  it in a separate data directory.

## 1. Brief (write it, don't wait for approval unless asked)

`showcase/brief.md`: product in one line, audience, the 3–5 features worth showing
(ranked), destinations and formats, look (light/dark, background, device colour),
and constraints. Infer from the repo, README, site and changelog. Ask only about a
real blocker (no way to run the app, conflicting brand direction).

Scope by destination:

- **README:** 1 hero still + 2 supporting stills (one dark mode).
- **Landing page:** hero (still + optional 6–12 s loop) + one still or play-once recorded clip per
  feature (3–5) + an optional social/OG image (1200×630).
- **Launch:** the above + a 15–30 s tour (see `feature-showcase-script` shapes).

## 2. Plan

1. Write a script per feature with `feature-showcase-script` (for stills, a one-beat
   "Moment" script is enough: thesis, state, caption).
2. Turn them into one `shots.md` with `shot-director`: devices, consistent camera
   and background across the set, capture specs, motion beats.
3. Build demo data and a capture config (`capture_web.mjs` JSON, simulator commands).

## 3. Produce

- **Capture** at the device's exact pixel size. Look at every capture, fix the app
  state or data, and recapture. Bad source can't be rescued later.
- **Stills:** `rotato-screenshots/scripts/mockup.py`, one scene per device and look.
  Every shot in a set goes through the same scene.
- **Video:** create a scene, write the composition plan (shot-director
  `references/motion.md` and Rotato's own docs), check cheap frames, then:
  ```bash
  rotato compose scene.rotato --plan plan.json --output clip.mp4 \
      --save-project clip.rotato --explain --preset movie-high --fps 30 --size 1080p
  ```
  Feature clips are recordings of the real flow, framed per moment and played once: follow the
  `product-clips` skill (recording, cutting, framing, two-phone stories).
  Use an **opaque background matching the page** for web video (transparent video
  needs HEVC-alpha for Safari and VP9-alpha for Chrome; avoid it unless essential).
  For one website section, prefer one short play-once clip over a long tour.
- **Web assets:**
  ```bash
  python3 -I scripts/web_assets.py --out public/showcase --base-url /showcase/ \
      --hero hero.png --alt hero.png="<what the image shows>" … \
      out/hero.png out/columns.png clips/hero-loop.mp4
  ```
  This writes WebP sizes (640/1280/1920, never upscaled) plus a PNG/JPG fallback,
  H.264 MP4 (faststart, no audio) + VP9 WebM + poster, `manifest.json` and
  `snippets.html`. For UI clips add `--ui --no-webm --crf 28 --video-width 1280` (MP4 alone was smaller
  and crisper; `--ui` is `-preset veryslow -tune animation`), and `--play-once` for the clip markup; several clips on a page play one at a time. Details and page integration are in `references/web-delivery.md`.

## 4. Review: the quality bar

Run `references/review-checklist.md` on every asset, looking at actual pixels at
1× and zoomed in, and watching every video at normal speed. Fix and re-render
anything that fails; don't ship "good enough" with a note. Common failures: blurry UI
text (wrong renderer), stretched screenshots (wrong capture size), mismatched cameras
in a set, private data, loops that jump, assets far over budget.

## 5. Deliver

- The files, placed in the site repo's asset folder when asked; otherwise in
  `showcase/out/web/`.
- `snippets.html` adapted to the site's framework (Next `<Image>`, Astro, plain HTML),
  with real alt text, intrinsic sizes, a lazy-loading policy, and reduced-motion handling.
- Sources: `showcase/` with brief, scripts, shots, seed data, capture configs, plans,
  `.rotato` scenes, so the set can be regenerated after the next UI change.
- A short summary: what was made (with sizes), where it goes, what was verified, and
  anything not verified (for example "video rhythm checked from frames only").

Commit, push or deploy only when the user asks.
