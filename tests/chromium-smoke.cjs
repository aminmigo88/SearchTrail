// Load the packaged extension into a real Chromium profile. Test pages and links are local fixtures.
const assert = require("node:assert/strict");
const { mkdtemp, rm } = require("node:fs/promises");
const os = require("node:os");
const path = require("node:path");
const { setTimeout: delay } = require("node:timers/promises");
const { chromium } = require("playwright");

async function until(read, description) {
  const deadline = Date.now() + 12000;
  while (Date.now() < deadline) {
    const value = await read();
    if (value) return value;
    await delay(100);
  }
  throw new Error("Timed out waiting for " + description);
}

// The actual buttons live inside a closed shadow root. Chromium can inspect that
// root from DevTools, so this test can tap the visible control without changing it.
async function tapControl(page, selector) {
  const client = await page.context().newCDPSession(page);
  try {
    const { root } = await client.send("DOM.getDocument");
    const { nodeId } = await client.send("DOM.querySelector", {
      nodeId: root.nodeId, selector: "[data-searchtrail]",
    });
    const { node } = await client.send("DOM.describeNode", { nodeId, depth: 1, pierce: true });
    const { object } = await client.send("DOM.resolveNode", { backendNodeId: node.shadowRoots[0].backendNodeId });
    const { result } = await client.send("Runtime.callFunctionOn", {
      objectId: object.objectId, arguments: [{ value: selector }], returnByValue: true,
      functionDeclaration: `function(sel) {
        const rect = this.querySelector(sel)?.getBoundingClientRect();
        return rect?.width && rect.height ? [rect.x + rect.width / 2, rect.y + rect.height / 2] : null;
      }`,
    });
    assert.ok(result.value, "Visible extension control: " + selector);
    await page.touchscreen.tap(...result.value);
  } finally {
    await client.detach();
  }
}

async function run() {
  const dir = path.resolve(__dirname, "../dist/chromium");
  const profile = await mkdtemp(path.join(os.tmpdir(), "searchtrail-chromium-"));
  let context;
  try {
    context = await chromium.launchPersistentContext(profile, {
      channel: "chromium",
      executablePath: process.env.CHROMIUM_EXECUTABLE_PATH || undefined,
      headless: true, hasTouch: true, isMobile: true, viewport: { width: 390, height: 844 },
      args: ["--disable-extensions-except=" + dir, "--load-extension=" + dir],
    });
    const worker = context.serviceWorkers()[0] || await context.waitForEvent("serviceworker");
    const readStorage = () => worker.evaluate(() => chrome.storage.local.get(null));
    async function visit(url) {
      return until(async () => {
        const data = await readStorage();
        return Object.entries(data).find(([key, node]) => key.startsWith("visit:") && node.url === url)?.[1];
      }, "a stored visit to " + url);
    }
    const src = "https://www.google.com/search?q=trail";
    const result = "https://result.test/first";
    const next = "https://result.test/next";
    const fixtures = new Map([
      [src, '<a href="' + result + '">Open result</a>'],
      [result, '<a href="' + next + '">Next page</a>'],
      [next, '<p>Next page</p>'],
    ]);
    await context.route("**/*", route => {
      const body = fixtures.get(route.request().url());
      if (!body) return route.abort();
      return route.fulfill({
        contentType: "text/html", headers: { "Content-Security-Policy": "script-src 'none'" },
        body: '<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><title>SearchTrail fixture</title>' + body,
      });
    });
    const search = context.pages()[0];
    await search.goto(src);
    const root = await visit(src);
    const newTab = context.waitForEvent("page");
    await search.getByRole("link", { name: "Open result" }).tap();
    const child = await newTab;
    await child.waitForURL(result);
    const first = await visit(result);
    assert.equal(first.parentId, root.id, "New result tab should link to the search");
    await child.getByRole("link", { name: "Next page" }).tap();
    const second = await visit(next);
    assert.equal(second.parentId, first.id, "Same-tab navigation should extend the trail");
    await child.locator("[data-searchtrail]").waitFor({ state: "attached" });
    await tapControl(child, ".menu-launcher");
    await tapControl(child, ".nav button:nth-child(3)");
    await tapControl(child, ".page:not([hidden]) button.primary");
    await until(async () => (await readStorage()).bookmarks?.some(b => b.url === next), "the saved bookmark");
    await tapControl(child, ".launcher:not(.menu-launcher)");
    await child.waitForURL(result);
    await child.locator("[data-searchtrail]").waitFor({ state: "attached" });
    await tapControl(child, ".launcher:not(.menu-launcher)");
    await until(() => worker.evaluate(async url =>
      (await chrome.tabs.query({active: true, lastFocusedWindow: true}))[0]?.url === url, src), "the original search tab to activate");
    assert.equal(await child.evaluate(() => window.open("https://popup.test/", "_blank") === null), true,
      "A strict script CSP should still allow SearchTrail to block a scripted pop-up");
    await search.close();
    await child.bringToFront();
    await tapControl(child, ".launcher:not(.menu-launcher)");
    await child.waitForURL(src);
    console.log("PASS: new and same-tab trails, bookmark, return to open and closed sources, pop-up blocking under CSP.");
  } finally {
    try { await context?.close(); }
    finally { await rm(profile, { recursive: true, force: true }); }
  }
}
run().catch(error => { console.error(error); process.exitCode = 1; });
