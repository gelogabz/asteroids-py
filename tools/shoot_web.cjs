// One-shot: load the pygbag web build, wait for the game to boot, click in,
// and capture a screenshot. Run with:
//   NODE_PATH=/Users/gelo/web-projects/gelobaring-intro/node_modules \
//     node tools/shoot_web.cjs http://localhost:8123 out.png
const { chromium } = require("playwright");

const url = process.argv[2] || "http://localhost:8123";
const out = process.argv[3] || "docs/screenshots/browser.png";

(async () => {
  const browser = await chromium.launch({
    args: ["--use-gl=swiftshader", "--enable-unsafe-swiftshader"],
  });
  const page = await browser.newPage({
    viewport: { width: 1280, height: 800 },
  });
  page.on("console", (m) => console.log("[console]", m.type(), m.text()));
  page.on("pageerror", (e) => console.log("[pageerror]", e.message));
  await page.goto(url, { waitUntil: "load" });
  // Give the WebAssembly runtime time to download, compile and start.
  await page.waitForTimeout(40000);
  await page.mouse.click(640, 400);
  await page.waitForTimeout(3000);
  // Press space to begin a run, then a little action.
  await page.keyboard.press("Space");
  await page.waitForTimeout(3000);
  await page.screenshot({ path: out });
  console.log("saved", out);
  await browser.close();
})();
