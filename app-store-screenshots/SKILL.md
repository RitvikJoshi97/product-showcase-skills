---
name: app-store-screenshots
description: Make a finished set of iPhone App Store screenshots (headline, background, tilted device mockup, continuous panorama sliced into panels) without Figma. Use when asked for App Store images, store screenshots, a screenshot refresh after a redesign, or "the marketing panels" for an iOS app. Captures the screens from the simulator with made-up demo content, frames them with Rotato (rotato-screenshots), composes and slices them from a config file.
---

# App Store screenshots

Each app keeps an `appstore/` folder: `panels.json`, `icon.png`, `fonts/`, `screens/`, `mockups/`, `out/`, and a
capture script. Only this skill's `scripts/compose.py` is shared.

## 1. Story first
Three or four panels, one benefit each, strongest first (search shows the first ones, small).
1. The promise, in the user's words, plus icon and name. 2. The thing that makes it easy.
3. The payoff (a result, shown succeeding). 4. Breadth.
Headlines: two short lines, readable as a thumbnail, one or two words in *italics*. Only claim what the code does:
check each claim against it. If the old listing images exist, look at them and keep what is recognisably theirs.

## 2. Demo content and capture
- Never use real people, real user data or other people's videos. If the app shows people, make photoreal stills of
  fictional adults with an image model whose licence allows commercial use (a local one keeps this free), with empty
  space above and below so thumbnails don't crop heads.
- Where the app needs video, loop the still. Where it draws on a body, detect joints on that same image with
  Apple's Vision framework (body pose) so overlays line up.
- The simulator has no camera and an empty library. Copy the project to a temporary folder and add a demo mode
  there (launch argument `-shot <name>`): seed data, a video in place of the camera, a fixed result. Leave the real
  project alone. Keep the added file and a small script of anchored insertions in `appstore/demo/`
  (not a diff: it breaks as soon as the app moves). If an anchor has gone, update the script.
- Show believable good results (82, not 100 and not 32).
- Status bar 9:41, full battery. Capture on the same model as the Rotato device (iPhone 17 Pro Max, 1320×2868).
- Look at every screenshot before rendering: alerts, loading states, mismatched poses.

## 3. Frame
    python3 -I ../rotato-screenshots/scripts/mockup.py --device "iPhone 17 Pro Max" --out appstore/mockups \
        --width 0 --pad 0 --size 8k appstore/screens/*.png

## 4. Compose and slice
    python3 -I scripts/compose.py appstore/panels.json
Config: `brand`, `fonts`, `background` (gradient stops), `glows` (canvas units, place them on seams), `sizes`,
and per panel `headline`, `subtitle`, `brand`, `phone {image, tilt, x, y, width}`. x/y/width are fractions of one panel.
Fonts need a licence that allows this (Playfair Display is OFL, from github.com/google/fonts).

## 5. Check, then hand over
- Open `out/canvas.jpg`, then at least one full-size panel. Text not clipped, no phone over a headline, no upscaled mush.
- PNG, RGB without alpha, exact sizes. Check Apple's current "Screenshot specifications" page before uploading.
- Say what is staged (demo content, fixed scores) so the owner can judge it.
- Uploading to App Store Connect is the owner's step unless they ask.
