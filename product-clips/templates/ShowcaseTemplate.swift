// Template: an XCUITest that captures stills and records flows for product clips.
// Copy into <App>UITests/ of a SCRATCH copy of the app (git archive <branch>), never the real checkout.
// Xcode 16 projects with synchronized groups pick the file up by themselves.
//
// Configuration comes from the environment (xcodebuild passes TEST_RUNNER_<NAME> to the runner as <NAME>):
//   ACCOUNT_EMAIL, ACCOUNT_PASSWORD   the demo account (from a private file, never committed)
//   APP_ENV                           launch environment for the app, "KEY=VALUE;KEY=VALUE" (e.g. API_BASE_URL=...)
//   OUT_DIR                           where screenshots, trees and marks.json go (a host path)
//   SYNC_DIR                          a folder shared with the take script / the other phone's test
//   REQUIRE_HOST                      optional: fail unless APP_ENV contains it (e.g. "api-stg."), because an app
//                                     whose API variable is missing usually talks to PRODUCTION
// Everything marked ADAPT is app-specific.
import XCTest

final class ShowcaseTemplate: XCTestCase {
    let app = XCUIApplication()
    var env: [String: String] { ProcessInfo.processInfo.environment }
    var out: URL { URL(fileURLWithPath: env["OUT_DIR"] ?? NSTemporaryDirectory()) }
    var sync: URL { URL(fileURLWithPath: env["SYNC_DIR"] ?? env["OUT_DIR"] ?? NSTemporaryDirectory()) }
    var marks: [[String: Any]] = []

    override func setUpWithError() throws {
        continueAfterFailure = true
        var launch: [String: String] = [:]
        for pair in (env["APP_ENV"] ?? "").split(separator: ";") {
            let kv = pair.split(separator: "=", maxSplits: 1).map(String.init)
            if kv.count == 2 { launch[kv[0]] = kv[1] }
        }
        app.launchEnvironment = launch
        if let host = env["REQUIRE_HOST"], !(env["APP_ENV"] ?? "").contains(host) {
            throw XCTSkip("APP_ENV doesn't point at \(host): refusing to run against another server")
        }
        app.launch()
        addUIInterruptionMonitor(withDescription: "alerts") { a in
            for b in ["Don’t Allow", "Don't Allow", "Not Now", "Allow"] where a.buttons[b].exists { a.buttons[b].tap(); return true }
            return false
        }
    }

    // MARK: - Helpers (generic)

    /// A full-resolution screenshot (device pixels) and, optionally, the accessibility tree: labels and frames.
    func shot(_ name: String, tree: Bool = true) {
        sleep(1)
        try? XCUIScreen.main.screenshot().pngRepresentation.write(to: out.appendingPathComponent("\(name).png"))
        if tree { try? app.debugDescription.write(to: out.appendingPathComponent("\(name).txt"), atomically: true, encoding: .utf8) }
    }

    /// Log a moment for the camera: wall time and the element's frame in points. Call it ~0.45 s before a tap
    /// (usleep(450_000); element.tap()) so the camera lands as the finger does.
    func mark(_ label: String, _ e: XCUIElement?, extra: [String: Any] = [:]) {
        var m: [String: Any] = ["label": label, "screen": "", "wall": Date().timeIntervalSince1970]
        if let e = e, e.exists { let f = e.frame; m["box"] = ["x": f.minX, "y": f.minY, "w": f.width, "h": f.height] }
        for (k, v) in extra { m[k] = v }
        marks.append(m)
        if let d = try? JSONSerialization.data(withJSONObject: marks, options: .prettyPrinted) {
            try? d.write(to: out.appendingPathComponent("marks.json"))
        }
    }

    /// Mark, pause, tap: the usual step. The pause gives the camera time to arrive.
    func step(_ label: String, _ e: XCUIElement) {
        _ = e.waitForExistence(timeout: 6)
        mark(label, e, extra: ["tap": true]); usleep(450_000); e.tap()
    }

    /// Mark a text field, focus it and type. Tapping a field that ALREADY has keyboard focus makes iOS show an
    /// "AutoFill" bubble on camera, and sheets often focus their first field themselves: only tap when not focused.
    func typeStep(_ label: String, _ field: XCUIElement, _ text: String) {
        _ = field.waitForExistence(timeout: 6)
        mark(label, field, extra: ["tap": true]); usleep(450_000)
        let focused = (field.value(forKey: "hasKeyboardFocus") as? Bool) ?? false
        if !focused { field.tap(); usleep(250_000) }
        field.typeText(text)
    }

    func signal(_ name: String) { try? name.write(to: sync.appendingPathComponent(name), atomically: true, encoding: .utf8) }
    func waitSignal(_ name: String, timeout: Double) {
        let url = sync.appendingPathComponent(name); let end = Date().addingTimeInterval(timeout)
        while !FileManager.default.fileExists(atPath: url.path) && Date() < end { usleep(100_000) }
    }

    /// Wait for an element without XCTest's own polling delays (waitForExistence can return seconds late).
    func appear(_ e: XCUIElement, timeout: Double = 10) -> Bool {
        let end = Date().addingTimeInterval(timeout)
        while !e.exists && Date() < end { usleep(150_000) }
        return e.exists
    }

