# Embassy Ham License Prep

The Embassy Group's study program for the U.S. ham radio license exams. It works offline on Windows.

- **Three courses:** Technician (2026-2030 pool), General (2023-2027 pool) and Amateur Extra (2024-2028 pool).
- **Simple lessons:** each one has the key facts, a real-world scenario, a memory hook, what people commonly miss, and links to free public sources.
- **Most commonly missed topics** for each license, with links to official and free explanations.
- **Practice quiz** for each course that shows the right answer and why.
- **Printable PDFs:** one per course plus a formula and band-edge cheat sheet. **Open ... PDF to print** opens it in the PDF viewer (Ctrl+P to print). **Save a copy** saves it anywhere, for example to send to a phone.
- **Progress:** tick off lessons as you finish them. Progress is saved on that PC.

## Share it with someone (no GitHub needed)
GitHub builds a normal Windows installer: **Embassy-Ham-License-Prep-Setup-<version>.exe**, plus **How to install Embassy Ham License Prep.txt** (simple steps for the other person).
1. Open this repository's [Releases](../../releases) page and open the newest one.
2. Under **Assets**, click both files to download them.
3. Send both files by Google Drive, Dropbox or a USB stick. They double-click the Setup file. If Windows says it protected the PC, they click **More info**, then **Run anyway**.

A new Release is made by itself whenever the version number in `package.json` changes on `main`. You can also make one any time: [Actions](../../actions) tab → **Build Windows installer** → **Run workflow**.

## Build it on your own PC (optional)
Double-click **Build Embassy Ham License Prep.bat**. It needs [Node.js LTS](https://nodejs.org). It builds **Embassy Ham License Prep.exe** (a single file, no install needed), puts an icon on your desktop and starts the program.

## Changing the course content
All lessons, quizzes and links live in `content/content.py`. After editing it:
1. Run `python content/build.py` (needs Python and `pip install reportlab`). This rebuilds `app/index.html` and the PDFs in `app/`.
2. Run `npm test` to check everything still matches.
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
| `assets/` | App icon |
| `share/` | Install steps that go out with each Release |
| `test/` | Checks run before every build |
