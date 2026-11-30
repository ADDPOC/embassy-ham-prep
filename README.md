# Embassy Ham License Prep

The Embassy Group's study program for the U.S. ham radio license exams. It works offline on Windows.

- **Three courses:** Technician (2026-2030 pool), General (2023-2027 pool) and Amateur Extra (2024-2028 pool).
- **Simple lessons:** each one has the key facts, a real-world scenario, a memory hook, what people commonly miss, and links to free public sources.
- **Most commonly missed topics** for each license, with links to official and free explanations.
- **The real exam questions:** every question in the official NCVEC pools (409 Technician, 423 General, 599 Extra), with the diagrams.
  - **Smart study:** 20 at a time. Brings back missed and unseen questions until each is answered right twice in a row. Can focus on one topic.
  - **Practice exam:** built exactly like the real test (one random question from every group), a new mix every time, graded with a topic breakdown.
  - **Fix my misses:** drills only the questions answered wrong.
  - **Readiness check:** says "Ready to book" after 3 practice exams in a row at 85%+ and 80% of the pool mastered.
- **Read aloud:** a Listen button on every lesson, question, diagram and the cheat sheet, plus hands-free **Listen and learn** (reads a question, pauses, then reads the answer). Uses the computer's built-in voices, offline.
- **Diagram guide:** every exam diagram, with each numbered part explained, tips for spotting symbols, and every question that uses it.
- **Deep dive and Ask Claude:** a Deep dive button on lessons, questions, topics and diagrams, and an Ask Claude tutor for a back-and-forth conversation. In the Windows app these open a Claude chat in the browser with the question filled in (needs a free or paid Claude account).
- **Video lessons:** free YouTube courses for each license, plus topic videos on each lesson.
- **Printable PDFs:** one per course (lessons, diagram guide, video links, and two real-question practice exams with answer keys) and a formula and band-edge cheat sheet. **Open ... PDF to print** opens it in the PDF viewer (Ctrl+P to print). **Save a copy** saves it anywhere, for example to send to a phone.
- **Progress:** tick off lessons as you finish them. Progress is saved on that PC.

## Share it with someone (no GitHub needed)
GitHub builds a normal Windows installer: **Embassy-Ham-License-Prep-Setup-<version>.exe**, plus **How to install Embassy Ham License Prep.txt** (simple steps for the other person).
1. Open this repository's [Releases](../../releases) page and open the newest one.
2. Under **Assets**, click both files to download them.
3. Send both files by Google Drive, Dropbox or a USB stick. They double-click the Setup file. If Windows says it protected the PC, they click **More info**, then **Run anyway**.

A new Release is made by itself whenever the version number in `package.json` changes on `main`. You can also make one any time: [Actions](../../actions) tab → **Build Windows installer** → **Run workflow**.

## Updates for everyone
The app has an **Update** button (top of the window, under the title). It also checks quietly each time it opens and shows a green box when a new version is out. One click downloads the new Setup file from this repository's [Releases](../../releases) and installs it; progress is kept.
- To ship an update: raise `version` in `package.json` and push to `main`. GitHub builds the installer and makes the Release, and everyone's app offers it.
- This needs the repository to be **public**, so anyone can download Releases without signing in.

## Build it on your own PC (optional)
Double-click **Build Embassy Ham License Prep.bat**. It needs [Node.js LTS](https://nodejs.org). It builds **Embassy Ham License Prep.exe** (a single file, no install needed), puts an icon on your desktop and starts the program.

## Changing the course content
All lessons and links live in `content/content.py`. The official question pools live in `content/pools/` (from [russolsen/ham_radio_question_pool](https://github.com/russolsen/ham_radio_question_pool), a machine-readable copy of the [NCVEC](https://www.ncvec.org/) pools). When NCVEC releases a new pool or withdraws questions, replace the JSON and figures there. After any change:
1. Run `python content/build.py` (needs Python and `pip install reportlab`). This rebuilds `app/index.html`, `app/figures/` and the PDFs in `app/`.
2. Run `npm test`. It checks every question, figure and topic, and that no withdrawn question slipped in.
3. Raise the `version` in `package.json` and push. GitHub builds a new installer.

## Keeping it current
Question pools change on a set schedule:
- **General:** a new pool takes effect **July 1, 2027**.
- **Extra:** a new pool takes effect **July 1, 2028**.
- **Technician:** current pool runs to June 30, 2030.

Check [NCVEC](https://www.ncvec.org/) and the [ARRL withdrawn questions page](https://www.arrl.org/withdrawn-questions) before each update.

## Files
| Path | What it is |
|---|---|
| `main.js`, `preload.js` | The desktop app window and its PDF buttons |
| `app/` | The study page and PDFs the app shows |
| `content/` | Source for the lessons, PDFs and page (`content.py`, `make_pdfs.py`, `template.html`, `build.py`) |
| `assets/` | App icon (made by `content/make_icon.py` from the tower drawing in `content/tower.py`) |
| `share/` | Install steps that go out with each Release |
| `test/` | Checks run before every build |
