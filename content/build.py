"""Rebuild the app page, figures and PDFs from content.py and the official pools.
Run from anywhere:  python content/build.py
Writes app/index.html, app/figures/*.png and app/*.pdf (needs: pip install reportlab pillow).

Question pools: content/pools/*.json are the official NCVEC pools in machine-readable
form, from https://github.com/russolsen/ham_radio_question_pool (see SOURCE_COMMIT).
To update a pool, replace its JSON (and figures) there and run this again."""
import json, os, shutil, subprocess, sys
from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
app = os.path.join(here, "..", "app")
os.chdir(here)

POOL_FILES = {"tech": "technician-2026-2030.json", "general": "general-2023-2027.json", "extra": "extra-2024-2028.json"}

def load_pools():
    pools = {}
    for cid, fn in POOL_FILES.items():
        rows = json.load(open(os.path.join("pools", fn), encoding="utf-8"))
        for q in rows:
            assert len(q["answers"]) == 4 and "ABCD"[q["correct"]] == q["correct_letter"], q["id"]
        pools[cid] = [[q["id"], q["question"], q["answers"], q["correct"], q["figure"], q["refs"].strip("[]")] for q in rows]
    return pools

def build_figures():
    out = os.path.join(app, "figures")
    os.makedirs(out, exist_ok=True)
    for f in sorted(os.listdir(os.path.join("pools", "figures"))):
        im = Image.open(os.path.join("pools", "figures", f)).convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))     # transparent figures need a white page
        im = Image.alpha_composite(bg, im).convert("L")
        box = Image.eval(im, lambda v: 255 - v).point(lambda v: 255 if v > 24 else 0).getbbox()   # trim empty margins
        if box:
            pad = 24
            im = im.crop((max(box[0]-pad, 0), max(box[1]-pad, 0), min(box[2]+pad, im.width), min(box[3]+pad, im.height)))
        if im.width > 1000:
            im = im.resize((1000, round(im.height * 1000 / im.width)), Image.LANCZOS)
        im.save(os.path.join(out, f), optimize=True)

if __name__ == "__main__":
    subprocess.run([sys.executable, "content.py"], check=True)
    pools = load_pools()
    json.dump(pools, open("pools.json", "w"))           # make_pdfs.py reads this
    os.makedirs(app, exist_ok=True)
    build_figures()
    subprocess.run([sys.executable, "make_pdfs.py"], check=True)
    data = json.load(open("content.json"))
    esc = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    import tower
    page = (open("template.html", encoding="utf-8").read()
            .replace("__TOWER_HERO__", tower.svg(stroke="#e8f1f3", waves="#f0a14a", extra_attrs='preserveAspectRatio="xMaxYMax meet"'))
            .replace("__TOWER_MINI__", tower.svg(stroke="currentColor", guy_opacity=0.5))
            .replace("__TOWER_MASK__", tower.data_uri(stroke="#000"))
            .replace("__DATA__", esc(data)).replace("__POOLS__", esc(pools)))
    open(os.path.join(app, "index.html"), "w", encoding="utf-8").write(page)
    for f in os.listdir("."):
        if f.endswith(".pdf"):
            shutil.move(f, os.path.join(app, f))
    os.remove("content.json"); os.remove("pools.json")
    print("Built app/index.html, app/figures and the PDFs.",
          {k: len(v) for k, v in pools.items()}, "questions")
