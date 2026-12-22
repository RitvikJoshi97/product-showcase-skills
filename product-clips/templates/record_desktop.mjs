// TEMPLATE (a desktop app served by a dev server): copy and rewrite the flows and selectors for your app.
// Set APP_URL to the dev server. See SKILL.md.
// Records real flows as video for a MacBook Pro 14 in Rotato.
//   node record_desktop.mjs <flow> <outdir>      flows: add, board
// Writes <flow>.mp4 (3024x1964: 1008x655 CSS at 3x) and <flow>-marks.json (time, box and screen of every step).
// A macOS-style pointer glides to each click (headless Chrome draws no cursor).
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
    // The recorder sets the pointer itself (drag events stop mouse moves). While an item is dragged, a copy of it
    // floats under the pointer, as macOS draws it (headless Chrome draws no drag image).
    let ghost = null, gx = 0, gy = 0, px = -200, py = -200;
    window.__pt = (x, y) => {
      px = x; py = y; c.style.transform = `translate(${x - 2}px,${y - 2}px)`;
      if (ghost) ghost.style.transform = `translate(${x - gx}px,${y - gy}px) rotate(2deg)`;
    };
    addEventListener("dragstart", (e) => {
      const card = e.target.closest && e.target.closest(".item"); if (!card) return;
      const r = card.getBoundingClientRect(); gx = px - r.left; gy = py - r.top;
      ghost = card.cloneNode(true);
      const cs = getComputedStyle(card);
      ghost.style.cssText = `position:fixed;left:0;top:0;width:${r.width}px;margin:0;z-index:2147483646;pointer-events:none;opacity:.97;` +
        `background:${cs.backgroundColor};border-radius:${cs.borderRadius};border:${cs.border};` +
        "box-shadow:0 14px 30px rgba(20,20,40,.18),0 3px 8px rgba(20,20,40,.12);transform-origin:30% 50%";
      card.parentElement.appendChild(ghost); window.__pt(px, py);
    }, true);
    const drop = () => { if (ghost) { ghost.remove(); ghost = null; } };
    addEventListener("dragend", drop, true); addEventListener("drop", () => setTimeout(drop, 0), true);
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
await p.goto(process.env.APP_URL || "http://localhost:5173"); await p.waitForSelector(".item");   // ADAPT: a selector that means "loaded" await pause(600);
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
// Drag a card onto a column: pick up, glide across (the app shows where it will land), drop.
async function drag(card, target, label) {
  const b = await card.boundingBox(), tb = await target.boundingBox();
  mark(label, rbox(b));
  await glide(b.x + 60, b.y + b.height / 2); await pause(150);
  await p.mouse.down(); await pause(120);
  const tx = tb.x + 60 + (b.width / 2 - 60) * 0, ty = tb.y + 40;
  mark(label + " drop", rbox({ x: tb.x, y: tb.y, width: tb.width, height: Math.min(tb.height, b.height + 40) }), { follow: 0.9 });  // the camera moves with the card
  await glide(tx, ty, 900); await pause(200);
  await p.mouse.up();
}
async function payoff(locator, label, hold) {
  const b = await locator.boundingBox();
  mark(label, { ...rbox(b), payoff: true });
  await glide(Math.min(W - 40, b.x + b.width + 60), b.y + b.height + 50, 600);  // the pointer steps aside
  await pause(hold);
}

// ADAPT: your flows. The labels and selectors below belong to a made-up invoicing app.
const flows = {
  // Add an item to a list, then drag it to the next stage.
  async add() {
    onScreen("list"); await startRecording(); await pause(1900);   // the whole Mac first
    const drafts = p.locator('section[aria-label="Draft"]');
    await click(drafts.getByRole("button", { name: "Add invoice" }), "add"); await pause(350);
    await typeText("Northwind, March"); await pause(250);
    await p.keyboard.press("Enter"); await pause(500);
    const row = drafts.locator(".item", { hasText: "Northwind, March" });
    await drag(row, p.locator('section[aria-label="Sent"]'), "drag"); await pause(700);
    await payoff(p.locator('section[aria-label="Sent"] .item', { hasText: "Northwind, March" }), "sent", 2600);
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
