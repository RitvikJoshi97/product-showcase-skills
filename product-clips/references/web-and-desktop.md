# Web and desktop apps (Playwright)

Tested on a web app on a tablet (iPad) and a Wails desktop app (MacBook).

## Recording

- **Record the real flow** with Playwright plus Chrome's screencast (`Page.startScreencast`, JPEG 95, at the device
  pixels), not Playwright's `recordVideo` (low bitrate). Frames arrive only when the screen changes, with wall-clock
  timestamps: give each frame its real duration (no minimum: 60 fps frames are ~0.017 s), hold the last frame until
  the recording really ended, and cap the ffmpeg length (`-t`), because concat counts the repeated last entry again.
- **Log each step** (time, on-screen box, screen name) as it starts, so the framing marks can be timed to it.
- Walk the flow once with screenshots first to learn the real labels and where each step lands, then script it at a
  human pace (typing ~55 ms/key, short pauses after each tap). Give the recording ~1.9 s before the first step for the
  opening framing.
- **Stage the data just before recording:** fresh timers (an old item shows as hours overdue), an empty column where the new
  item will land, so it's visible.
- **Touch devices** (iPad, iPhone web): a soft fading ring on each tap; there is no pointer.
- **A landscape tablet:** turn the video for the upright scene (`transpose=2`), pad for the status bar, and roll
  the camera 90° (`follow_plan.py --roll 90`); measure framings in the rolled frame.

## Desktop apps (MacBook)

- **Delete the lid animation.** A new MacBook scene opens its lid over the first 3.4 s, so early frames look up
  at a tilted screen. `follow_plan.py --project scene.rotato` adds the `animation.delete` for its `device.lid`
  animations (the ids differ per project: read them with `rotato inspect --json`).
- **The app sits in a macOS window** between the menu bar and the Dock. Record at **1008×655 CSS at 3×**
  (scaled to 3024×1964). Straight on, at 16:9, that window is `--screen 0.2703,0.1416,0.4606,0.538`, and
  `--size 0.41` shows about two-thirds of its width (Rotato 162.1; `devices.md`).
- **Draw a pointer:** headless Chrome draws none. A macOS arrow overlay that the recorder moves itself, gliding
  with an ease-in-out at about 60 moves a second, plus a faint ring on each click. Drag events stop mouse events,
  so don't rely on `mousemove` listeners.
- **Draw the dragged card:** headless Chrome draws no drag image, so mid-drag the card just vanishes. On
  `dragstart`, clone the card (copy its background, radius and border) into the same parent so it keeps the
  app's fonts, and move it with the pointer, tilted 2° with a soft shadow.
- **Reset the data for every take:** copy a clean demo HOME and restart the dev server (`take.sh` pattern).
- Template: `templates/record_desktop.mjs` (add an item, then drag it to the next stage).


## Measuring where the screen is

`--screen` (the recorded viewport's place in Rotato's canvas) comes from markers, not the eye: put a test image with
red squares at 10%/90% of the screen on the device, render one wide frame, find the squares and fit the line. Ignore a
quadrant polluted by red Dock icons. Measured values: `../../shot-director/references/devices.md`.
