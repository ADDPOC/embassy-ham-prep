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
  for (const q of c.quiz) {
    assert(q.options.length === 4, `${c.name} quiz question needs 4 options: ${q.q}`);
    assert(q.a >= 0 && q.a < 4, `${c.name} quiz answer out of range: ${q.q}`);
  }
  for (const l of c.lessons) for (const ln of l.links) assert(/^https:\/\//.test(ln.url), `bad link ${ln.url}`);
}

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

console.log("All app checks passed.");
