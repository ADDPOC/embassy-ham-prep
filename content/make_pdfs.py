import json, os, random
from xml.sax.saxutils import escape as esc
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, KeepTogether, ListFlowable, ListItem, Image)

D = json.load(open("content.json"))
INK = colors.HexColor("#14313f")
ACC = colors.HexColor("#b85c00")
SOFT = colors.HexColor("#e9f0f2")
WARN = colors.HexColor("#fbeee0")
MUTED = colors.HexColor("#5b6f78")

S = {
 "title": ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=26, leading=30, textColor=colors.white, spaceBefore=6),
 "tag": ParagraphStyle("tg", fontName="Helvetica", fontSize=11.5, leading=15, textColor=colors.HexColor("#c9d9de"), spaceAfter=10, rightIndent=2.4*inch),
 "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=INK, spaceBefore=12, spaceAfter=6),
 "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=12, leading=15, textColor=ACC, spaceBefore=8, spaceAfter=4),
 "body": ParagraphStyle("b", fontName="Helvetica", fontSize=10, leading=13.5),
 "small": ParagraphStyle("s", fontName="Helvetica", fontSize=8.5, leading=11, textColor=MUTED),
 "box": ParagraphStyle("bx", fontName="Helvetica", fontSize=9.6, leading=13),
 "link": ParagraphStyle("l", fontName="Helvetica", fontSize=9, leading=12, textColor=colors.HexColor("#0b5d7a")),
}

def P(t, s="body"): return Paragraph(t, S[s])

def bullets(items):
    return ListFlowable([ListItem(P(esc(i)), leftIndent=12) for i in items],
                        bulletType="bullet", start="•", leftIndent=12, bulletFontSize=8)

def boxed(label, text, bg):
    t = Table([[P(f"<b>{label}</b><br/>{esc(text)}", "box")]], colWidths=[6.9*inch])
    t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), bg), ("LEFTPADDING", (0,0), (-1,-1), 8),
                           ("RIGHTPADDING", (0,0), (-1,-1), 8), ("TOPPADDING", (0,0), (-1,-1), 6),
                           ("BOTTOMPADDING", (0,0), (-1,-1), 6)]))
    return t

def links(ls):
    return [P(f'<link href="{l["url"]}">{esc(l["title"])}</link><br/><font size="7.5" color="#5b6f78">{esc(l["url"])}</font>', "link") for l in ls]

import tower

BAND = 1.8 * inch
def cover_band(c, doc):
    """Dark night-sky band with the lattice tower across the top of the first page."""
    W, H = letter
    c.saveState()
    c.setFillColor(colors.HexColor("#0b1d26")); c.rect(0, H - BAND, W, BAND, stroke=0, fill=1)
    c.setFillColor(colors.HexColor("#f0a14a")); c.rect(0, H - BAND, W, 2, stroke=0, fill=1)
    p = c.beginPath(); p.rect(0, H - BAND, W, BAND); c.clipPath(p, stroke=0, fill=0)
    k = (BAND * 2.1) / 1070; ox = W - 1.55 * inch - 200 * k; oy = H - 0.12 * inch
    c.setStrokeColor(colors.white); c.setStrokeAlpha(0.32); c.setLineCap(1)
    for x1, y1, x2, y2, w, kind in tower.segments():
        c.setLineWidth(max(0.4, w * k * 1.4))
        c.line(ox + x1 * k, oy - (y1 + 70) * k, ox + x2 * k, oy - (y2 + 70) * k)
    c.setStrokeColor(colors.HexColor("#f0a14a")); c.setStrokeAlpha(0.75); c.setLineWidth(1.6)
    tx, ty = ox + 200 * k, oy - 104 * k
    for r in (38, 66, 94):
        rr = r * k * 1.2
        c.arc(tx - rr, ty - rr, tx + rr, ty + rr, 150, 60); c.arc(tx - rr, ty - rr, tx + rr, ty + rr, -30, 60)
    c.setFillColor(colors.HexColor("#f0a14a")); c.setFillAlpha(0.9); c.circle(tx, ty, 2.4, stroke=0, fill=1)
    c.setFillAlpha(1); c.setFillColor(colors.HexColor("#f0a14a")); c.setFont("Helvetica-Bold", 7.5)
    c.drawString(0.8 * inch, H - 0.42 * inch, "THE EMBASSY GROUP  \u00b7  AMATEUR RADIO")
    c.restoreState()

