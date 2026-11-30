"""Rebuild the app page and PDFs from content.py.
Run from this folder:  python build.py
Writes ../app/index.html and ../app/*.pdf (needs: pip install reportlab)."""
import json, os, shutil, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
app = os.path.join(here, "..", "app")
os.chdir(here)
subprocess.run([sys.executable, "content.py"], check=True)
subprocess.run([sys.executable, "make_pdfs.py"], check=True)
data = json.load(open("content.json"))
page = open("template.html", encoding="utf-8").read().replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
os.makedirs(app, exist_ok=True)
open(os.path.join(app, "index.html"), "w", encoding="utf-8").write(page)
for f in os.listdir("."):
    if f.endswith(".pdf"):
        shutil.move(f, os.path.join(app, f))
os.remove("content.json")
print("Built app/index.html and the PDFs.")
