"""App icon from the shared tower drawing. Writes ../assets/icon.png and ../assets/icon.ico"""
import math, os
from PIL import Image, ImageDraw, ImageFilter
import tower

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")

def render(size, detail=True):
    S = size * 4                                   # draw big, then shrink for smooth edges
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # background: rounded square, deep navy-teal vertical gradient
    grad = Image.new("RGBA", (S, S))
    top, bot = (24, 64, 78), (8, 24, 32)
    gd = ImageDraw.Draw(grad)
    for y in range(S):
        t = y / S
        gd.line([(0, y), (S, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
    mask = Image.new("L", (S, S), 0)
    pad = int(S * 0.04); rad = int(S * 0.2)
    ImageDraw.Draw(mask).rounded_rectangle([pad, pad, S - pad, S - pad], radius=rad, fill=255)
    im.paste(grad, (0, 0), mask)
    # soft amber glow near the tip
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gx, gy = S * 0.5, S * 0.24
    ImageDraw.Draw(glow).ellipse([gx - S * .28, gy - S * .28, gx + S * .28, gy + S * .28], fill=(240, 161, 74, 70))
    glow = glow.filter(ImageFilter.GaussianBlur(S * 0.08))
    im = Image.alpha_composite(im, Image.composite(glow, Image.new("RGBA", (S, S)), mask))
    d = ImageDraw.Draw(im)
    # tower: map 400x1070 drawing box (y from -70) into the icon
    scale = S * 0.74 / 1070; ox = S * 0.5 - 200 * scale; oy = S * 0.16
    P = lambda x, y: (ox + x * scale, oy + (y + 70) * scale)
    white = (238, 244, 246, 255); soft = (238, 244, 246, 120)
    boost = 3.6 if detail else 7.5
    for x1, y1, x2, y2, w, kind in tower.segments():
        if kind == "guy": continue
        if not detail and kind == "brace": continue
        if not detail and kind == "girt" and round((980 - y1) / 64.5) % 3: continue
        if not detail and kind == "yagi": w = w * 0.8
        d.line([P(x1, y1), P(x2, y2)], fill=white if kind != "brace" else soft, width=max(1, int(w * scale * boost)))
    # tip and waves
    amber = (240, 161, 74, 255)
    tx, ty = P(200, 34); r0 = 10 * scale * boost
    d.ellipse([tx - r0, ty - r0, tx + r0, ty + r0], fill=amber)
    for r in ((52, 92, 132) if detail else (64, 122)):
        rr = r * scale * 1.5; w = int((5.5 if detail else 8) * scale * boost)
        box = [tx - rr, ty - rr, tx + rr, ty + rr]
        d.arc(box, 200, 250, fill=amber, width=w); d.arc(box, 290, 340, fill=amber, width=w)
    return im.resize((size, size), Image.LANCZOS)

big = render(1024)
big.save(os.path.join(OUT, "icon.png"))
sizes = [256, 128, 64, 48, 32, 24, 16]
imgs = [render(s, detail=s >= 64) for s in sizes]
imgs[0].save(os.path.join(OUT, "icon.ico"), sizes=[(s, s) for s in sizes], append_images=imgs[1:])
render(256).save("/tmp/claude-0/-home-claude/04f7d223-2cb0-5fd1-aaa6-f0f6d23f8d5d/scratchpad/icon256.png")
row = Image.new("RGBA", (256 + 64 + 48 + 32 + 16 + 60, 256), (200, 200, 200, 255)); x = 0
for s in (256, 64, 48, 32, 16):
    row.paste(render(s, detail=s >= 64), (x, 0)); x += s + 12
row.save("/tmp/claude-0/-home-claude/04f7d223-2cb0-5fd1-aaa6-f0f6d23f8d5d/scratchpad/iconrow.png")
print("icon ok")
