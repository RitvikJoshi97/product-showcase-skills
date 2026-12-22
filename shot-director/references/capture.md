# Capturing screens at device size

Always capture at the exact pixel size Rotato reports for the device
(`device_info.py`). Use demo data. Look at each capture before rendering.

## Web apps, websites, desktop apps with a web UI

Use `rotato-screenshots/scripts/capture_web.mjs` (Playwright). Set `screen` to the
device's pixels and `scale` to 2 (laptops) or 3 (phones). The CSS viewport becomes
screen ÷ scale.

- **Desktop apps built on web tech** (Wails, Tauri, Electron): run the dev server with
  a separate data directory (e.g. `HOME=/tmp/demo wails dev`) and point `baseUrl`
  at it (the dev server's URL). Set `"platform": "mac"` so the app shows
  macOS shortcuts (⌘) if it adapts to the platform.
- **Dark mode:** set `colorScheme`, and also trigger the app's own toggle if it has one.
- **Long pages for scrolling video:** `"fullPage": true`. Rotato scrolls the still
  natively, so never cut it into frames.
- **Animations:** captures use `reducedMotion: "reduce"`; add a `wait` after
  interactions anyway.
- **Hover states:** `{"hover": "selector"}`, then capture. Move the mouse to a corner
  (`{"mouse": [1,1]}`) when no hover is wanted.
- **Readable on a laptop mockup:** Rotato's Mac scenes show the app as a window, smaller than
  the screen. Capture at 1008×655 CSS at 3× (3024×1965, crop one row) rather than 1512×982 at 2×.
  Keep 1512 at 2× only for a screen whose point is several side-by-side panels.
- **Phones (web pages only):** capture inside the safe area (440×860 CSS at 3× on an iPhone 17 Pro Max) and
  pad to the full screen with the page's own colours, so the Dynamic Island covers nothing.
- **First-run prompts:** new demo accounts show welcome dialogs, tours and set-up lists.
  Dismiss them in the capture script ("Skip", "Not now", "Hide"), or keep them when the
  prompt *is* the feature.
- **Behind Cloudflare:** scripted requests with a script's user agent can be refused
  (error 1010). Use a browser user agent for both API seeding and captures.

## iOS simulator

```bash
xcrun simctl boot "iPhone 17 Pro Max"            # same model as the Rotato device
xcrun simctl status_bar booted override --time "9:41" --batteryState charged \
    --batteryLevel 100 --cellularBars 4 --wifiBars 3 --dataNetwork wifi
xcrun simctl ui booted appearance dark           # or light
xcrun simctl io booted screenshot --type=png shots/home.png
xcrun simctl io booted recordVideo --codec=h264 shots/flow.mov   # Ctrl-C to stop
xcrun simctl status_bar booted clear
```
Simulator screenshots are already at the device's native pixel size.

To navigate the app and capture many screens, or to record a flow, drive it with an XCUITest in a scratch copy
(see `rotato-screenshots/SKILL.md` → *Native iOS apps*). Close the app's own coach marks and tips before each
screenshot ("Dismiss help", "Not now"). Check one screenshot first: a notification banner can sit over the status bar.

## Android emulator / device

```bash
adb shell settings put global sysui_demo_allowed 1
adb shell am broadcast -a com.android.systemui.demo -e command enter
adb shell am broadcast -a com.android.systemui.demo -e command clock -e hhmm 0941
adb shell am broadcast -a com.android.systemui.demo -e command battery -e level 100 -e plugged false
adb shell am broadcast -a com.android.systemui.demo -e command notifications -e visible false
adb exec-out screencap -p > shots/home.png
adb shell screenrecord --bit-rate 12000000 /sdcard/flow.mp4   # Ctrl-C, then: adb pull /sdcard/flow.mp4
adb shell am broadcast -a com.android.systemui.demo -e command exit
```
Pick an emulator whose resolution matches the Rotato device, or resize the capture
to the device's exact aspect ratio (pad with the app's background or crop; don't stretch).
Add `-e command network -e wifi show -e level 4 -e mobile show -e datatype none -e level 4` for full bars.

**An app hard-wired to production** (a base URL constant in the code): build a scratch copy from
`git archive HEAD` (tracked files only, so no keystore or local secrets), change the URL to staging, and
`./gradlew assembleDebug` with Android Studio's JDK (`JAVA_HOME=".../Android Studio.app/Contents/jbr/Contents/Home"`).
Run the emulator headless (`emulator -avd <name> -no-window -no-audio`). Drive it with `adb shell input` and find
controls with `uiautomator dump` (bounds of each node). Type credentials from the private file without printing
them; `input text` with characters escaped added a stray character once, so check the field's length (bullets) and
retype. Dismiss first-run tips by their content description ("Dismiss help").

**Web dashboards behind a login** (Playwright): wait for the form (`domcontentloaded`, then the password field),
not `networkidle`, which never settled on a site whose prefetches failed; then click away tours and consent prompts
("Skip tour", "No thanks") before the screenshot. For a MacBook mockup, capture 1008×655 CSS at 3×
(`../../rotato-screenshots/SKILL.md`).

## Native macOS apps

- Make the window fill the screen size you need, then capture only the window with
  `screencapture -l <windowid> -o shot.png` (`-o` drops the shadow). Find window ids
  with a small Swift/AppleScript helper or `GetWindowID`.
- Or capture the whole display at the target resolution (`screencapture -x shot.png`)
  with a clean desktop. Rotato's Mac scenes already add a desktop around the window,
  so a full-display capture inside it would show two desktops: prefer the window.
- Hide personal items: menu-bar extras, notifications (Focus mode), and desktop files.

## Screen recordings for video

Recording a flow for a clip (Playwright screencast for web and desktop apps, an XCUITest plus `simctl recordVideo` for
iOS, two simulators for two people) is in the `product-clips` skill. In short: record at the device's resolution,
mark every step, act at a human pace, and keep the raw recording; cutting and timing happen afterwards.

## Demo data on a real deployment

Prefer a local or staging stack. If only production is available, and the owner agrees:
- Make a clearly named **temporary** account. Avoid signup flows that send email to fake
  addresses, because bounces hurt the sender's reputation.
- Seed it through the product's own API.
- Keep anything public (store pages, share links) switched on only while capturing.
- Record what was created, so it can be removed afterwards.

**Changing a staging database directly** (marking a demo account verified, adding a second demo user without
sending email, importing a catalogue with the product's own tool) is sometimes the only way to stage a flow. Only on
staging or a local stack, only with the owner's agreement, and write down every change (what, where, how to undo it)
in the showcase README. Never on production.

Fix data that makes the product look broken before capturing: missing prices, "incomplete"
badges, empty states. Do it the way a real user would, not by editing screenshots.

## Privacy check before rendering

Look for real names, emails, tokens or API keys, internal URLs, notification
previews and personal photos. Re-capture rather than blur; blurs read as "something
to hide".
