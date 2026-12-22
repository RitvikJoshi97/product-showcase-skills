# Native iOS apps (iPhone, simulator)

Tested on a production SwiftUI app, including a two-phone share. Scripts in `../scripts/`,
templates in `../templates/`.

1. **Data.** Use staging or a local API, a demo account and a seed script. Check that every feature the flow uses
   has its data there: an empty search catalogue makes every search return nothing until it is imported.
2. **Drive the app with your own XCUITest** in a scratch copy (`git archive <branch>`), never the real checkout.
   Template: `../templates/ShowcaseTemplate.swift` (helpers: `mark`, `step`, `signal`, `appear`,
   `emptyField`, `pullToRefresh`; ADAPT `signIn`, `dismissPrompts`, `prepare`). Xcode 16 synchronized groups pick up a new file in `<App>UITests/`. Build once and run
   with `../templates/run_ui_test.sh` (credentials from a private JSON file, the app's launch environment as
   `APP_ENV="KEY=VALUE;…"`); the test runner writes screenshots and marks straight to a host path. Explore first: screenshot plus `app.debugDescription` at each step to learn real labels and frames.
   - If the scheme's other test targets don't build, take them out of the scratch scheme's `TestableReference`s.
   - **Sign the scratch build to run locally** (`CODE_SIGN_IDENTITY=- CODE_SIGNING_ALLOWED=YES CODE_SIGNING_REQUIRED=NO
     CODE_SIGN_STYLE=Manual DEVELOPMENT_TEAM=`), not `CODE_SIGNING_ALLOWED=NO`: an unsigned build has no entitlements,
     so HealthKit (and anything else entitlement-gated) fails, and the app shows its "access denied" state on camera.
     With the signed build the real permission sheet appears: tap "Turn On All", then "Allow", before "ready".
   - Point the app at staging with a launch env var (check `APIClient`); `SIMCTL_CHILD_<NAME>` for `simctl launch`.
     **An app whose variable is missing usually talks to production**: set `REQUIRE_HOST` (the template refuses to
     run otherwise).
   - If the app's network monitor reports the simulator offline (no request reaches the server's log), add an env
     switch in the scratch copy that keeps it online.
   - One `typeText("…")` per field; per-character calls take 0.4 s each.
   - With several identical empty fields (a second ingredient row), pick the empty one by its value, not `firstMatch`.
   - **Prompts on a timer:** some coach marks appear after a few seconds of idle time (for example a how-to card after
     ~5 s, once per session), so they never show while exploring and then pop up mid-take. Provoke them off camera
     before "ready" (open the sheet, wait, dismiss, cancel).
   - **Check where the result lands** in the explore run: lists re-sort, and ties (dates stored at midnight) can put
     a new item at the bottom, off screen. Use `scrollIntoView` (one try per drag; each costs ~2 s of recording).
   - **Takes run long:** every XCUITest query or tap adds 0.5–1 s, so a 17 s script records in ~26 s. Script the
     pauses short and cut the rest.
   - **The "AutoFill" bubble:** iOS shows it when a test taps a field that already has keyboard focus (sheets
     often focus their first field). Use the template's `typeStep`, which only taps an unfocused field.
   - **Free-plan limits fill up across takes** (such as three imports a week), and the next take films a
     paywall. Know the limits of the flow you record; reset the usage counter on staging, or use a paid demo plan.
   - **Reset scripts must match what the app writes:** an app may capitalise a list's name ("Launch Plan") and an
     exact-match reset then leaves the old list on camera. Match case-insensitively, and check the start screen in every take.
   - **A take script that clears its output folder** clears anything else kept there (render plans): keep renders
     and plans in a separate folder.
   - **To put a new item first in a sorted list** without scrolling, make it the only one with today's date for the
     take (stash the others' readings on staging and restore them afterwards), rather than scrolling on camera.
   - **Explore before scripting a take:** a test that taps through the flow and saves a screenshot and the element
     tree at each step. A button may open its form by itself (a second tap then fails as "not
     hittable"), what looks like a chip may be a menu the app fills in, and an exploration run may leave a saved
     draft that the next take types into. Clear drafts before every take.
   - **iOS's one-time keyboard tip** ("Speed up your typing…", Continue) appears the first time a simulator's
     keyboard shows: dismiss it in preparation, off camera.
   - **Every take leaves data behind, and it changes the numbers on camera.** Clips of a tracker start from different
     totals if each take's entry stays in the log. Reset what a take creates before *and*
     after it, and check that clips meant to show the same day start from the same values.
   - **Clips on one page should tell one day, in page order:** a review compared the numbers clip by clip (a total at the
     end of one should match the start of the next). Plan the day's numbers across all the clips,
     set the account to each clip's starting point before its take, and record by daylight so forms don't say
     "Evening · 12:20 AM".
   - **Retaking a clip without redoing its camera:** anchor each edit segment to the take's step marks (e.g.
     `[portions + 0.04, portions + 3.04]`) instead of fixed record times. The edited timeline then matches the old one
     beat for beat, and its framing marks and caption timings carry over; check with a ruler at the old beat times.
   - **Seeds relative to "today" go stale at midnight.** Re-seed, or move the demo user's dated rows forward a day
     (a small script kept beside the takes), before a take on a new day.
   - **The server may rewrite what the test types** (an abbreviation stored in its long form): look up
     elements by what the app shows, and make the staging scripts use the stored name.
   - **No data for a feature on staging** (an empty recommendations list): change the story rather than staging, or ask the
     owner before generating data there.
   - **Before "ready", clear leftovers:** open and discard any saved draft, close the app's coach marks, and delete
     what a previous take created (a reset script through the API), so nothing stale shows on camera.
3. **Record:** `../templates/take_clip.sh`. The test writes "ready"; the script starts `simctl io … recordVideo`,
   notes the wall time when simctl prints "Recording started", then writes "go". The test logs each step's wall time
   and `element.frame` (`marks.json`). A tap shows on screen about 0.45 s after its mark.
4. **Find the pauses:** `pauses.py raw.mov`. A test leaves 2–4 s still between steps; a flow of nine steps recorded
   at 38 s became 24 s.
5. **Edit:** `edit_recording.py clip/ <keep segments> --payoff-at T --hold-end 1.6`. It converts to constant 30 fps
   (simctl's variable frame rate makes raw seeks land seconds off), keeps the segments, draws tap rings and shifts the
   marks. Keep about 0.3 s around each tap and about 1.3 s on anything to read (search results). **End the last
   segment before the recording's final still stretch:** simctl stamps its last frame (the home screen, once the test
   quits the app) straight after the last real change, and `--hold-end` freezes the payoff instead. Give Rotato
   `edited-scene.mp4` (padded): screen media that ends with the composition shows the phone's home screen.
6. **Framing marks:** `ruler_sheet.py edited.mp4 out.jpg --view 440x956 --times …` puts a ruler in points on frames.
   Write one mark per moment worth seeing, with a box around what matters and its own `size` (readable zooms: `../../shot-director/references/devices.md`): the opening (a little
   wider), each control, **each screen event** (a sheet rising, results arriving: the whole sheet or list), and the
   payoff. Don't make one frame hold two things far apart (Save at the top, a new row at the bottom): split it into
   two marks.
7. **Plan and check:** `follow_plan.py marks-framed.json edited.mp4 plan.json --aspect 4:3 --screen … --view 440x956`, then
   `check_plan.py scene.rotato plan.json marks-framed.json check.jpg`. Look at every frame, plus the moments when
   results arrive. Then `compose` and `web_assets.py --ui --no-webm --crf 28 --play-once`.


Status bar: `xcrun simctl status_bar <udid> override --time 9:41 --batteryState charged --batteryLevel 100
--cellularBars 4 --wifiBars 3 --dataNetwork wifi --operatorName ""` before capturing; `clear` afterwards.
