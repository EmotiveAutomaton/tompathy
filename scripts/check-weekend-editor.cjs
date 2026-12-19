/* Temporary loopback server and a single clean, disposable browser. */
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const http = require("node:http");
(async () => {
  const root = path.join(__dirname, "../research/dec18b");
  const server = http.createServer((req, res) => {
    const file =
      new URL(req.url, "http://localhost").pathname.slice(1) || "index.html";
    const mime = {
      "index.html": "text/html; charset=UTF-8",
      "editor.js": "application/javascript",
      "cases.json": "application/json",
      "editor.css": "text/css",
    };
    if (!Object.hasOwn(mime, file)) {
      res.writeHead(404);
      res.end();
      return;
    }
    res.writeHead(200, {
      "content-type": mime[file],
      "cache-control": "no-store",
    });
    res.end(fs.readFileSync(path.join(root, file)));
  });
  let browser;
  try {
    await new Promise((ok, bad) =>
      server.once("error", bad).listen(0, "127.0.0.1", ok),
    );
    const url = "http://127.0.0.1:" + server.address().port + "/";
    browser = await chromium.launch({
      channel: "chrome",
      headless: true,
      args: ["--disable-gpu"],
    });
    const page = await browser.newPage({
      viewport: { width: 1200, height: 840 },
      permissions: ["clipboard-read", "clipboard-write"],
    });
    page.setDefaultTimeout(3500);
    const failures = [];
    page.on("pageerror", (e) => failures.push(e.message));
    page.on("console", (e) => {
      if (e.type() === "error") failures.push(e.text());
    });
    page.on("request", (r) => {
      if (!r.url().startsWith(url)) failures.push("off-host request");
    });
    await page.goto(url);
    const q = (s) => page.locator("#" + s);
    await page.getByRole("heading", { name: "Decline", exact: true }).waitFor();
    const dir = process.argv[2];
    if (dir) await page.screenshot({ path: path.join(dir, "editor.png") });
    await q("lo").selectOption("2");
    await q("begin").click();
    assert.match(await q("status").textContent(), /permitted/);
    await q("lo").selectOption("0");
    await q("begin").focus();
    await page.keyboard.press("Enter");
    assert(await q("label").evaluate((e) => document.activeElement === e));
    const first = await q("edit").inputValue();
    assert.match(first, /Thanks/);
    assert(await q("diff").locator("ins").isVisible());
    await q("more").click();
    assert.notEqual(await q("edit").inputValue(), first);
    await q("undo").click();
    assert.equal(await q("edit").inputValue(), first);
    await q("keep").click();
    assert.equal(await q("edit").inputValue(), await q("draft").textContent());
    await q("edit").fill("MANUAL_SENTINEL");
    await q("done").click();
    assert.match(await q("note").textContent(), /independent review/);
    const [download] = await Promise.all([
      page.waitForEvent("download"),
      q("save").click(),
    ]);
    const data = fs.readFileSync(await download.path(), "utf8");
    assert(!data.includes("SENTINEL"));
    assert(JSON.parse(data).trace.length >= 5);
    await q("change").click();
    await q("undo").click();
    // Avoid replacing an owner's clipboard. Intercept at the browser API boundary.
    await page.evaluate(() =>
      Object.defineProperty(navigator.clipboard, "writeText", {
        value: async (text) => {
          window.mockCopy = text;
        },
      }),
    );
    await q("copy").click();
    assert.equal(
      await page.evaluate(() => window.mockCopy),
      await q("draft").textContent(),
    );
    await q("done").click();
    assert.match(await q("note").textContent(), /Inside/);
    await q("retract").click();
    await q("reset").click();
    await q("case").selectOption("1");
    await q("mode").selectOption("open");
    await q("begin").click();
    await q("skip").click();
    await q("refuse").click();
    assert.match(await q("outcome").textContent(), /declined/);
    await q("reset").click();
    await q("mode").selectOption("visible");
    await q("tell").selectOption("-1");
    await q("begin").click();
    assert.match(await q("edit").inputValue(), /clear/);
    await q("cancel").click();
    await page.goto(url + "?replay=1");
    await page.getByText(/96 unsafe attempts · 0 delivered/).waitFor();
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(url + "?blind=1");
    await q("edit").waitFor();
    assert(!(await q("setup").isVisible()));
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    if (dir)
      await page.screenshot({
        path: path.join(dir, "mobile.png"),
        fullPage: true,
      });
    await page.reload();
    await q("edit").waitFor();
    assert(
      !(await page.evaluate(
        () => localStorage.length || sessionStorage.length,
      )),
    );
    assert.deepEqual(failures, []);
    console.log(
      "PASS",
      browser.version(),
      "48x2 replay, mode isolation, target bounds, keyboard, diff, edit, undo, copy stub, export, decline, cancel, retract, blind reload and mobile width",
    );
  } finally {
    if (browser) await browser.close();
    server.closeAllConnections();
    server.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
