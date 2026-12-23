// Layout check in headless Chrome: node website/check_layout.mjs [screenshot-folder]
// Serves docs/ under /openwaf/ itself. Needs Node 22+ and google-chrome or chromium.
import { spawn, execSync } from "node:child_process";
import { createServer } from "node:http";
import { readFile, writeFile, mkdtemp, rm } from "node:fs/promises";
import { readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";

const root = path.resolve(import.meta.dirname, "..");
const shots = process.argv[2];
const types = { ".html": "text/html", ".css": "text/css", ".png": "image/png", ".md": "text/markdown", ".txt": "text/plain" };
const server = createServer(async (req, res) => {
  let file = decodeURIComponent(new URL(req.url, "http://x").pathname).replace(/^\/openwaf\//, "");
  if (file === "" || file.endsWith("/")) file += "index.html";
  try { const body = await readFile(path.join(root, "docs", path.normalize("/" + file)));
    res.writeHead(200, { "content-type": types[path.extname(file)] ?? "application/octet-stream" }); res.end(body);
  } catch { res.writeHead(404); res.end(); }
});
await new Promise(r => server.listen(0, "127.0.0.1", r));
const base = `http://127.0.0.1:${server.address().port}/openwaf/`;

const chrome = ["google-chrome", "chromium"].find(c => { try { execSync(`command -v ${c}`); return true; } catch { return false; } });
const profile = await mkdtemp(path.join(tmpdir(), "openwaf-web-"));
const proc = spawn(chrome, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--no-first-run", "about:blank"]);
const endpoint = await new Promise((resolve, reject) => {
  proc.stderr.on("data", d => { const m = /ws:\/\/127[^\s]+/.exec(d); if (m) resolve(m[0]); });
  proc.on("exit", () => reject(new Error("chrome exited")));
});
const socket = new WebSocket(endpoint);
await new Promise(r => socket.addEventListener("open", r));
let next = 0; const waiting = new Map(), events = [];
socket.addEventListener("message", e => { const m = JSON.parse(e.data);
  if (m.id) { waiting.get(m.id)(m); waiting.delete(m.id); } else events.push(m); });
const send = (method, params = {}, sessionId) => new Promise((resolve, reject) => {
  const id = ++next; waiting.set(id, m => m.error ? reject(new Error(m.error.message)) : resolve(m.result));
  socket.send(JSON.stringify({ id, method, params, sessionId }));
});
const { targetId } = await send("Target.createTarget", { url: "about:blank" });
const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
await send("Page.enable", {}, sessionId);
await send("Emulation.setScriptExecutionDisabled", { value: true }, sessionId);
const evaluate = async expression => (await send("Runtime.evaluate", { expression, returnByValue: true }, sessionId)).result.value;

const pages = readFileSync(path.join(root, "website/generated.txt"), "utf8").split("\n").filter(f => f.endsWith(".html"));
const problems = [];
for (const width of [320, 375, 768, 1024, 1440]) {
  await send("Emulation.setDeviceMetricsOverride", { width, height: 900, deviceScaleFactor: 1, mobile: width < 800 }, sessionId);
  for (const file of pages) {
    events.length = 0;
    await send("Page.navigate", { url: base + file.replace(/index\.html$/, "") }, sessionId);
    while (!events.some(e => e.method === "Page.loadEventFired")) await new Promise(r => setTimeout(r, 20));
    const found = JSON.parse(await evaluate(`JSON.stringify((() => {
      const w = document.documentElement.clientWidth, out = [];
      if (document.documentElement.scrollWidth > w + 1) out.push("page scrolls sideways: " + document.documentElement.scrollWidth);
      for (const i of document.images) if (!i.complete || !i.naturalWidth) out.push("broken image " + i.src);
      const logo = document.querySelector(".publisher img").getBoundingClientRect();
      if (w - logo.right > Math.max(40, (w - 1152) / 2 + 40)) out.push("publisher logo is not at the right edge");
      for (const s of document.querySelectorAll("svg.diagram")) {
        if (!s.getBoundingClientRect().width) continue;
        const scale = s.getBoundingClientRect().width / s.viewBox.baseVal.width;
        const small = Math.min(...[...s.querySelectorAll("text")].map(t => parseFloat(getComputedStyle(t).fontSize) * scale));
        if (small < 9) out.push("diagram text is " + small.toFixed(1) + "px");
      }
      return out;
    })())`));
    problems.push(...found.map(p => `${width}px ${file}: ${p}`));
    if (shots && ["index.html", "deployment/index.html", "about/index.html"].includes(file) && [320, 768, 1440].includes(width)) {
      const { data } = await send("Page.captureScreenshot", { captureBeyondViewport: true,
        clip: { x: 0, y: 0, width, height: await evaluate("document.documentElement.scrollHeight"), scale: 1 } }, sessionId);
      await writeFile(path.join(shots, `${file.split("/")[0].replace(".html", "")}-${width}.png`), Buffer.from(data, "base64"));
    }
  }
}
socket.close(); proc.kill(); server.close();
await new Promise(r => proc.on("exit", r)); await rm(profile, { recursive: true, force: true });
console.log(problems.join("\n") || `layout: ${pages.length} pages at 5 widths, scripting off, no problems`);
process.exit(problems.length ? 1 : 0);
