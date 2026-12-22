---
name: product-clips
description: Make short, play-once video clips of a product actually being used (real taps, typing and results recorded from the app) inside Rotato device mockups, for a landing page, README or launch post. Use when asked for a "demo video", "feature clip", "show this flow", "make the screenshots move", "a video for this card", or to show two people using an app together (sharing, inviting, approving). Covers recording web, desktop (Wails/Electron/Tauri) and native iOS apps, cutting the recording, framing each moment with a readable camera, two-phone stories, and web delivery. Stills are rotato-screenshots; choosing devices and shots is shot-director.
---

# Product clips

A clip shows the product **doing something**: a real flow, recorded from the running app, in a device mockup, with
a camera that frames each moment worth seeing. It plays once and ends held on the result. Tested on a desktop app
(Wails), a web app on a tablet and a native iOS app, including a two-phone clip.

Scripts are in `scripts/`, templates in `templates/`, run with `python3 -I` / `bash`. Rotato goes through
`../rotato-screenshots/scripts/rotato.sh` (CLI only, never the GUI).

## The camera, in one rule

**Frame what matters at each moment, with few and small zoom changes, and end held on the result.** Open a little
wider for context, push in once, then give every moment worth seeing its own framing (each tap or typing step, and
each screen event: a sheet rising, results arriving, framed whole). Keep zooms in a narrow, readable band and slide
between them (0.75 s, eased, landing just before the moment). After the result, come to rest at the opening's zoom
(`--end widen`), so every clip on the page sits settled while the others play. No loop. Details, numbers and
the owner feedback behind each rule: `references/camera.md`.

## Workflow

1. **Script it** (or take the user's): the flow, its payoff, and where the clip goes (slot size and shape: a 4:3
   card, a 16:9 hero). `feature-showcase-script` for the story, `shot-director` for the device.
2. **Data.** A demo account on staging or a local stack, never real data, seeded believably (dates relative to today).
   Check every feature the flow uses has data there (an empty catalogue makes every search come up empty). Changes to a
   staging database are for staging only, with the owner's agreement, and get written down (see
   `../shot-director/references/capture.md`).
3. **Record** the flow at the device's pixel size, with every step marked (time and on-screen box):
   - web or desktop app: `references/web-and-desktop.md` (Playwright + screencast, a drawn pointer);
   - native iOS: `references/ios.md` (an XCUITest from `templates/ShowcaseTemplate.swift`, `templates/take_clip.sh`);
   - two people: `references/two-phones.md` (`templates/take_two_phones.sh`).
   Clear leftovers before every take (drafts, coach marks, what the last take created).
4. **Cut** the dead time: `scripts/pauses.py raw.mov` lists still stretches; `scripts/edit_recording.py clip/
   <segments> --hold-end 1.6` keeps the segments (constant 30 fps), draws tap rings and shifts the marks. Keep ~0.3 s
   around each tap and ~1.3 s on anything to read. Aim for 15–20 s; a two-person story ~30 s. Too long already? `scripts/trim_clip.py` cuts the edited recording
   further and shifts the framing marks (both phones with the same cuts).
