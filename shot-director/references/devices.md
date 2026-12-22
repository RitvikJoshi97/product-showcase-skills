# Choosing devices

## Decision guide

| Product | First choice | Also consider | Avoid |
|---|---|---|---|
| Tablet-first app (warehouse, retail counter, field work) | iPad Pro 11 in its real orientation | Phone for the customer side | A laptop because it was quicker |
| macOS / cross-platform desktop app | MacBook Pro M3 14-inch | MacBook Air 13-inch (lighter feel), 16-inch for dense UIs | A phone; desktop UI is unreadable at that scale |
| Web app (SaaS dashboard, tool) | MacBook Pro M3 14-inch | Large display for data-dense views | Browser chrome in the screenshot unless the URL matters |
| Marketing / content website | Laptop + phone, separate shots | Phone alone if mobile traffic dominates | Three devices in one scene |
| iOS app | Latest iPhone Pro Max | iPad if it has a real tablet layout; Watch for a complication | Old home-button iPhones (dated) |
| Android app | Latest Pixel or Galaxy | Foldable only to show a fold-specific layout | An iPhone for an Android-only app |
| Watch / wearable feature | Apple Watch Ultra, Pixel Watch | Phone + watch scene to show the handoff | Tiny text; make one big glanceable number |

Rules of thumb:

- **Match the platform people will use.** The device is a claim about where the
  product runs.
- **Newest isn't always best**, but a device more than ~3 generations old looks
  dated on a landing page.
- **Colour:** silver or space-grey for neutral UIs. A coloured device should echo
  the brand, not fight it.
- **Consistency across a page:** the same device, camera and background for every
  shot in a set. `mockup.py` renders several screenshots through one scene for this reason.

## Exact names and screen sizes

The Rotato CLI needs exact catalog names and has no list command. See
`rotato-screenshots/SKILL.md` → *Device names*. Always confirm a device and get its
screen size with:

```bash
python3 -I rotato-screenshots/scripts/device_info.py "<name>"
```

Verified (Rotato 162.1):

| Rotato name | Screen (px) | Browser capture |
|---|---|---|
| MacBook Pro M3 14-inch | 3024 × 1964 | 1512 × 982 CSS @2× |
| iPhone 17 Pro Max | 1320 × 2868 | 440 × 956 CSS @3× |
| iPad Pro 11 | 1668 × 2388 (upright) | 834 × 1194 CSS @2×; landscape 1194 × 834 (see below) |

Other names in the 162.1 catalog (check with `device_info.py` before relying on them):
MacBook Pro M3 16-inch, MacBook Air 13-inch, iPhone 16/15/14/13 Pro Max, iPad Pro 11,
Pixel 4A, Galaxy Note 20 Ultra, Galaxy Z Fold8 Ultra, Apple Watch Ultra 3, Pixel Watch 4 45 mm,
Vision Pro App Preview, Samsung Frame TV, and "App Preview" variants for store assets.

## Find out where the product is really used

Before choosing, look for evidence in the repo: existing screenshot scripts and their viewport sizes, the
README, help text and the brief ("at the counter", "in the field", "tablet"). A product used on an iPad in a
warehouse should be shown on an iPad, not on whatever device is easiest to render. Ask if it isn't clear.

## Landscape tablets

Rotato's iPad scene is upright. For a landscape app:
1. Capture landscape (iPad Pro 11: 1194 × 810 CSS at 2×, plus 24 pt padded at the top for the status bar).
2. Rotate the image 90° onto the upright screen (2388 × 1668 → 1668 × 2388).
3. Pose the camera with a roll of +90°:
   `{"type": "shot_sequence", "start": 0, "shots": [{"subject": "device", "framing": "wide", "transition": "cut", "hold": 1, "camera_move": {"type": "orbit", "roll_degrees": 90}}]}`
   in a plan of `duration: 1.5`, and pass it to `mockup.py --camera` (which renders through `frame`).

Unlike the Mac scenes, the iPad shows the app full-screen, so text stays readable at page size.

## Screen content vs device

- Capture at the **device's** pixel size, not your monitor's. Rotato stretches
  media to fill the screen.
- Mac devices show the screenshot as a window on a macOS desktop (wallpaper, menu
  bar, Dock). Capture the app full-bleed; don't add your own window chrome.
- Phones show the screenshot edge to edge. Include a clean status bar (9:41, full
  battery): see `capture.md` for simulator and emulator overrides.

## Measured framings (Rotato 162.1)

Every value measured with red markers on the device or read off frames, not derived. Normalized values are fractions
of Rotato's canvas; "screen widths" are fractions of the phone screen's width (two_phone_camera.py). Re-measure after
a Rotato update or a different device.

| Device, canvas | Screen (recorded viewport) in the canvas | Readable framings | Notes |
|---|---|---|---|
| MacBook Pro M3 14-inch, 16:9 | `0.2703, 0.1416, 0.4606, 0.538` (the app window inside the macOS desktop) | close_up `--size 0.41` ≈ ⅔ of the window | Capture 1008×655 CSS at 3×. Delete the lid animations. |
| MacBook, small card (1280×800 tile) | region `x 0.262, y 0.118, w 0.36, h 0.4` | two panels and the header | A desktop app on a project tile. |
| iPad Pro 11, landscape (roll 90), 16:9 | `0.298, 0.2643, 0.404, 0.5012` (1194×810 CSS + 24 pt status bar) | `--size 0.35` ≈ ⅔ of the screen | A web app used in landscape. |
| iPhone 17 Pro Max, 4:3 card | `0.3724, 0.1308, 0.2548, 0.7378` (440×956 pt) | `size` 0.36 controls, 0.38–0.40 a whole sheet or list, 0.44 opening | 0.45 and wider: too hard to read. |
| iPhone 17 Pro Max, 1:1 tile | — | close_up `x 0.19, y 0.05, w 0.62, h 0.62` (top), `y 0.33` (lower) | How it works tiles. |
| iPhone 17 Pro Max, 2:3 static, `--size 8k` (2880×4320) | `705.2, 565.2, 1467.6, 3187.6` px | `width` 1.06 close, 1.12–1.18 a whole sheet | For two_phone_camera.py. |

Rotato's `close_up` on a region of size R shows about 0.75 R of the canvas; low on a phone screen the view once sat
~130 pt above the box. Check frames.
