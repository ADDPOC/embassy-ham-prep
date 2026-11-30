"""One lattice radio tower drawing, shared by the page header, the page background,
the PDF covers and the app icon. Coordinates are in a 400 x 1000 box, ground at the bottom."""

GROUND = 980
TOP = 270          # top of the lattice
BASE_HALF = 70     # half width at the ground
TOP_HALF = 16      # half width at the top
LEVELS = 11        # lattice sections
CX = 200


def _half(y):
    t = (GROUND - y) / (GROUND - TOP)
    return BASE_HALF + (TOP_HALF - BASE_HALF) * t


def segments():
    """(x1, y1, x2, y2, width, kind) for every line in the drawing. kind: leg, girt, brace, mast, yagi, guy."""
    s = []
    # two legs
    s.append((CX - BASE_HALF, GROUND, CX - TOP_HALF, TOP, 6, "leg"))
    s.append((CX + BASE_HALF, GROUND, CX + TOP_HALF, TOP, 6, "leg"))
    ys = [GROUND - i * (GROUND - TOP) / LEVELS for i in range(LEVELS + 1)]
    for i, y in enumerate(ys):
        w = _half(y)
        s.append((CX - w, y, CX + w, y, 2.6, "girt"))
        if i < LEVELS:
            y2 = ys[i + 1]; w2 = _half(y2)
            s.append((CX - w, y, CX + w2, y2, 1.8, "brace"))
            s.append((CX + w, y, CX - w2, y2, 1.8, "brace"))
    # mast and whip
    s.append((CX, TOP, CX, 120, 5, "mast"))
    s.append((CX, 120, CX, 38, 2.2, "mast"))
    # Yagi beam (three-quarter view): boom plus elements, longest at the back
    bx1, by1, bx2, by2 = 92, 178, 308, 160
    s.append((bx1, by1, bx2, by2, 4, "yagi"))
    for k, length in enumerate([104, 94, 86, 80, 74, 68]):
        t = k / 5
        x = bx1 + (bx2 - bx1) * t; y = by1 + (by2 - by1) * t
        dx, dy = length * 0.26, length * 0.5
        s.append((x - dx, y + dy, x + dx, y - dy, 2.6, "yagi"))
    # guy wires to ground anchors
    for y in (430, 700):
        w = _half(y)
        s.append((CX - w, y, 8, GROUND, 1.2, "guy"))
        s.append((CX + w, y, 392, GROUND, 1.2, "guy"))
    return s


def svg(stroke="#ffffff", waves=None, guy_opacity=0.55, extra_attrs=""):
    """SVG markup. waves: a colour for radio waves around the tip, or None."""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -70 400 1070" fill="none" stroke-linecap="round" {extra_attrs}>']
    for x1, y1, x2, y2, w, kind in segments():
        op = f' stroke-opacity="{guy_opacity}"' if kind == "guy" else ""
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{w}"{op}/>')
    out.append(f'<circle cx="{CX}" cy="34" r="6" fill="{waves or stroke}"/>')
    if waves:
        for i, r in enumerate((38, 66, 94)):
            out.append(f'<g class="wave w{i}" stroke="{waves}" stroke-width="4">'
                       f'<path d="M{CX - r * 0.72:.1f} {34 - r * 0.69:.1f} A{r} {r} 0 0 0 {CX - r * 0.72:.1f} {34 + r * 0.69:.1f}"/>'
                       f'<path d="M{CX + r * 0.72:.1f} {34 - r * 0.69:.1f} A{r} {r} 0 0 1 {CX + r * 0.72:.1f} {34 + r * 0.69:.1f}"/></g>')
    out.append("</svg>")
    return "".join(out)


def data_uri(**kw):
    from urllib.parse import quote
    return "data:image/svg+xml," + quote(svg(**kw), safe="")


if __name__ == "__main__":
    open("/tmp/claude-0/-home-claude/04f7d223-2cb0-5fd1-aaa6-f0f6d23f8d5d/scratchpad/tower.svg", "w").write(svg(stroke="#15303c", waves="#d97a1c"))
    print(len(segments()), "lines")
