// QA helper for the vintage-collage variant: seek to timestamps and screenshot frames.
import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import { fileURLToPath } from "node:url";
import { launchHeadlessBrowser } from "../tools/explainer-video/core/render/browser.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");

// --run <id> selects run/<id>; default to the single run under run/.
let args = process.argv.slice(2);
let runId = process.env.RUN_ID || process.env.RUN || null;
const runIdx = args.findIndex(a => a === "--run" || a.startsWith("--run="));
if (runIdx >= 0) {
  if (args[runIdx] === "--run") { runId = args[runIdx + 1]; args.splice(runIdx, 2); }
  else { runId = args[runIdx].split("=")[1]; args.splice(runIdx, 1); }
}
const runDirs = fs.existsSync(path.join(ROOT, "run"))
  ? fs.readdirSync(path.join(ROOT, "run")).filter(d => fs.existsSync(path.join(ROOT, "run", d, "run.json"))).sort()
  : [];
if (!runId) {
  if (runDirs.length === 1) runId = runDirs[0];
  else if (!runDirs.length) { console.error("no runs under run/"); process.exit(1); }
  else { console.error("pass --run <id>; available: " + runDirs.join(", ")); process.exit(1); }
}
const RUN_DIR = path.join(ROOT, "run", runId);
if (!fs.existsSync(path.join(RUN_DIR, "run.json"))) { console.error("unknown run " + runId); process.exit(1); }
const FILM = path.join(ROOT, "stages", "03_render", "references", "vintage-collage");
const OUT = path.join(RUN_DIR, "03_render", "qa-vintage");
fs.mkdirSync(OUT, { recursive: true });

const MIME = { ".html": "text/html; charset=utf-8", ".json": "application/json; charset=utf-8", ".js": "text/javascript", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2", ".css": "text/css" };
const srv = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split("?")[0]);
  const p = path.join(FILM, u === "/" ? "index.html" : u);
  if (!p.startsWith(FILM) || !fs.existsSync(p)) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { "Content-Type": MIME[path.extname(p)] || "application/octet-stream" });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => srv.listen(0, "127.0.0.1", r));
const port = srv.address().port;

const timeline = JSON.parse(fs.readFileSync(path.join(RUN_DIR, "01_script", "timeline.json"), "utf8"));
let times = [];
if (args.length && args[0] === "--frac") {
  const fr = Number(args[1] || 0.7);
  times = timeline.beats.map(b => [b.id, b.start + (b.end - b.start) * fr]);
} else if (args.length && args[0] === "--nsnap") {
  times = timeline.beats.map(b => [b.id, b.start + (b.end - b.start) * 0.80]);
} else if (args.length) {
  times = args.map(x => [x, Number(x)]);
} else {
  times = timeline.beats.map(b => [b.id, b.start + (b.end - b.start) * 0.72]);
}

const browser = await launchHeadlessBrowser();
const ctx = await browser.newContext({ viewport: { width: 1920, height: 1080 } });
const page = await ctx.newPage();
page.on("console", m => { if (m.type() === "error") console.log("PAGE ERR:", m.text()); });
page.on("pageerror", e => console.log("PAGE EXC:", e.message));
await page.goto(`http://127.0.0.1:${port}/index.html?aspect=16:9&capture=1`, { waitUntil: "networkidle" });
await page.waitForFunction(() => window.READY === true, null, { timeout: 30000 });
for (const [id, t] of times) {
  await page.evaluate(tt => window.seekTo(tt), t);
  const f = path.join(OUT, `${id}_${Number(t).toFixed(1)}.png`);
  await page.screenshot({ path: f });
  console.log("saved", f);
}
await browser.close();
srv.close();
