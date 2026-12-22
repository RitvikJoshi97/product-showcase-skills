// Records the demo page for the README clip. Adapted from product-clips/templates/record_desktop.mjs.
//   PW_DIR=<folder with playwright-core> CHROME_PATH=<chrome> APP_URL=<url> node record.mjs pick <outdir>
import { createRequire } from "node:module";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const require = createRequire(path.join(process.env.PW_DIR, "noop.js"));
const { chromium } = require("playwright-core");
const [FLOW, OUT] = process.argv.slice(2);
const W = 1008, H = 655, SCALE = 3;   // the MacBook shows the app in a macOS desktop: a smaller viewport at 3x keeps the UI readable
fs.mkdirSync(OUT, { recursive: true });
const frames = path.join(OUT, `${FLOW}-frames`);
fs.rmSync(frames, { recursive: true, force: true }); fs.mkdirSync(frames);

const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH });
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: SCALE, reducedMotion: "no-preference", locale: "en-GB",
  userAgent: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko)" });
// The pointer: a macOS arrow that follows mouse and drag events.
await ctx.addInitScript(() => {
  addEventListener("DOMContentLoaded", () => {
    const c = document.createElement("div");
    c.id = "rec-cursor";
    c.innerHTML = '<svg width="22" height="30" viewBox="0 0 22 30"><path d="M2 2 L2 24 L7.5 18.8 L11.4 27.4 L15 25.8 L11.2 17.4 L18.6 17.4 Z" fill="#111" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>';
    c.style.cssText = "position:fixed;left:0;top:0;width:22px;height:30px;z-index:2147483647;pointer-events:none;filter:drop-shadow(0 1px 1.5px rgba(0,0,0,.35));transform:translate(-200px,-200px)";
    document.documentElement.appendChild(c);
    // The recorder moves the pointer itself.
    window.__pt = (x, y) => { c.style.transform = `translate(${x - 2}px,${y - 2}px)`; };
    window.__clickRing = (x, y) => {
      const d = document.createElement("div");
      d.style.cssText = `position:fixed;left:${x - 16}px;top:${y - 16}px;width:32px;height:32px;border-radius:50%;background:rgba(84,88,230,.22);` +
        "border:1.5px solid rgba(84,88,230,.55);z-index:2147483646;pointer-events:none;transition:transform .4s ease-out,opacity .4s ease-out;transform:scale(.5)";
      document.documentElement.appendChild(d);
      requestAnimationFrame(() => { d.style.transform = "scale(1.15)"; d.style.opacity = "0"; });
      setTimeout(() => d.remove(), 500);
    };
  });
});
const p = await ctx.newPage(); p.setDefaultTimeout(8000);
const pause = (ms) => p.waitForTimeout(ms);
await p.goto(process.env.APP_URL || "http://localhost:5173"); await p.waitForSelector(".card"); await pause(600);
if (await p.evaluate(() => document.body.classList.contains("dark-mode"))) await p.keyboard.press("Meta+d");

const marks = [];
let t0 = 0, screen = "start", mx = W * 0.62, my = H * 0.72;
const mark = (label, box, extra = {}) => marks.push({ label, screen, t: +((Date.now() - t0) / 1000).toFixed(2), ...(box ? { box } : {}), ...extra });
const onScreen = (name) => { screen = name; };
const rbox = (b) => ({ x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height) });
// Glide the pointer with an ease-in-out, about 60 moves a second.
async function glide(x, y, ms = 520) {
  const sx = mx, sy = my, n = Math.max(8, Math.round(ms / 16));
  for (let i = 1; i <= n; i++) {
    const k = i / n, e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    const X = sx + (x - sx) * e, Y = sy + (y - sy) * e;
    await p.mouse.move(X, Y); await p.evaluate(([x, y]) => window.__pt(x, y), [X, Y]); await pause(12);
  }
  mx = x; my = y;
}
async function click(locator, label) {
  await locator.scrollIntoViewIfNeeded();
  const b = await locator.boundingBox();
  const x = b.x + b.width / 2, y = b.y + b.height / 2;
  mark(label, rbox(b));                    // logged as the move starts: the camera lands as the pointer does
  await glide(x, y); await pause(120);
  await p.evaluate(([x, y]) => window.__clickRing(x, y), [x, y]);
  await p.mouse.down(); await pause(60); await p.mouse.up();
}
async function typeText(text) { await p.keyboard.type(text, { delay: 60 }); }
async function payoff(locator, label, hold) {
  const b = await locator.boundingBox();
  mark(label, { ...rbox(b), payoff: true });
  await glide(Math.min(W - 40, b.x + b.width + 60), b.y + b.height + 50, 600);  // the pointer steps aside
  await pause(hold);
}

const flows = {
  // Pick a skill, copy its prompt.
  async pick() {
    await startRecording(); await pause(1900);
    await click(p.locator("[data-s=product-clips]"), "pick"); await pause(1600);
    await click(p.locator("#copy"), "copy"); await pause(500);
    await payoff(p.locator("#detail"), "copied", 2800);
  },
};

let cdp;
async function startRecording() {
  await p.mouse.move(mx, my); await p.evaluate(([x, y]) => window.__pt(x, y), [mx, my]);
  cdp = await ctx.newCDPSession(p);
  let n = 0;
  cdp.on("Page.screencastFrame", async ({ data, metadata, sessionId }) => {
    fs.writeFileSync(path.join(frames, `${String(n++).padStart(5, "0")}_${metadata.timestamp.toFixed(4)}.jpg`), Buffer.from(data, "base64"));
    await cdp.send("Page.screencastFrameAck", { sessionId }).catch(() => {});
  });
  await cdp.send("Page.startScreencast", { format: "jpeg", quality: 95, maxWidth: W * SCALE, maxHeight: H * SCALE, everyNthFrame: 1 });
  t0 = Date.now(); mark("start");
}

try { await flows[FLOW](); }
catch (e) { await p.screenshot({ path: path.join(OUT, `${FLOW}-error.png`) }); throw e; }
const endWall = Date.now() / 1000;
await cdp.send("Page.stopScreencast");
await browser.close();
fs.writeFileSync(path.join(OUT, `${FLOW}-marks.json`), JSON.stringify(marks, null, 2));
const files = fs.readdirSync(frames).filter((f) => f.endsWith(".jpg")).sort();
const ts = files.map((f) => parseFloat(f.split("_")[1]));
let list = "";
files.forEach((f, i) => { list += `file '${path.resolve(frames, f)}'\nduration ${(Math.max(0.001, (ts[i + 1] ?? endWall) - ts[i])).toFixed(4)}\n`; });
list += `file '${path.resolve(frames, files.at(-1))}'\n`;
fs.writeFileSync(path.join(OUT, `${FLOW}-frames.txt`), list);
execFileSync("ffmpeg", ["-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", path.join(OUT, `${FLOW}-frames.txt`), "-t", (endWall - ts[0]).toFixed(3),
  "-vf", `scale=3024:1964,fps=30,format=yuv420p`, "-c:v", "libx264", "-crf", "12", "-preset", "slow", path.join(OUT, `${FLOW}.mp4`)]);
console.log(`${files.length} frames → ${FLOW}.mp4`); console.log(JSON.stringify(marks.map((m) => [m.label, m.screen, m.t])));
