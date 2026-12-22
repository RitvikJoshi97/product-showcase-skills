---
name: rotato-screenshots
description: Turn app or website screenshots into polished 3D device mockups (MacBook, iPhone, iPad, Android, Watch…) with Rotato, from the command line. Use when someone wants "nicer screenshots", device shots, mockups, hero images or square feature tiles for a README, website, App Store or launch post and Rotato is installed. Covers capturing screenshots at the device's exact screen size, close-up and tile framings, combining two devices in one hero, rendering crisp stills, and handing back an editable .rotato scene. For video of the product being used, use product-clips.
---

# Device mockups with Rotato

Rotato (rotato.app) is a macOS app that renders screenshots or screen recordings
inside 3D device models. It ships a CLI and agent docs inside the app bundle; this
skill wraps them with a tested workflow for **stills**. Everything runs through the
CLI. Never drive Rotato's GUI with clicks or Computer Use.

Scripts (in `scripts/`, run with `python3 -I` / `bash`):

| Script | What it does |
|---|---|
| `rotato.sh` | Runs Rotato's bundled CLI from wherever the app is installed (it isn't on PATH). |
| `device_info.py "<device>"` | Prints the device's exact screen size in px and the matching browser viewport. |
| `capture_web.mjs shots.json out/` | Playwright: captures web/desktop-app screens at that exact size, with steps (click, press, theme…). |
| `mockup.py --device … --out … shots…` | Screenshots → finished mockups: still scene, render, trim, resize, optional WebP. |

Clip scripts (camera plans, recording edits, templates) are in `../product-clips/`.

## Workflow

1. **Check Rotato.** `bash scripts/rotato.sh --version`. If it fails, Rotato isn't
   installed: say so and stop. Rotato's own docs are version-matched:
   `bash scripts/rotato.sh skill show [composition-plan-reference|…]`. They are the
   authority when this file and the installed version disagree.
2. **Pick the device** (see `shot-director` for how to choose). Get its exact name
   (see *Device names*) and its screen size:
   `python3 -I scripts/device_info.py "MacBook Pro M3 14-inch"`.
   Verified on Rotato 162.1: MacBook Pro M3 14-inch is 3024×1964 (1512×982 CSS at 2×),
   iPhone 17 Pro Max is 1320×2868 (440×956 CSS at 3×), iPad Pro 11 is 1668×2388 upright
   (landscape: see `shot-director/references/devices.md`). Choose the device the product is
   actually used on; the repo often says (screenshot scripts, README, help text).
3. **Capture screenshots at exactly that size.** Rotato stretches media to fill the
   screen. A screenshot of the wrong shape is distorted, not letterboxed.
   - Web app, site, or desktop app with a dev server (Wails, Tauri, Electron):
     `capture_web.mjs` with `screen` and `scale` from step 2.
   - iOS simulator / Android emulator / native macOS: see
     `shot-director/references/capture.md`.
   - Use curated demo data, never someone's real data. Make it believable: real-sounding
     names, dates relative to today, a few overdue items, varied lengths. Close
     popovers and hide the cursor (move the mouse to a corner).
   - Look at every screenshot before rendering. Fix anything odd in the app first:
     a clean source beats any amount of 3D polish.
4. **Render:**
   ```bash
   python3 -I scripts/mockup.py --device "MacBook Pro M3 14-inch" --out out/ --webp \
       shots/board-light.png shots/board-dark.png shots/details.png
   ```
   Options: `--background "#F4F1EA"` (default transparent), `--aspect 4:5` (canvas shape;
   needs a background colour to show), `--no-reflections`, `--width 1800` (final width),
   `--size 4k`, `--project my.rotato` (reuse a scene you framed by hand in Rotato), and
   `--camera plan.json --pad 0` for a posed shot such as a close-up (see *Close-ups* below).
5. **Review the actual pixels** at full size and zoomed into small text (crop with
   Pillow and look). Check: text is sharp, nothing stretched, the shot fills the
   screen, there's nothing private in the image, and light and dark variants match.
