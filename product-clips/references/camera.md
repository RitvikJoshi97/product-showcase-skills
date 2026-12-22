# The camera

## The rule

**Frame what matters at each moment, with few and small zoom changes, and end held on the result.**

- **Open a little wider** on the first screen, so the viewer knows where they are, then push in once.
- **One framing per moment worth seeing**: each tap or typing step, and each screen event (a sheet rising, a
  spinner, results arriving, a toast). A screen event's box covers the whole thing that matters (the whole sheet,
  the list of results), not just the button that caused it.
- **Centre on the thing itself.** Use the box of the field, button, card or sheet; don't grow it by walking up
  ancestors (three levels up from one label was a whole board column).
- **One framing can't hold two things far apart** (Save at the top, a new row at the bottom): split it into two marks.
- **Zooms stay in a narrow, readable band** and the camera slides between framings. The readable band per device and
  slot is in `../shot-director/references/devices.md`; when in doubt, closer.
- **Moves:** 0.75 s, ease in-out, landing 0.18 s before the moment (0.9 s onto the payoff). A drag gets a framing
  with `"follow": seconds`: the camera moves with it.
- **End held on the result**, at least 2.5 s. Plays once, no loop.
- **Then come to rest** (`--end`): a clip stays on its last frame while the others on the page play, so its last
  frame should look settled, not like a mid-story close-up. Owner: clips that stop "at points which aren't great"
  should end "at the same point where they started".
  - `widen` (the default for pages with several clips): after the result, ease back out to the opening's zoom,
    centred on the result. The result stays visible and every card rests at the same zoom it began at.
  - `return`: ease back to the opening framing exactly. Best when the result sits where the opening looked (a
    dashboard number that changed); a list that scrolled would cut the result off.
  - `start`: crossfade to the clip's own first frame (`end_frame.py`); the card rests exactly as it began, but the
    result is gone.
  - `hold`: stay on the result close-up (a clip alone on a page).
  - **Best:** a `"rest": true` last mark framing the whole result (the full card, list or chart) with clean edges.
    A page review found `widen` endings "cropped mid-text"; resting framings fixed it.
  Two phones: `two_phone_camera.py --end return` comes back to both phones.
- **Two people:** open on both phones, follow the sender close, pull out to both at the hand-off, follow the receiver,
  end on the receiver's result (`two-phones.md`).

## Why (owner feedback, in order)

1. A gentle wide push over a still: "not zoomed in enough". Show the real flow, close.
2. Moves of 1.6–4 s: "far too slow"; 0.3–0.45 s: slightly too snappy. 0.6–0.9 s approved.
3. Close-up on every step, pulling out to the whole device on every screen change: approved at first ("perfect", on a
   laptop mockup), then, on a phone in a small card: the whole phone "too small on most screens".
4. Zooming in and out at every step "makes it somehow harder to follow".
5. One fixed medium zoom: "difficult to read". One fixed close zoom: "hid key parts" and went "from the same zoom to
   the same zoom".
6. Per-moment framing in a narrow readable band (this rule): "good".

## Checking

- `check_plan.py` renders one frame per framing just after the camera lands. Every subject whole and readable?
- Also check the moments *between* marks where something arrives (results, a toast).
- Rotato's close_up shows about 0.75 of the region (162.1), and low on a phone screen the view once sat ~130 pt above
  the box: trust frames, not formulas.
- Watch the encoded clip at normal speed. Stills prove framing, not rhythm.

## Tooling

- One device: Rotato's camera, `follow_plan.py` (framing marks → `shot_sequence` of `close_up` reframes).
- Two devices: the camera in post, `two_phone_camera.py` over static renders (Rotato's CLI makes one-device scenes).
  It's exact (framings in screen points, no zoom factor) and could serve one device too; it gives up 3D camera moves,
  which these clips don't use.
