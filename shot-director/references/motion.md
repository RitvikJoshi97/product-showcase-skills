# Motion: camera, device and screen

How to plan movement for a Rotato clip, and how that maps to Rotato's composition
plan. The authoritative schema is version-matched inside Rotato, so read it before
writing JSON:

```bash
bash rotato-screenshots/scripts/rotato.sh skill show creative-direction        # taste rules
bash rotato-screenshots/scripts/rotato.sh skill show composition-workflow      # review loop
bash rotato-screenshots/scripts/rotato.sh skill show composition-plan-reference  # shot_sequence, camera
bash rotato-screenshots/scripts/rotato.sh skill show composition-stage-reference # device.move, scroll, text
```

## Principles (condensed from Rotato's creative guide, plus web-delivery needs)

1. **Focus is the spine.** At every moment there is one dominant subject and a known
   eye position. Moves carry the eye from one subject to the next; cuts keep the
   eye where it already was.
2. **Moves reveal or connect; they never decorate.** If removing a move loses nothing,
   remove it. Don't add drift just to avoid stillness.
3. **One gesture, not a checklist.** Pan and zoom toward one subject happen together.
   Rotation and translation toward a pose share an onset and a settle. Never finish
   a pan, stop, then zoom.
4. **Present like a hand would.** To bring a bottom/top region closer, pitch (x-axis);
   for a left/right region, yaw (y-axis). Verify the sign in a rendered frame: the
   intended edge must come *nearer*.
5. **Easing:** `Out Sine` for a move that starts briskly and settles; `In Out Sine` from
   rest; `Linear` only through cuts or turntables. 0.6–0.9 s per ordinary move (owner-approved;
   1.6 s and more felt far too slow).
   Never start a post-cut move with an ease-in.
6. **Reading time:** holds of `max(2 s, words ÷ 3 + 0.5 s)` for on-screen text. Travel
   doesn't count as viewing time.
7. **Scroll is transport, not story.** Scroll a full-page screenshot only between
   chosen moments. Cut or hide the distance in between (device edge-on, turned away,
   off-screen) rather than racing past content.
8. **Play once by default.** A product clip plays once and ends held on the payoff (see *Play once,
   zoom in*). Only when a page truly needs a loop: the last frame must lead back to the first, by
   returning to the opening pose or cutting on a held, settled frame. Keep loops 6–12 s; no audio.
9. **Text overlays:** as large as the layout allows; next to the thing they explain,
   on its side of the frame. Recompose the device to make room before shrinking type.
   Labels move with the composition, never against it.

## Vocabulary → Rotato operations

| You want | Use | Notes |
|---|---|---|
| Establish, then push in on a feature | `shot_sequence` with shots `wide` → `close_up` on a `frame_region` | Regions are normalized coords of a *rendered frame*; capture one first (`rotato frame … --max-width 600`) |
| Move between two features at the same zoom | consecutive `close_up` shots, `transition: "auto"` or `"pan"` | Keeps zoom, pans across |
| Pull back to the whole device | `framing: "wide"` | Don't also add `dolly: "out"` |
| Present at an angle | `camera_move: {type: "orbit", yaw_degrees, pitch_degrees}` in the shot | Angles are absolute from the sequence's opening pose |
| Product spin | `camera_move: {type: "turntable", revolutions: 1}`, easing `Linear` | ~1.4–1.8 s per revolution for an energetic reveal |
| Slide the device aside to make room for text | `device.move` with `screen_offset` (+ `rotation_degrees`) | Then `text.add` in the space it opened |
| Open a laptop lid / tilt | `device.articulation` | Default Mac scenes already animate the lid: delete it if unwanted |
| Scroll a long page | `device.scroll` on a full-page still, `from`/`to` in 0–1 | Verify `screenContent.kind` is `image` in `inspect --json` |
| Caption / label | `text.add` (centered text only in 162.1) | Single-line labels align most reliably |
| Logo or badge | `image.add` with keyframes | Embedded in the saved project |
| Jump to a distant region | `transition: "cut"` | Keep the eye point; enter the next move already moving |

## Changing what's on screen

A composition plan (Rotato 162.1) moves cameras, devices, scrolls and overlays, but it
has no operation for swapping the screen image partway through. To show several app
states in one clip:

- **Record the screen** doing the steps, at the device's size, and use the recording
  as `--screen-media`. Plan camera beats around the recording's own changes, and cut
  or move when the screen changes.
- Or **render one clip per screen** with the same scene and camera language, and join
  them with a cut on matching poses (`ffmpeg -f concat`). Cut where the device is
  settled or the screen faces away.
- Or set up the screen timeline by hand in the Rotato app on the saved project.

## Gotchas (Rotato 162.1)

- `render` takes the scene at rest. Stills of a posed camera come from `frame --time T --max-width 0`.
- A `cut` occupies 1/600 s, so the plan duration must exceed the sum of holds.
- With a rolled camera (landscape tablet), `frame_region` is measured in the rolled frame the first shot
  shows; converting from the upright scene by hand landed on the wrong part of the screen twice.
- A plan can't be combined with `--screen-media`: one scene per screenshot for animated clips.
- An orbit in the same shot as a region close-up shifts the framing. Recheck the subject is
  still in frame (`frame --plan … --max-width 900`).

## Review loop (required)

1. Inspect the project (`rotato inspect --json`) for animation IDs and devices.
2. Check cheap frames with the plan applied, without rendering a movie:
   `rotato frame scene.rotato --plan plan.json --time T --max-width 600 --output check.png`
   at the opening, hero, each transition and the end.
3. `rotato compose scene.rotato --plan plan.json --output draft.mp4 --save-project draft.rotato --explain`
   Read the explanation; any unexplained rotation over 180° is a bug.
4. Check encoded frames (`rotato frames draft.mp4 --times …`) and a contact sheet,
   then watch it at normal speed. Stills prove framing, not rhythm. If you can't
   play it back, say that the timing is unverified.
5. Deliver the movie **and** the saved `.rotato` project.

## Recorded feature clips

The camera for a recording of the product being used is the `product-clips` skill's rule
(`product-clips/references/camera.md`): **frame what matters at each moment, with few and small zoom changes, and
end held on the result.** Open a little wider, push in once, one framing per moment (each step and each screen
event, framed whole), zooms in a narrow readable band, 0.75 s slides landing just before each moment.

## Play once, zoom in

For product pages, a clip that plays once and settles on the detail reads as purposeful. Don't zoom back out or loop
unless the page truly needs a loop. Start it when it scrolls half into view (IntersectionObserver), leave it on its
last frame, and give reduced-motion visitors that last frame as a still.

## Clip recipes

- **Feature clip (the default, 15–25 s; a two-person story up to ~35 s):** a recording of the real flow, framed
  per moment (`product-clips`), ending held on the result. Plays once.
- **Feature proof (5 s):** cut in already close on the control → hold 1.5 s → the
  recording performs the action → small reframe to the result (0.8 s) → hold 2 s.
- **Hero loop (8 s, only if the page needs a loop):** open wide and slightly yawed (−12°) → push to
  the key region while yaw returns to 0° (one move, 0.9 s, Out Sine) → hold 4 s → back to the
  opening pose (0.9 s, In Out Sine) → hold 1 s → seamless loop.
- **Long-page story (10 s):** hero section wide (2 s) → device turns to about −70° yaw
  (screen edge-on, 0.6 s) → a quick `device.scroll` to the pricing section happens
  *while* the screen faces away (scrolls can't jump, so hide the travel) → turns back
  (0.6 s) → close-up on the plan cards → hold.