6. **Deliver** the finished PNG/WebP files *and* `out/still.rotato`, the editable scene.
   For a README: transparent PNG about 1800 px wide, 0.5–0.6 MB each. For websites,
   hand the files to `showcase-orchestrator`, which writes responsive WebP and markup.

## Hard-won rules (Rotato 162.1)

- **The CLI isn't on PATH.** It's `Rotato.app/Contents/Resources/rotato`. Use `scripts/rotato.sh`.
- **There's no "list devices" command in the CLI.** See *Device names*.
- **Default scenes are animated.** A new MacBook scene has two `device.lid` animations, 0–0.39 s
  and 0.39–3.42 s (Rotato 162.1), so the lid is moving for the first 3.4 s, and `render` takes the
  scene as saved. Delete both, for stills and clips alike: `mockup.py` does it for stills (and saves
  `still.rotato`), `follow_plan.py --project` for clips. Doing it by hand: `inspect --json`, then a plan with
  `animation.delete` plus `scene.configure`, then `compose … --save-project still.rotato`.
- **Use the `realtime` renderer for UI.** `pathtracing` and `cycles` denoise away small
  text and thin lines (card descriptions turned to mush). Render realtime at 4k and
  downscale with Lanczos. Path tracing is only worth it for hero shots with large text,
  checked zoomed in.
- **Mac devices put the screenshot in a macOS desktop**, with wallpaper, a "Finder" menu
  bar and the Dock, and the app as a window. That reads as a real Mac and is usually
  good. The CLI can't turn it off or change the clock; that's done in the Rotato app
  on the saved project. But it makes the app **smaller** than the screen. On a web page a
  laptop mockup is shown about 500–600 px wide, so a UI laid out at 1512 CSS px becomes
  unreadable. Capture the app at a **smaller CSS viewport and a higher scale**:
  1008×655 CSS at 3× still gives 3024 px wide (crop the 1965th row), with UI 1.5× larger. Then
  use a close-up for feature shots.
- **`render` ignores camera moves.** It renders the scene at rest. For a posed still,
  compose the camera plan into a saved project and take the picture with
  `rotato frame posed.rotato --screen-media shot.png --time 0.5 --max-width 0 --output x.png`
  (full resolution). `mockup.py --camera plan.json` does this.
- **A cut takes 1/600 s.** A plan whose shot holds for its whole duration fails with
  "ends after the clip duration". Make `duration` slightly longer than the holds.
- **Phones: keep content out of the Dynamic Island** (web pages; a native app's simulator screenshot is already
  laid out around it). A web page captured edge to edge
  puts its header under the island. Capture inside the safe area (iPhone 17 Pro Max:
  440×860 CSS at 3×, i.e. 62 pt off the top and 34 pt off the bottom), then pad to
  1320×2868 with the page's own top and bottom colours. Don't draw a fake status bar.
- **One scene, many shots:** `render still.rotato --screen-media other.png` swaps the
  screen without touching the project. Every image gets an identical camera, which
  is what you want for a consistent set.
- **Never overwrite a source project.** Write renders and `--save-project` copies to new paths.
- **Rendering launches Rotato** if it isn't running, and quits it again for render-only
  jobs. If the user is working in Rotato, add `--require-running` so the CLI uses that
  session instead.
- **Transparent PNGs show black in some viewers.** Check the alpha channel
  (`sips -g hasAlpha`) rather than trusting a preview.
- **Trimming:** `mockup.py` trims transparent renders and keeps opaque ones as rendered.
  Cropping a coloured canvas would cut off the shadow and break the chosen aspect ratio.

## Close-ups

For feature images, a camera close-up on the app window (or one panel of it) reads far better
than the whole laptop. Find the window's normalized region in a wide render: for MacBook Pro
M3 14-inch at 16:9 it's `x 0.2703, y 0.1416, w 0.4606, h 0.538` (measured with markers, Rotato 162.1). Then use:

```json
{ "version": 1, "duration": 1.5, "operations": [ { "type": "shot_sequence", "start": 0, "shots": [
  { "subject": { "frame_region": { "x": 0.2703, "y": 0.1416, "width": 0.4606, "height": 0.538 } },
    "focus": { "id": "window", "entry": "redirect" }, "framing": "close_up", "padding": 0.05,
    "transition": "cut", "hold": 1 } ] } ] }
```