def footer(title):
    def f(c, doc):
        if doc.page == 1: cover_band(c, doc)
        c.saveState(); c.setFont("Helvetica", 8); c.setFillColor(MUTED)
        c.drawString(0.8*inch, 0.5*inch, f"Ham License Prep  |  {title}")
        c.drawRightString(7.7*inch, 0.5*inch, f"Page {doc.page}")
        c.restoreState()
    return f

POOL = {
 "tech": ("NCVEC 2026-2030 Technician question pool", "https://ncvec.org/index.php/2026-2030-technician-question-pool"),
 "general": ("NCVEC 2023-2027 General question pool", "https://www.ncvec.org/index.php/2023-2027-general-question-pool-release"),
 "extra": ("NCVEC 2024-2028 Extra question pool", "https://www.ncvec.org/index.php/2024-2028-extra-class-question-pool-release"),
}

PO = json.load(open("pools.json"))
FIG_DIR = os.path.join("..", "app", "figures")

def sort_key(g):  # pool order: T1..T9, then T0
    return g[0] + ("Z" if g[1] == "0" else g[1]) + g[2:]

def draw_exam(cid, seed):
    """One question at random from every group, like the real exam (fixed seed so each PDF build is repeatable)."""
    rnd = random.Random(seed)
    groups = {}
    for row in PO[cid]:
        groups.setdefault(row[0][:3], []).append(row)
    return [rnd.choice(groups[g]) for g in sorted(groups, key=sort_key)]

def diagram_guide(c):
    diags = D["diagrams"].get(c["id"], [])
    if not diags: return []
    st = [PageBreak(), P("Diagram guide", "h1"),
          P("These are the exact diagrams used on the exam. Every part is explained, with each exam question that uses the diagram and its answer.", "small")]
    for d in diags:
        img = Image(os.path.join(FIG_DIR, d["fig"]))
        w = min(4.6 * inch, img.imageWidth); img.drawHeight = img.imageHeight * w / img.imageWidth; img.drawWidth = w
        rows = [[P("<b>Label</b>", "box"), P("<b>What it is</b>", "box"), P("<b>How to spot it</b>", "box")]] + \
               [[P(esc(a), "box"), P(f"<b>{esc(b)}</b>", "box"), P(esc(t), "box")] for a, b, t in d["parts"]]
        t = Table(rows, colWidths=[0.9 * inch, 2.0 * inch, 4.0 * inch])
        t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), SOFT), ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#c9d6db")), ("VALIGN", (0,0), (-1,-1), "TOP")]))
        qs = [q for q in PO[c["id"]] if q[4] == d["fig"]]
        block = [P(esc(d["name"]), "h2"), P(esc(d["what"])), Spacer(1, 4), img, Spacer(1, 6)]
        st += [KeepTogether(block), t, Spacer(1, 4), bullets(d["tips"])]
        if qs:
            st += [P(f"Exam questions that use {esc(d['name'])}", "small")]
            st += [P(f"<font size='7.5' color='#5b6f78'>{q[0]}</font> {esc(q[1])} <b>Answer: {esc(q[2][q[3]])}</b>") for q in qs]
        st += [Spacer(1, 12)]
    return st

