# Review checklist

Check actual output pixels, not plans. For stills, look at full size and at a crop of
the smallest text (Pillow crop → look). For video, check frames *and* watch at normal
speed. If you can't play video back, say that the timing is unverified.

## Every asset
- [ ] **True:** shows the shipped product; every caption claim is real.
- [ ] **One subject:** the poster test passes (the image or first/last frame works alone).
- [ ] **Sharp:** UI text readable at the displayed size; no denoiser smear (use the
      realtime renderer); no upscaled source.
- [ ] **Undistorted:** the screenshot matched the device's pixel size; circles are round.
- [ ] **Clean:** no real/private data, no cursor (stills) or debug UI, a believable status bar
      and clock, no half-finished animation or loading state.
- [ ] **Consistent set:** same device, camera, background and lighting across
      siblings; light/dark pairs show the same state.
- [ ] **Fits its place:** right aspect ratio; looks right on the actual page background
      (light *and* dark sections; GitHub light and dark for READMEs).
- [ ] **Within budget** (see `web-delivery.md`).
- [ ] **Alt text** written and specific.

## Video
- [ ] Opening frame is already composed (no reset-pose flash at frame 0).
- [ ] Each move reads as one gesture; no stop-then-zoom; no unexplained rotation over
      180° (`--explain`).
- [ ] Holds are long enough to read: `max(2 s, words ÷ 3 + 0.5 s)`.
- [ ] Captions don't collide with the device at any frame (check the closest approach).
- [ ] A clip shows its payoff, then comes to rest at a settled framing (the opening's zoom, `--end widen`), since it
      stays on its last frame while other clips play; it plays once. A loop (only if the page needs one) is seamless.
- [ ] The camera frames each moment worth seeing (each step and each screen event, framed whole), with few and
      small zoom changes in a readable band, 0.75 s slides; nothing key out of frame at any moment
      (`product-clips/scripts/check_plan.py`). The pointer or tap rings show what's being used.
- [ ] The text in every framing reads at the size the clip is shown on the page (a 4:3 card is ~400 px wide).
- [ ] No audio track; MP4 is H.264 yuv420p with faststart; poster and end still set (a WebM only for a loop or alpha).
- [ ] Reduced-motion fallback (the end still) and, for loops longer than 5 s, a pause control.
- [ ] Several clips on a page play one at a time, in page order; each has a play/pause/replay button.
- [ ] Card copy claims only what the clip shows ("under 10 seconds" over a 24 s clip read as untrue).
- [ ] Slow connection (emulate `effectiveType: "3g"`): each clip's own poster, no video downloads until play. Video blocked: the
      cards fall back to their pictures. Reduced motion: stills with a play button.

## Handoff
- [ ] Sources saved: brief, scripts, shots, seed data, capture configs, plans, `.rotato` scenes.
- [ ] Summary lists every file with its size and where it goes, plus anything unverified.
