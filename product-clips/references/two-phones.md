# Two people, two phones (sharing, inviting, approving)

When the story is between two people (one shares, the other receives), show two phones side by side. In the
examples below Alex shares an item and Sam approves it.

1. **Two accounts linked in the product**, both seeded. Create the second through the product's own API, or, to avoid a
   verification email to a dead address, as a copy of the first user's row on staging.
2. **Two simulators of the same model**, one test each (`../templates/ShowcaseTemplate.swift`: `test_sender`,
   `test_receiver`; `../templates/take_two_phones.sh` runs and records both). `xcodebuild build-for-testing` once, then
   `test-without-building -xctestrun … -destination id=<udid>` for each, in parallel, with different `TEST_RUNNER_*`
   credentials. The tests coordinate through files in a shared folder ("ready-a", "ready-b", "go", "shared",
   "done"): the receiver waits for the sender's signal. Record both simulators at once.
3. **Edit both with the same segments**, so they stay in step; cut the sender's steps tightly and the receiver's
   waiting is cut with them.
4. **Rotato's CLI makes one-device scenes**: render each phone static (a "wide" cut held for the whole clip, 2:3
   canvas, same background; `--size 8k` gives 2880×4320, sharp at a close crop) and run `two_phone_camera.py` with
   framing marks per phone (`phone`: left/right/both, `box` in points, `width` in screen widths: 1.06 close, 1.12–1.18
   for a whole sheet). Open on "both" (who these people are), follow the sender close, pull out to "both" at the
   hand-off, follow the receiver, end on the receiver's result. Measure every framing on a ruler sheet; eyeballing
   put two of them 100 pt too high.
5. **Label who is who.** Close-ups of two phones running the same app look identical: owner feedback on the first
   clip of this kind was that it "keeps getting lost in meaning". Put a name tag over each phone in the wide shots and a
   short caption on each close-up ("Alex — creates it and adds Sam", "Sam — approves Alex's request"),
   drawn over the camera output with Pillow.
6. **Film the hand-off itself, and only that.** Cut the sender's generic steps (the same as a single-phone clip) and
   every loading screen: the story is "A shares → B gets a request → B accepts → it's B's". ~24 s.
   Check that the moment the story turns on is actually on screen in the recording: the app scrolled Sam's new
   row under a header, so the test now scrolls back and holds on it.
7. **Captions need a safe area and timing:** a top-left pill covered the item's name in the opening close-up; at the
   bottom it covered the button being tapped. Start each caption after the camera has moved past what it would
   cover.
8. "Both" in 4:3 is necessarily small (two tall phones side by side): keep it to about 1.5 s at the start and at the
   hand-off.


Rendering each phone: a plan with `scene.configure` (`canvas_aspect_ratio: "2:3"`, the page background) and one
`wide` cut held for the clip's length composed from
`edited-scene.mp4` at `--size 8k`. iPhone 17 Pro Max: the screen sits at `705.2,565.2,1467.6,3187.6` px in that render.
