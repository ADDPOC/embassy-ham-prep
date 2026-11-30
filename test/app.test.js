// Quick checks that the app's files are all there and match each other.
// Run with: npm test
const fs = require("fs");
const path = require("path");
const assert = require("assert");

const root = path.join(__dirname, "..");
const read = (f) => fs.readFileSync(path.join(root, f), "utf8");

const html = read("app/index.html");
const main = read("main.js");

// The page has its course data baked in (no internet needed).
assert(!html.includes("__DATA__"), "app/index.html still has the __DATA__ placeholder; run content/build.py");
const m = html.match(/const DATA = (\{.*?\});\r?\n/s);
assert(m, "course data not found in app/index.html");
const data = JSON.parse(m[1].replace(/<\\\//g, "</"));
assert.deepStrictEqual(data.courses.map((c) => c.id), ["tech", "general", "extra"]);

for (const c of data.courses) {
  assert(c.lessons.length >= 5, `${c.name} has too few lessons`);
  for (const l of c.lessons) for (const ln of l.links) assert(/^https:\/\//.test(ln.url), `bad link ${ln.url}`);
}

// The official question pools are baked in, complete and well-formed.
const pm = html.match(/const POOLS = (\{.*?\});\r?\n/s);
assert(pm, "question pools not found in app/index.html");
const pools = JSON.parse(pm[1].replace(/<\\\//g, "</"));
const expect = { tech: [35, 400], general: [35, 400], extra: [50, 590] };   // [groups = exam questions, minimum pool size]
for (const c of data.courses) {
  const rows = pools[c.id];
  assert(rows && rows.length >= expect[c.id][1], `${c.id} pool looks incomplete (${rows && rows.length})`);
  const groups = new Set(rows.map((r) => r[0].slice(0, 3)));
  assert.strictEqual(groups.size, c.questions, `${c.id}: ${groups.size} question groups but the exam has ${c.questions} questions`);
  const ids = new Set();
  for (const [id, q, ans, cor, fig] of rows) {
    assert(!ids.has(id), `duplicate question ${id}`); ids.add(id);
    assert(q && ans.length === 4 && ans.every(Boolean), `${id} is malformed`);
    assert(Number.isInteger(cor) && cor >= 0 && cor < 4, `${id} has no valid answer`);
    if (fig) assert(fs.existsSync(path.join(root, "app", "figures", fig)), `${id} needs missing figure ${fig}`);
  }
  for (const s of new Set(rows.map((r) => r[0].slice(0, 2)))) assert(c.subelements[s], `${c.id} has no topic name for ${s}`);
}
// Diagram guide covers every figure the pools use, and video links are real YouTube links.
const usedFigs = new Set(Object.values(pools).flat().map((r) => r[4]).filter(Boolean));
const guideFigs = new Set(Object.values(data.diagrams).flat().map((d) => d.fig));
for (const f of usedFigs) assert(guideFigs.has(f), `diagram guide is missing ${f}`);
for (const c of data.courses) for (const v of c.videos) assert(/^https:\/\/www\.youtube\.com\//.test(v.url), `bad video link ${v.url}`);
// Questions withdrawn by NCVEC must never appear.
const all = new Set(Object.values(pools).flat().map((r) => r[0]));
for (const w of ["G1A04", "G1C09", "G8C01", "G1E09", "G1C08", "G1C10", "G6B09", "E4D05", "E2A13"]) assert(!all.has(w), `withdrawn question ${w} is in the pool`);

// Every PDF the page offers exists, is a real PDF, and main.js allows it.
const pdfs = [...html.matchAll(/"(ham-prep-[a-z-]+\.pdf)"/g)].map((x) => x[1]);
assert(pdfs.length === 4, "expected 4 PDFs in the page");
for (const p of pdfs) {
  const buf = fs.readFileSync(path.join(root, "app", p));
  assert(buf.slice(0, 5).toString() === "%PDF-", `${p} is not a PDF`);
  assert(main.includes(`"${p}"`), `main.js does not allow ${p}`);
}

// The installer's icon is there.
assert(fs.existsSync(path.join(root, "assets", "icon.ico")), "assets/icon.ico is missing");

// Update helpers
const upd = require(path.join(root, "update.js"));
assert.strictEqual(upd.compareVersions("1.10.0", "1.9.3"), 1);
assert.strictEqual(upd.compareVersions("v1.2.0", "1.2.0"), 0);
assert.strictEqual(upd.compareVersions("1.2.0", "1.3.0"), -1);
assert(upd.isTrustedAssetUrl("https://github.com/ADDPOC/embassy-ham-prep/releases/download/v1.3.0/Embassy-Ham-License-Prep-Setup-1.3.0.exe"));
assert(!upd.isTrustedAssetUrl("https://evil.example.com/ADDPOC/embassy-ham-prep/releases/download/v1/x.exe"));
assert(!upd.isTrustedAssetUrl("https://github.com/someone-else/repo/releases/download/v1/x.exe"));
const rel = upd.readRelease({ tag_name: "v9.9.9", html_url: "https://github.com/ADDPOC/embassy-ham-prep/releases/tag/v9.9.9",
  assets: [{ name: "Embassy-Ham-License-Prep-Setup-9.9.9.exe", size: 5, browser_download_url: "https://github.com/ADDPOC/embassy-ham-prep/releases/download/v9.9.9/Embassy-Ham-License-Prep-Setup-9.9.9.exe" }] }, JSON.parse(read("package.json")).version);
assert(rel.newer && rel.asset && rel.latest === "9.9.9", "release reading failed");
assert(!upd.readRelease({ tag_name: "v0.0.1", assets: [] }, "1.0.0").newer);

console.log("All app checks passed.");