def practice_exam(c, n, seed):
    qs = draw_exam(c["id"], seed)
    st = [PageBreak(), P(f"Practice exam {n}: real test questions", "h1"),
          P(esc(f"{len(qs)} questions from the official {c['pool'].split(',')[0]}, one from each question group, the same way your real exam is built. "
                f"Pass with {c['pass']} correct. Circle your answers, then check them with the key at the end. The app makes a new exam every time."), "small"),
          Spacer(1, 6)]
    for i, (qid, text, ans, cor, fig, ref) in enumerate(qs, 1):
        block = [P(f"<b>{i}.</b> <font size='7.5' color='#5b6f78'>{qid}</font><br/><b>{esc(text)}</b>")]
        if fig:
            img = Image(os.path.join(FIG_DIR, fig))
            w = min(3.6 * inch, img.imageWidth)
            img.drawHeight = img.imageHeight * w / img.imageWidth; img.drawWidth = w
            block += [Spacer(1, 3), img]
        block.append(P("<br/>".join(f"&nbsp;&nbsp;&nbsp;{'ABCD'[j]}. {esc(o)}" for j, o in enumerate(ans))))
        block.append(Spacer(1, 8))
        st.append(KeepTogether(block))
    st += [Spacer(1, 6), P(f"Answer key: practice exam {n}", "h2")]
    rows, row = [], []
    for i, q in enumerate(qs, 1):
        row.append(f"{i}. {'ABCD'[q[3]]}")
        if len(row) == 10: rows.append(row); row = []
    if row: rows.append(row + [""] * (10 - len(row)))
    t = Table(rows, colWidths=[0.69 * inch] * 10)
    t.setStyle(TableStyle([("FONT", (0,0), (-1,-1), "Helvetica-Bold", 9), ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#c9d6db")),
                           ("BACKGROUND", (0,0), (-1,-1), SOFT)]))
    st += [t]
    return st

def course_pdf(c):
    fn = f"ham-prep-{c['id']}.pdf"
    doc = SimpleDocTemplate(fn, pagesize=letter, leftMargin=0.8*inch, rightMargin=0.8*inch,
                            topMargin=0.7*inch, bottomMargin=0.8*inch, title=f"{c['name']} License Prep")
    st = [P(f"{esc(c['name'])} License Prep", "title"), P(esc(c["tagline"]), "tag"), Spacer(1, 0.32 * inch)]
    facts = [["Exam", f"{c['element']}: {c['questions']} questions, pass with {c['pass']} correct"],
             ["Question pool", c["pool"]], ["Prerequisite", c["prereq"]], ["What it unlocks", c["unlocks"]]]
    t = Table([[P(f"<b>{a}</b>", "box"), P(esc(b), "box")] for a, b in facts], colWidths=[1.4*inch, 5.5*inch])
    t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), SOFT), ("VALIGN", (0,0), (-1,-1), "TOP"),
                           ("LINEBELOW", (0,0), (-1,-2), 0.5, colors.white), ("TOPPADDING", (0,0), (-1,-1), 5)]))
    st += [t, P("Study plan", "h1"), bullets(c["study_plan"])]
    for i, l in enumerate(c["lessons"], 1):
        st += [PageBreak() if i == 1 else Spacer(1, 10)]
        st += [KeepTogether([P(f"Lesson {i}: {esc(l['title'])}", "h1"), bullets(l["points"])]), Spacer(1, 6),
               boxed("Scenario", l["scenario"], SOFT), Spacer(1, 4),
               boxed("Memory hook", l["hook"], SOFT), Spacer(1, 4),
               boxed("Commonly missed", l["missed"], WARN), P("Read more", "h2")] + links(l["links"])
    st += [PageBreak(), P("Most commonly missed topics", "h1"), P(esc(D["note_missed"]), "small"), Spacer(1, 6)]
    for m in c["missed_topics"]:
        st += [KeepTogether([P(esc(m["topic"]), "h2"), P(esc(m["why"]))] + links(m["links"]))]
    st += diagram_guide(c)
    st += [PageBreak(), P("Video lessons", "h1"), P("Free video courses on YouTube. Scan or type the link on any device.", "small"), Spacer(1, 4)]
    st += links(c["videos"])
    vids = [l for les in c["lessons"] for l in les["links"] if l["title"].startswith("Video")]
    seen = set(); vids = [v for v in vids if not (v["url"] in seen or seen.add(v["url"])) and v["url"] not in {x["url"] for x in c["videos"]}]
    if vids:
        st += [P("Topic videos", "h2")] + links(vids)
    for n, seed in ((1, 101), (2, 202)):
        st += practice_exam(c, n, seed)
    st += [PageBreak()]
    st += [P("Exam day checklist", "h1"), bullets(D["exam_day"]), P("Official sources", "h2")]
    st += links([{"title": POOL[c["id"]][0], "url": POOL[c["id"]][1]},
                 {"title": "HamStudy: find an exam session", "url": "https://hamstudy.org/sessions"},
                 {"title": "ARRL: paying the FCC application fee", "url": "https://www.arrl.org/fcc-application-fee"},
                 {"title": "ARRL withdrawn questions", "url": "https://www.arrl.org/withdrawn-questions"}])
    doc.build(st, onFirstPage=footer(c["name"]), onLaterPages=footer(c["name"]))
    return fn

