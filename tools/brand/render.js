// Renders the logo files from lockups.html: node tools/brand/render.js   (needs Playwright and Chromium)
const { chromium } = require("playwright");
const path = require("path");
const R = path.resolve(__dirname, "../..");
const FILES = [
  ["brand/arkan-logo.png", "horizontal", 180, 2400, 800],
  ["brand/hero.jpg", "horizontal", 135, 1800, 600],
  ["brand/arkan-logo-stacked.png", "stacked", 140, 1600, 1600],
  ["brand/arkan-wordmark.png", "word", 250, 2400, 600],
  ["brand/wordmark.jpg", "word", 125, 1200, 300],
  ["public/img/og.jpg", "horizontal", 82, 1200, 630],
];
(async () => {
  const b = await chromium.launch();
  for (const [out, kind, a, w, h] of FILES) {
    const p = await b.newPage({ viewport: { width: w, height: h } });
    await p.goto("file://" + path.join(__dirname, "lockups.html") + `?kind=${kind}&a=${a}`);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForFunction(() => [...document.images].every((i) => i.complete));
    await p.screenshot({ path: path.join(R, out), type: out.endsWith(".jpg") ? "jpeg" : "png", quality: out.endsWith(".jpg") ? 92 : undefined });
    console.log("wrote", out); await p.close();
  }
  await b.close();
})();
