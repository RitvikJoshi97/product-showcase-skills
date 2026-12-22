#!/usr/bin/env node
/*
 * Capture web-app screenshots at a device's exact screen size, ready for
 * mockup.py. Works for websites, web apps and desktop apps with a dev server
 * (Wails, Tauri, Electron renderer...).
 *
 *   node scripts/capture_web.mjs shots.json out/
 *
 * shots.json:
 * {
 *   "baseUrl": "http://localhost:5173",
 *   "screen": [3024, 1964],          // device screen px, from device_info.py
 *   "scale": 2,                      // CSS viewport = screen / scale
 *   "platform": "mac",               // "mac" sends a macOS user agent (so the app shows ⌘ shortcuts)
 *   "shots": [
 *     { "name": "list-light", "path": "/", "colorScheme": "light",
 *       "steps": [ { "waitFor": ".item" }, { "mouse": [1, 1] }, { "wait": 400 } ] },
 *     { "name": "details", "steps": [ { "click": "text=Northwind" }, { "wait": 400 } ] },
 *     { "name": "dark", "colorScheme": "dark", "steps": [ { "press": "Meta+2" }, { "eval": "document.body.classList.add('dark')" } ] },
 *     { "name": "landing-long", "path": "/", "fullPage": true }   // long still for Rotato Screen Scroll
 *   ]
 * }
 *
 * Steps run in order: waitFor <selector>, click <selector>, fill [selector, text],
 * press <key>, hover <selector>, mouse [x, y], wait <ms>, eval <js>, goto <path>.
 * Shots without "path" continue from the previous page state, so a sequence can
 * open a dialog, switch theme and so on. Use "fresh": true to reload first.
 *
 * Needs Playwright: `npm i -D playwright && npx playwright install chromium`, or
 * playwright-core plus Chrome (set CHROME_PATH, or it tries the installed Chrome).
 */
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(path.join(process.cwd(), "noop.js"));
function loadPlaywright() {
  for (const name of ["playwright", "playwright-core"]) {
    try {
      return require(name);
    } catch {}
  }
  console.error("Playwright isn't installed here. Run: npm i -D playwright && npx playwright install chromium");
  process.exit(69);
}

const [configPath, outDir] = process.argv.slice(2);
if (!configPath || !outDir) {
  console.error("usage: node capture_web.mjs shots.json out/");
  process.exit(64);
}
const config = JSON.parse(fs.readFileSync(configPath, "utf8"));
const [screenW, screenH] = config.screen;
const scale = config.scale ?? 2;
const viewport = { width: Math.round(screenW / scale), height: Math.round(screenH / scale) };
if (viewport.width * scale !== screenW || viewport.height * scale !== screenH) {
  console.warn(`! ${screenW}x${screenH} isn't divisible by scale ${scale}; screenshots will be resized to fit exactly.`);
}
const userAgents = {
  mac: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15",
  windows: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36",
  iphone: "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1",
  android: "Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36",
};

const { chromium } = loadPlaywright();
const launch = async () => {
  if (process.env.CHROME_PATH) return chromium.launch({ executablePath: process.env.CHROME_PATH });
  try {
    return await chromium.launch();
  } catch {
    return chromium.launch({ channel: "chrome" }); // the user's installed Google Chrome
  }
};
const browser = await launch();
const mobile = ["iphone", "android"].includes(config.platform);
const context = await browser.newContext({
  viewport,
  deviceScaleFactor: scale,
  isMobile: mobile,
  hasTouch: mobile,
  userAgent: userAgents[config.platform] ?? undefined,
  colorScheme: config.colorScheme ?? "light",
  reducedMotion: "reduce", // no half-finished transitions in stills
});
const page = await context.newPage();
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));

fs.mkdirSync(outDir, { recursive: true });
const url = (p) => new URL(p ?? "/", config.baseUrl).toString();
let loaded = false;

for (const shot of config.shots) {
  if (shot.colorScheme) await page.emulateMedia({ colorScheme: shot.colorScheme });
  if (shot.path !== undefined || shot.fresh || !loaded) {
    await page.goto(url(shot.path), { waitUntil: "networkidle" });
    loaded = true;
  }
  for (const step of shot.steps ?? []) {
    const [kind, value] = Object.entries(step)[0];
    if (kind === "waitFor") await page.waitForSelector(value);
    else if (kind === "click") await page.click(value);
    else if (kind === "fill") await page.fill(value[0], value[1]);
    else if (kind === "press") await page.keyboard.press(value);
    else if (kind === "hover") await page.hover(value);
    else if (kind === "mouse") await page.mouse.move(value[0], value[1]);
    else if (kind === "wait") await page.waitForTimeout(value);
    else if (kind === "eval") await page.evaluate(value);
    else if (kind === "goto") await page.goto(url(value), { waitUntil: "networkidle" });
    else throw new Error(`unknown step ${kind}`);
  }
  await page.waitForTimeout(shot.settle ?? 300);
  const file = path.join(outDir, `${shot.name}.png`);
  await page.screenshot({ path: file, fullPage: Boolean(shot.fullPage) });
  console.log(`${file}${shot.fullPage ? " (full page)" : ` ${screenW}x${screenH}`}`);
}

await browser.close();
if (errors.length) console.warn("! page errors:", errors);