    /// Of several identical fields (a second empty row), the one still empty.
    func emptyField(placeholder: String) -> XCUIElement {
        let q = app.textFields.matching(NSPredicate(format: "placeholderValue == %@", placeholder))
        for i in stride(from: q.count - 1, through: 0, by: -1) {
            let e = q.element(boundBy: i)
            if let v = e.value as? String, v.isEmpty || v == placeholder { return e }
        }
        return q.element(boundBy: max(0, q.count - 1))
    }

    /// Scroll until an element is in the visible band (by default the middle of the screen), at most `tries`
    /// drags. Each XCUITest drag costs ~2 s of recording, so it stops when the element stops moving (end of list).
    func scrollIntoView(_ e: XCUIElement, minY: CGFloat = 220, maxY: CGFloat = 620, tries: Int = 3) {
        for _ in 0..<tries {
            guard e.exists else { app.swipeUp(velocity: .slow); continue }
            let y = e.frame.midY
            if y >= minY && y <= maxY { return }
            let from = app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: y > maxY ? 0.75 : 0.3))
            let to = app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: y > maxY ? 0.4 : 0.65))
            from.press(forDuration: 0.05, thenDragTo: to, withVelocity: 500, thenHoldForDuration: 0.1)
            usleep(500_000)
            if abs(e.frame.midY - y) < 4 { return }   // didn't move: the list is at its end
        }
    }

    /// Pull to refresh on a scrolling screen.
    func pullToRefresh() {
        app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.25))
            .press(forDuration: 0.1, thenDragTo: app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.62)),
                   withVelocity: 450, thenHoldForDuration: 0.4)
    }

    // MARK: - App-specific (ADAPT)

    /// ADAPT: the app's sign-in. One typeText per field (per-character calls take 0.4 s each).
    func signIn() {
        if app.tabBars.buttons.firstMatch.waitForExistence(timeout: 4) { return }   // already signed in
        let email = app.textFields["Email"]; _ = email.waitForExistence(timeout: 10)
        email.tap(); email.typeText(env["ACCOUNT_EMAIL"] ?? "")
        let pw = app.secureTextFields["Password"]; pw.tap(); pw.typeText(env["ACCOUNT_PASSWORD"] ?? "")
        // ADAPT: tick any terms checkbox the button waits on, e.g.
        // app.buttons.matching(NSPredicate(format: "label CONTAINS[c] 'agree'")).firstMatch.tap()
        app.buttons["Login"].tap()
        _ = app.tabBars.buttons.firstMatch.waitForExistence(timeout: 20)
    }

    /// ADAPT: close the app's coach marks and tips before every screenshot or take.
    func dismissPrompts() {
        for label in ["Dismiss help", "Not now", "Not Now", "Maybe later"] {
            let b = app.buttons[label]
            if b.exists && b.isHittable { b.tap(); sleep(1) }
        }
    }

    /// ADAPT: get to the starting screen with nothing stale on it (discard drafts, scroll to the top).
    func prepare() {
        dismissPrompts()
        for _ in 0..<3 { app.swipeDown(velocity: .fast) }
        sleep(2)
    }

    // MARK: - Examples (ADAPT the flows)

    /// Explore: a screenshot and tree of each tab, to learn real labels and frames before scripting.
    @MainActor
    func test_explore() throws {
        shot("00-launch")                                   // whatever the app shows first
        signIn(); sleep(3); dismissPrompts()
        shot("01-signed-in")                                // if this is still the sign-in screen, adapt signIn()
        for (i, b) in app.tabBars.buttons.allElementsBoundByIndex.enumerated() {
            b.tap(); sleep(3); dismissPrompts(); shot(String(format: "%02d-%@", i + 2, b.label))
        }
    }

    /// One phone: wait for the take script's "go", then perform the flow, marking every step.
    @MainActor
    func test_clip() throws {
        signIn(); sleep(3); prepare()
        signal("ready"); waitSignal("go", timeout: 60)
        mark("start", nil)
        usleep(1_900_000)                                   // the opening framing
        step("open form", app.buttons["Add"])               // ADAPT
        let field = app.textFields.firstMatch; _ = appear(field)
        typeStep("name", field, "Example")
        step("save", app.buttons["Save"])
        usleep(1_500_000)
        mark("result", app.staticTexts["Example"].firstMatch, extra: ["payoff": true])
        usleep(3_500_000)
        mark("end", nil)
    }

    /// Two phones, sender side: the take script runs this on phone A and test_receiver on phone B.
    @MainActor
    func test_sender() throws {
        signIn(); sleep(3); prepare()
        signal("ready-a"); waitSignal("go", timeout: 60)
        mark("start", nil); usleep(2_400_000)
        step("share", app.buttons["Share"])                 // ADAPT: the sender's flow
        usleep(1_000_000); mark("sent", nil)
        signal("shared")
        waitSignal("done", timeout: 120); mark("end", nil)
    }

    /// Two phones, receiver side.
    @MainActor
    func test_receiver() throws {
        signIn(); sleep(3); prepare()
        signal("ready-b"); waitSignal("go", timeout: 60)
        mark("start", nil)
        waitSignal("shared", timeout: 120); usleep(1_200_000)
        mark("refresh", nil); pullToRefresh()
        let request = app.buttons["View"]                   // ADAPT: whatever shows the incoming item
        _ = appear(request, timeout: 15); usleep(700_000)
        step("open", request); usleep(1_400_000)
        step("accept", app.buttons["Approve"]); usleep(1_500_000)
        mark("result", nil, extra: ["payoff": true]); usleep(3_500_000)
        mark("end", nil)
        signal("done")
    }
}
