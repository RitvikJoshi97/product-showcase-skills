---
name: shot-director
description: Decide which devices, screens and shots to show for a product's marketing or documentation visuals, and how the camera and device should move. Use before making mockups or a showcase video, when asked "which device should this be on", "what shots do we need", "make this look good on the landing page", or to plan camera moves, device turns and scrolling in a Rotato clip. Produces a shot list with capture specs and, for video, a motion plan. Pairs with rotato-screenshots (to render) and feature-showcase-script (for the story).
---

# Shot director

Turn "make it look good" into a concrete shot list: which device, which screen and
state, which framing, and (for video) what moves. The output feeds
`rotato-screenshots` (stills) or a Rotato composition plan (motion).

Use this order. It's the same editorial hierarchy Rotato's own creative guide uses:
**meaning → moments → where the eye goes → composition → motion → polish → proof.**
Motion and 3D are the last things to decide, never the first.

## 1. Pin down the job

Get these from the request, the repo and the existing site or README. Ask only for
what's truly missing:

- **Where it will appear:** README hero, landing-page hero, feature section, App
  Store, social post, docs. This sets the aspect ratio, size and whether it moves
  (see the table below).
- **Who it's for, and the one thing they should take away:** the thesis. Write it as
  one sentence: "*[Audience] sees that [product] [benefit] by seeing [moment]*."
- **What platform the product runs on.** Show it on the device people actually use.
- **Brand constraints:** colours, light/dark, fonts, existing visual style.

| Destination | Typical format | Notes |
|---|---|---|
| GitHub README hero | Still, transparent PNG, 1600–1800 px wide | Must work on GitHub light *and* dark; ≤ ~600 KB |
| Landing hero | Still, or a 6–12 s muted loop if the page needs one, 16:9 or 3:2, 1920–2400 px | Poster frame must stand alone; a loop must be seamless |
| Feature section | Still, or a play-once recorded clip (15–25 s, 1280 px) per feature, 16:9 / 4:3 | One idea per asset; ends held on the payoff; `product-clips` |
| App Store / Play | Store-mandated sizes | Use Rotato's "App Preview" devices; check current store specs |
| Social | 1:1, 4:5, 9:16 video | Text on screen must read without sound |

## 2. Choose devices

Read `references/devices.md`. In short:

- **Desktop apps and web apps:** MacBook Pro 14″ is the safe default. Use a large
  display only when density is the point. For cross-platform apps, say so in copy
  rather than showing a Windows device Rotato may not have.
- **Mobile apps:** current flagship phone (iPhone Pro Max / Pixel / Galaxy) matching
  the platform. iPad only if the app has a real tablet layout.
- **Responsive websites:** laptop plus phone *in separate shots* (or a deliberate
  two-device scene). Don't crowd three devices into one frame.
- **One device per shot by default.** Multi-device scenes are for one story ("it
  syncs"), not decoration.
- Get the exact screen size with `rotato-screenshots/scripts/device_info.py` and
  capture at that size.

## 3. Pick the moments (shot list)

Treat the app as source material, not a tour. Choose **2–5 moments** that prove the
thesis. Usually:

1. **Hero:** the product's main view in its best state, populated and calm, the thing
   people will recognise.
2. **Proof shots:** one per key feature, each showing the feature *doing its job*
   (a dialog with real content, a filtered view, the moment of success), not an
   empty settings screen.
3. **Variant:** dark mode, or a second platform, if it matters to the audience.

For each shot, write down the following (the template is in
`references/shot-list-template.md`):

- **id**, **destination** and **story role:** hero, proof or variant.
- **Device and screen size**; **light/dark**; **app state**: data, open dialog, hover,
  scroll position; anything to hide (cursor, real data, debug UI).
- **Framing:** wide (whole device) / medium / close-up on a region. For stills
  usually wide; close-ups work better in motion or as a cropped flat screenshot.
- **The one focal subject** and where it sits in the frame. Every shot needs one
  dominant subject.
- **Capture method** (see `references/capture.md`).

Poster test: each still, and each video's first and last frame, must work on its own
with one clear subject.

## 4. Staging data

Make a dedicated demo data set, never real user data: a seed script, fixture JSON or
a separate `HOME`. Believable, not lorem ipsum:

- Use real-sounding but fictional names. Use generic sample companies (Contoso,
  Fabrikam, Northwind…) rather than real brands.
- Use dates relative to the capture day, so "overdue" and "today" states show.
- Use varied text lengths, and one or two items that show the feature's best state.
- Fill the screen without cramming it, about 60–80% full.

## 5. Motion (video only)

Read `references/motion.md` before planning any movement. Core rules:

- Motion must reveal or connect a moment; if removing a move loses nothing, cut it.
- One focal subject at a time, and the eye should never have to jump.
- Pan and zoom to the same subject are **one** move, not two.
- Prefer one continuous gesture over several stops; holds are for reading, roughly
  `max(2 s, words ÷ 3 + 0.5 s)`.
- Long pages scroll natively (`device.scroll` on a full-page screenshot). Scroll
  between chosen moments; never tour the page top to bottom by default.
- Clips play once and end held on the payoff. A loop (only when the page needs one) ends on the opening
  pose, or cuts on a still moment.
- Recorded clips of the product being used: the `product-clips` skill (recording, cutting, framing).

## Output

Deliver a shot list (and motion plan, for video) as a markdown table, usually saved
as `showcase/shots.md`. Include capture instructions precise enough for someone else
to reproduce. Then hand over to `rotato-screenshots` or the orchestrator.