Check it cheaply first: `rotato frame still.rotato --plan plan.json --time 0.5 --max-width 900 --output check.png`.
An orbit angle shifts the framing and can cut the subject off, so recheck after adding one. A
close-up crops the device at the frame edge: on the page, round the image's corners
(`border-radius`) so the crop looks deliberate.

**Small cards (a portfolio or project tile, ~300–400 px wide):** the whole window is unreadable at that size.
Close in on one part of the app instead: for one desktop app's tile, region `x 0.262, y 0.118, w 0.36, h 0.4`
(two panels and the header) on the page's own background colour, output 1280×800.
**Phone tiles (square):** `mockup.py --aspect 1:1 --background <page tint> --camera plan.json --pad 0` with a
`close_up` on `x 0.19, y 0.05, w 0.62, h 0.62` (the top of an iPhone 17 Pro Max) or `y 0.33` (lower down).
**Take stills from a clean screenshot, never a frame of a recording:** recordings carry the drawn pointer,
click rings and half-finished moves.
**Two devices in one hero** (a web app on a MacBook, the phone app in front): render each on a transparent background
(`mockup.py`, no `--background`), then composite with Pillow: the laptop large and to the back, the phone overlapping
its lower right. One scene per device keeps each camera straight; Rotato's CLI can't build a two-device scene.
**Three devices (laptop at the back, a phone either side), angled:** one `mockup.py --camera` per device with a
`camera_move` orbit: `yaw_degrees` ±22 turns each phone towards the middle, and a **negative** `pitch_degrees`
looks down from above (−4 for the laptop showed a sliver of keyboard; +10 looked at its underside, −12 made the
keyboard dominate). Composite with Pillow, phones' bottoms near the laptop's base, then crop the group's bounding box
to the slot's shape (5:3 for three devices; a square left half the box empty and the screens unreadable). Show the
**same account and the same day on every screen**, with clean status bars; a hero with the owner's real name,
4G/76% battery and three devices disagreeing was the first thing a review flagged.
Android in Rotato: `Galaxy Note 20 Ultra`, `Pixel 4A`, `Samsung S9`. Pad an emulator screenshot to the Rotato
screen's aspect (1440:3088 for the Galaxy) with the app's background colour, or Rotato's fill crops the top.
Measured framings for every device and canvas: `../shot-director/references/devices.md`.

## Clips

Recorded clips of the product being used (web, desktop, iOS, two phones), their camera and their delivery are the
`product-clips` skill. Loops made from a still are in `product-clips/references/loops.md`.

## Device names

The CLI needs the exact catalog name, with no fuzzy matching. In order of reliability:

1. If the Rotato MCP server is connected (set up in Rotato's settings; tools like
   `list_devices`, `create_project`), call `list_devices` and use a returned `name`.
2. Names verified with the 162.1 CLI: `MacBook Pro M3 14-inch`, `MacBook Pro M3 16-inch`,
   `MacBook Air 13-inch`, `iPhone 17 Pro Max`, `iPad Pro 11` (the only current iPad in 162.1). ("MacBook Pro 14" is rejected.)
3. Find candidates in the app binary, then confirm with `device_info.py`:
   ```bash
   strings /Applications/Rotato.app/Contents/MacOS/Rotato | \
     grep -E '^(iPhone|iPad|MacBook|iMac|Pixel|Galaxy|Samsung|Apple Watch|Vision Pro|Studio Display)[ A-Za-z0-9.()-]*$' | sort -u
   ```
   This includes internal identifiers too (such as `iPadPro11`). A name is real if
   `device_info.py` accepts it. Rotato downloads a device the first time it's used.

## Beyond stills

Recorded clips: `product-clips`. Other motion (device turns, Screen Scroll through a long page, text overlays): plan
it with `shot-director` and write a composition plan (`rotato compose --plan … --explain --save-project …`), reading
Rotato's `creative-direction` and `composition-workflow` docs through `rotato skill show` first.