5. **Frame:** `scripts/ruler_sheet.py edited.mp4 out.jpg --view WxH --times …` (≤6 frames per sheet) shows where
   things sit, in points. Write framing marks: one per moment, a box around what the viewer must see (not the tapped
   element's one-line box from `marks-edited.json`), its own `size`, times on the edited clock. Read positions off the
   ruler's point labels, never by eye or in image pixels: eyeballing put framings 100 pt off twice, and reading
   pixels put them ~1.45× too high. Screen-event times (a sheet opening) logged by the
   test land after its animation: take them from the ruler or `pauses.py` instead. Example:
   ```json
   [{"label": "open", "t": 0.0, "box": {"x": 0, "y": 150, "w": 440, "h": 520}, "size": 0.44},
    {"label": "add", "t": 2.0, "box": {"x": 12, "y": 480, "w": 416, "h": 180}, "size": 0.36},
    {"label": "results", "t": 7.2, "box": {"x": 20, "y": 380, "w": 400, "h": 240}, "size": 0.38},
    {"label": "result", "t": 20.7, "box": {"x": 12, "y": 480, "w": 416, "h": 180}, "size": 0.36, "payoff": true}]
   ```
6. **Scene, plan and check:** `rotato create scene.rotato --device "…" --screen-media edited-scene.mp4` (the padded
   copy), then `scripts/follow_plan.py marks.json edited.mp4 plan.json --view … --screen … --aspect …
   --background "<page colour>"` (it ends `--end widen` by default: `references/camera.md`; the recording needs ~2 s
   of padding for it, `edit_recording.py --hold-end`), then `scripts/check_plan.py scene.rotato plan.json marks.json
   check.jpg`. For the ending, add a last mark `{"rest": true, "box": …, "size": …}` that frames the whole result with
   its edges in gaps between content (read it off a ruler of the last frame; the view shows ~1.2× what the formula
   says): a crop through text looks unsettled while the clip sits on the page. Every framing must show its subject whole and readable. Two phones: `scripts/two_phone_camera.py`
   instead (`references/two-phones.md`).
7. **Render:** `rotato compose scene.rotato --plan plan.json --output clip.mp4 --preset movie-high --fps 30 --size
   1080p`. (`follow_plan --project`, `check_plan` and `compose` all run Rotato: one at a time if several jobs share it.)
8. **Deliver:** `../showcase-orchestrator/scripts/web_assets.py --ui --no-webm --crf 28 --video-width 1280
   --play-once` (it drops frame 0, which Rotato sometimes renders with a blank screen before the screen media loads,
   and which would otherwise become the poster; raise `--crf` to 30–33 for long or close-up-heavy clips, since close-ups of text cost the most bits;
   text stays crisp). Budget: ~1 MB, 1.5 MB at most. The slow-connection picture: the clip's own poster (`scripts/fallback_picture.py`
only if a separate lighter picture is needed). On the page,
   clips play once, **one at a time** (`../showcase-orchestrator/references/web-delivery.md`).
9. **Review** the encoded clip: `scripts/contact_sheet.py clip.mp4 sheet.jpg` (a frame per second plus the biggest
   frame-to-frame changes), then watch it at normal speed. If you can't (an agent), say the rhythm is checked from
   frames only. Then hand back the
   files, the `.rotato` scene, the plan and marks, and the recording scripts, so the clip can be remade after a redesign.

## Files

| | |
|---|---|
| `scripts/follow_plan.py` | Framing marks → Rotato camera plan (`--per-step` = the older, rejected style). |
| `scripts/check_plan.py` | One frame per framing mark, before rendering. |
| `scripts/pauses.py` | Still stretches in a recording: where to cut. |
| `scripts/edit_recording.py` | Constant fps, cuts, tap rings, shifted marks, end hold, padded scene media. |
| `scripts/ruler_sheet.py` | Frames with a ruler in points / CSS px. |
| `scripts/two_phone_camera.py` | Two phones side by side, one 4:3 camera across both (camera done in post). |
| `scripts/trim_clip.py` | Cut more dead time from an edited recording and shift its framing marks to match. |
| `scripts/contact_sheet.py` | A frame per second of the encoded clip, plus its biggest frame-to-frame jumps. |
| `scripts/fallback_picture.py` | The card's previous picture as a light WebP for slow connections. |
| `scripts/end_frame.py` | Make a rendered clip rest on its own first frame (a crossfade back to the opening). |
| `templates/ShowcaseTemplate.swift` | XCUITest helpers (mark, step, signals, explore) and example flows to adapt. |
| `templates/run_ui_test.sh`, `take_clip.sh`, `take_two_phones.sh` | Build once, run a test on a simulator; record one or two phones. |
| `templates/ShowcaseClip.tsx` | React component for the page: play once in turn, play/pause/replay, slow-connection and failure fallbacks. |
| `templates/record_desktop.mjs` | Playwright recorder for a web/desktop app with a drawn pointer and drag ghost. |
| `references/camera.md` | The camera rule, numbers, and the feedback behind it. |
| `references/web-and-desktop.md`, `ios.md`, `two-phones.md` | Recording each kind of app; two-person stories. |
| `../shot-director/references/devices.md` | Measured screen positions and readable zooms per device and canvas. |
| `references/loops.md` | Loops from a still, only when a page needs a loop. |
