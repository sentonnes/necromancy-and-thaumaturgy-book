import os
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

for n, f in (("Hand", "Almendra"), ("Title", "AlmendraBold")):
    pdfmetrics.registerFont(TTFont(n, os.path.join(FONTS, f + ".ttf")))
W, H = landscape(A4); HALF = W/2; BOX_W = 12.8*cm
INK = (0.17, 0.11, 0.06)
width = lambda t, s, f="Title": pdfmetrics.stringWidth(t, f, s)
SLOTS = [i*HALF + (HALF - BOX_W)/2 for i in (0, 1)]       # same placement as the book pages
c = canvas.Canvas("Necromancy and Thaumaturgy cover.pdf", pagesize=(W, H))
c.setTitle("Necromancy and Thaumaturgy: cover")

def frame(x0):
    c.setStrokeColorRGB(*INK); c.setLineWidth(2.2)
    c.rect(x0, H - 20*cm, BOX_W, 19*cm)                    # 1 cm border, as on the pages
    c.setLineWidth(0.8)
    c.rect(x0 + 0.25*cm, H - 19.75*cm, BOX_W - 0.5*cm, 18.5*cm)

def candle(cx, top):
    """One simple candle: flame, wick, wax body with drips, small dish. top = y of flame tip."""
    c.setStrokeColorRGB(*INK); c.setFillColorRGB(1, 1, 1); c.setLineWidth(2.2); c.setLineJoin(1); c.setLineCap(1)
    u = cm
    fy = top; wick = fy - 2.0*u; body_top = wick - 0.55*u; body_bot = body_top - 4.2*u; bw = 0.85*u
    # dish
    c.ellipse(cx - 2.2*u, body_bot - 0.55*u, cx + 2.2*u, body_bot + 0.3*u, 1, 1)
    # body
    p = c.beginPath(); p.moveTo(cx - bw, body_top); p.lineTo(cx - bw, body_bot); p.curveTo(cx - bw, body_bot - 0.3*u, cx + bw, body_bot - 0.3*u, cx + bw, body_bot)
    p.lineTo(cx + bw, body_top); p.close(); c.drawPath(p, 1, 1)
    c.ellipse(cx - bw, body_top - 0.28*u, cx + bw, body_top + 0.28*u, 1, 1)         # top of the wax
    # drips
    d = c.beginPath(); d.moveTo(cx - bw, body_top - 0.1*u)
    d.curveTo(cx - bw, body_top - 1.3*u, cx - 0.35*u, body_top - 1.3*u, cx - 0.35*u, body_top - 0.2*u); c.drawPath(d, 1, 0)
    d = c.beginPath(); d.moveTo(cx + 0.25*u, body_top - 0.25*u)
    d.curveTo(cx + 0.25*u, body_top - 2.0*u, cx + bw, body_top - 2.0*u, cx + bw, body_top - 0.1*u); c.drawPath(d, 1, 0)
    # wick
    c.setLineWidth(2.0); c.line(cx, body_top + 0.1*u, cx, wick + 0.1*u)
    # flame: outer, then inner
    c.setLineWidth(2.2)
    f = c.beginPath(); f.moveTo(cx, fy)
    f.curveTo(cx + 0.15*u, fy - 0.9*u, cx + 0.62*u, fy - 1.15*u, cx + 0.62*u, fy - 1.6*u)
    f.curveTo(cx + 0.62*u, fy - 2.05*u, cx - 0.62*u, fy - 2.05*u, cx - 0.62*u, fy - 1.6*u)
    f.curveTo(cx - 0.62*u, fy - 1.15*u, cx - 0.15*u, fy - 0.9*u, cx, fy); c.drawPath(f, 1, 1)
    g = c.beginPath(); g.moveTo(cx, fy - 0.95*u)
    g.curveTo(cx + 0.1*u, fy - 1.3*u, cx + 0.28*u, fy - 1.45*u, cx + 0.28*u, fy - 1.65*u)
    g.curveTo(cx + 0.28*u, fy - 1.9*u, cx - 0.28*u, fy - 1.9*u, cx - 0.28*u, fy - 1.65*u)
    g.curveTo(cx - 0.28*u, fy - 1.45*u, cx - 0.1*u, fy - 1.3*u, cx, fy - 0.95*u); c.setLineWidth(1.4); c.drawPath(g, 1, 0)
    return body_bot - 0.55*u                                # lowest point

# ---- back cover (left): frame only ----
frame(SLOTS[0])

# ---- front cover (right) ----
x0 = SLOTS[1]; cx = x0 + BOX_W/2
frame(x0)
c.setFillColorRGB(*INK)
words = ["Necromancy", "and", "Thaumaturgy"]
ts = 64
while max(width(w, ts) for w in words) > 11.0*cm: ts -= 1
ys = [H - 4.1*cm, H - 5.75*cm, H - 7.7*cm]
for i, (w, y) in enumerate(zip(words, ys)):
    z = ts*0.55 if w == "and" else ts
    c.setFont("Hand" if w == "and" else "Title", z); c.drawCentredString(cx, y, w)
low = candle(cx, H - 9.4*cm)
c.setFillColorRGB(*INK); c.setFont("Hand", 26); c.drawCentredString(cx, H - 18.4*cm, "Aldwyn Warfoot")
print("title size", ts, "| candle lowest point cm from top", round((H - low)/cm, 2))

# divider down the middle, as on the book sheets
c.setStrokeColorRGB(0.35, 0.24, 0.12); c.setLineWidth(0.8); c.line(HALF, 0, HALF, H)
c.showPage(); c.save()
