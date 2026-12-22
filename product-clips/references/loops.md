# Loops from a still (only when the page needs a loop)

The default for product clips is a recording that plays once (above). Use this only when there is nothing to
record and the page really wants a loop, such as a hero background. The approved pace still applies.

To turn a screenshot into a short clip that moves from the whole device to a detail and back:
1. Create a scene **per clip** with that screenshot. A plan can't be combined with a `--screen-media` override.
2. Plan a `shot_sequence` with `scene.configure` (opaque background = the page colour):
   - wide (`transition: "cut"`), hold about 1.2 s;
   - `close_up` on a `frame_region`, `move_duration` 0.9, `Out Sine`, hold about 3 s (reading time);
   - `wide` again, 0.9 s, `In Out Sine`, hold 0.6, so the last frame equals the first and the loop is seamless.
     (Moves of 1.6 s and more felt far too slow to the owner.)
3. **Measure the region in the frame the first shot shows.** If it rolls the camera (landscape iPad), measure
   in the rolled frame, not the upright scene. Check `frame --plan … --time <hold> --max-width 900` before rendering.
4. `rotato compose … --explain --preset movie-high --fps 30 --size 1080p --save-project clip.rotato`.
   Check the explanation for rotation, and a `contact-sheet` of the encoded movie.
5. Web: `web_assets.py --video-width 1280 --crf 28 --ui --no-webm` (see `showcase-orchestrator`). For flat UI the
   H.264 MP4 came out *smaller* than VP9 WebM, so ship the MP4 alone. Show a still for phones and
   `prefers-reduced-motion`.