def cheat_pdf():
    fn = "ham-prep-cheat-sheet.pdf"
    doc = SimpleDocTemplate(fn, pagesize=letter, leftMargin=0.7*inch, rightMargin=0.7*inch,
                            topMargin=0.6*inch, bottomMargin=0.7*inch, title="Ham Exam Cheat Sheet")
    ch = D["cheat"]
    def tbl(rows, widths, head):
        t = Table([[P(f"<b>{h}</b>", "box") for h in head]] + [[P(esc(x), "box") for x in r] for r in rows], colWidths=widths)
        t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), SOFT), ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#c9d6db")),
                               ("VALIGN", (0,0), (-1,-1), "TOP")]))
        return t
    st = [P("Ham Exam Cheat Sheet", "title"), P("Formulas, prefixes, Q signals and band edges for all three exams. For study only; notes aren't allowed in the exam room.", "tag"), Spacer(1, 0.12 * inch),
          P("Formulas", "h1"), tbl(ch["formulas"], [2*inch, 5.1*inch], ["Topic", "Formula"]),
          P("Metric prefixes", "h1"), tbl(ch["prefixes"], [2*inch, 1*inch, 4.1*inch], ["Prefix", "Symbol", "Multiplier"]),
          P("Q signals", "h1"), tbl(ch["qsignals"], [2*inch, 5.1*inch], ["Signal", "Meaning"]),
          P("Voice sideband rule", "h1"), P("LSB below 10 MHz, USB at 10 MHz and above. Exception: 60 m uses USB."),
          P("Technician HF privileges (200 W PEP)", "h1"),
          P("80 m 3.525-3.600, 40 m 7.025-7.125, 15 m 21.025-21.200 MHz: CW only. 10 m 28.000-28.300: CW, RTTY, data. 10 m 28.300-28.500: CW and SSB voice."),
          P("General voice segments (MHz)", "h1"),
          P("160 m 1.800-2.000 | 75 m 3.800-4.000 | 40 m 7.175-7.300 | 20 m 14.225-14.350 | 17 m 18.110-18.168 | 15 m 21.275-21.450 | 12 m 24.930-24.990 | 10 m 28.300-29.700. 30 m: CW/data only, 200 W PEP. 60 m: 5351.5-5366.5 kHz at 9.15 W ERP plus four channels at 100 W ERP."),
          P("Extra-only segments (MHz)", "h1"),
          P("CW/data: 3.500-3.525, 7.000-7.025, 14.000-14.025, 21.000-21.025. Voice: 3.600-3.700, 14.150-14.175, 21.200-21.225. 7.125-7.175: Extra and Advanced."),
          Spacer(1, 8), P("Always confirm current rules with the ARRL band chart: https://www.arrl.org/frequency-allocations", "small")]
    doc.build(st, onFirstPage=footer("Cheat sheet"), onLaterPages=footer("Cheat sheet"))
    return fn

if __name__ == "__main__":
    print([course_pdf(c) for c in D["courses"]] + [cheat_pdf()])
