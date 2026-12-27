import re, sys, os
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

for n_, f_ in (("Hand","Almendra"),("Title","AlmendraBold")): pdfmetrics.registerFont(TTFont(n_, os.path.join(FONTS, f_ + ".ttf")))
PLAIN = "--plain" in sys.argv
W, H = landscape(A4); HALF = W/2; BOX_W = 12.8*cm
SLOTS = [i*HALF + (HALF - BOX_W)/2 for i in (0, 1)]
TITLES = ["On Thaumaturgy","The Shadowfell","How the Dead Pass","Those Who Do Not Pass",
  "Bodies Without Souls","Made, Not Born","Manifestations in the World","Fiends and the Dead",
  "Warding and Laying to Rest","Telling the Dead Apart","Glossary"]
TEXT_W, INDENT, TITLE, CSIZE = 12.3*cm, 0.6*cm, 42, 28
width = lambda t, s, f="Hand": pdfmetrics.stringWidth(t, f, s)

raw = open(sys.argv[1], encoding="utf-8").read().split("## Notes")[0]
sections = [(t, [p.strip() for p in b.split("\n\n") if p.strip()])
            for t, b in re.findall(r"^## p\d+ (.+?) \(done\)\n(.*?)(?=^## |\Z)", raw, re.M | re.S)]
assert [t for t, _ in sections] == TITLES[:len(sections)]

def wrap(paras, size):
    lines = []
    for p in paras:
        cur, ind = "", INDENT
        for word in p.split():
            t = (cur + " " + word).strip()
            if width(t, size) > TEXT_W - ind and cur:
                lines.append((cur, ind)); cur, ind = word, 0
            else:
                cur = t
        lines.append((cur, ind))
    return lines

def grid(c, x0, contents, gray, lw):
    Y = lambda d: H - d*cm; X = lambda d: x0 + d*cm
    c.setStrokeGray(gray); c.setLineWidth(lw)
    c.rect(x0, Y(20), BOX_W, 19*cm)                     # header is 1 to 4 cm
    for d in range(4, 20): c.line(X(0), Y(d), X(12.8), Y(d))
    if contents:
        for d in (1, 11.8): c.line(X(d), Y(4), X(d), Y(19))

def finish(c):
    if PLAIN:                                            # one divider down the middle of the sheet
        c.setStrokeGray(0.5); c.setLineWidth(0.8); c.line(HALF, 0, HALF, H); c.showPage(); return
    c.setStrokeGray(0); c.setLineWidth(0.5)
    c.line(HALF, H-0.4*cm, HALF, H-0.8*cm); c.line(HALF, 0.4*cm, HALF, 0.8*cm); c.showPage()

def skull(c, cx, cy):                                  # small ink skull, about 0.7 cm
    u = 0.1*cm
    c.saveState(); c.setStrokeGray(0.08); c.setFillColorRGB(1,1,1); c.setLineWidth(0.9)
    c.roundRect(cx-1.8*u, cy-3.4*u, 3.6*u, 2.6*u, 0.8*u, 1, 1)      # jaw
    c.ellipse(cx-3.1*u, cy-1.9*u, cx+3.1*u, cy+3.6*u, 1, 1)          # cranium
    c.setFillGray(0.08)
    for sx in (-1.3, 1.3): c.ellipse(cx+(sx-0.85)*u, cy-0.5*u, cx+(sx+0.85)*u, cy+1.1*u, 0, 1)
    p = c.beginPath(); p.moveTo(cx, cy-0.5*u); p.lineTo(cx-0.45*u, cy-1.3*u); p.lineTo(cx+0.45*u, cy-1.3*u); p.close()
    c.drawPath(p, 0, 1)
    for tx in (-0.7, 0, 0.7): c.line(cx+tx*u, cy-3.3*u, cx+tx*u, cy-2.3*u)
    c.restoreState()

def title(c, x0, t):
    lines = [t]
    if width(t, TITLE, "Title") > 12*cm:
        w = t.split()
        lines = min(([" ".join(w[:i]), " ".join(w[i:])] for i in range(1, len(w))),
                    key=lambda s: max(width(a, TITLE, "Title") for a in s))
    assert all(width(a, TITLE, "Title") <= 12.4*cm for a in lines), t
    c.setFont("Title", TITLE)
    for a, d in zip(lines, (3.2,) if len(lines) == 1 else (2.3, 3.6)):
        c.drawCentredString(x0 + 6.4*cm, H - d*cm, a)

size = 32
size = 15.5                                   # the book's writing size
while max(width(t, CSIZE) for t in TITLES) > 10.4*cm: CSIZE -= 0.25
base = lambda row: H - (5 + row)*cm + 0.27*cm

c = canvas.Canvas("Necromancy and Thaumaturgy final.pdf" if PLAIN else "Necromancy and Thaumaturgy draft v10.pdf", pagesize=(W, H))
c.setTitle("Necromancy and Thaumaturgy: draft v10")
for n in range(1, 13):
    x0 = SLOTS[(n-1) % 2]
    if not PLAIN: grid(c, x0, n == 1, 0.78, 0.6)
    c.setFillGray(0.08)
    title(c, x0, "Contents" if n == 1 else TITLES[n-2])
    if n == 1:
        c.setFont("Hand", CSIZE)
        for i, t in enumerate(TITLES):
            skull(c, x0 + 0.5*cm, base(i+2) + 0.23*cm); c.setFillGray(0.08)
            c.drawString(x0 + 1.15*cm, base(i+2), t)
            c.drawCentredString(x0 + 12.3*cm, base(i+2), str(i+2))
    elif n-2 < len(sections):
        ps = sections[n-2][1]; lines = wrap(ps, size)
        step = min(1.0, 15.0/len(lines))
        print(n, sections[n-2][0], "rows", len(lines), "line spacing cm", round(step, 2))
        c.setFont("Hand", size)
        for r, (text, ind) in enumerate(lines):
            c.drawString(x0 + 0.25*cm + ind, H - (4 + (r+1)*step)*cm + 0.27*cm, text)
    c.setFont("Hand", 18); c.drawCentredString(x0 + 6.4*cm, H - 19.7*cm, str(n))
    if n == 12:                                          # glossary in two columns
        entries = [l.strip().split(": ", 1) for l in open("glossary.txt") if l.strip()]
        COL, HANG = 6.0*cm, 0.35*cm
        def layout(k, v, z):                             # lines of (indent, bold, plain)
            out, bold, plain, ind = [], "", "", 0
            for word, is_key in [(w, True) for w in (k + ":").split()] + [(w, False) for w in v.split()]:
                nb = (bold + " " + word).strip() if is_key else bold
                np_ = plain if is_key else (plain + " " + word).strip()
                used = width(nb, z, "Title") + (width(" ", z) if nb and np_ else 0) + width(np_, z)
                if used > COL - ind and (bold or plain):
                    out.append((ind, bold, plain)); ind = HANG
                    bold, plain = (word, "") if is_key else ("", word)
                else:
                    bold, plain = nb, np_
            return out + [(ind, bold, plain)]
        gs = 15.5
        while True:
            blocks = [layout(k, v, gs) for k, v in entries]
            h = [len(x) for x in blocks]; pitch = gs*1.06
            cut = min(range(1, len(h)), key=lambda i: max(sum(h[:i]), sum(h[i:])))
            if max(sum(h[:cut]), sum(h[cut:]))*pitch <= 14.9*cm: break
            gs -= 0.25
        for col, part in enumerate((blocks[:cut], blocks[cut:])):
            used = sum(len(bl) for bl in part)*pitch
            gap = min((14.9*cm - used)/max(len(part)-1, 1), 0.35*pitch)
            y = H - 4*cm - 0.85*pitch
            for bl in part:
                for ind, bold, plain in bl:
                    x = x0 + 0.2*cm + col*6.4*cm + ind
                    c.setFont("Title", gs); c.drawString(x, y, bold)
                    if bold: x += width(bold + " ", gs, "Title")
                    c.setFont("Hand", gs); c.drawString(x, y, plain); y -= pitch
                y -= gap
        print("glossary size", gs, "half-lines", sum(h[:cut]), sum(h[cut:]), "entries", cut, len(h)-cut)
    if n == 11:                                          # three-column table
        head, *data = [l.rstrip("\n").split("\t") for l in open("p11.tsv")]
        def cell(t, w, z):
            out, cur = [], ""
            for word in t.split():
                nxt = (cur + " " + word).strip()
                if width(nxt, z) > w and cur: out.append(cur); cur = word
                else: cur = nxt
            return out + [cur]
        def fit(z):
            c1 = max(width(r[0], z, "Title") for r in data) + 0.3*cm
            rest = TEXT_W - c1
            for k in range(60, 140):
                c2 = k*0.05*cm; c3 = rest - c2
                if all(len(cell(r[1], c2-0.3*cm, z)) <= 2 and len(cell(r[2], c3, z)) <= 2
                       and max(width(w, z) for w in (r[1]+" "+r[2]).split()) < min(c2-0.3*cm, c3) for r in data):
                    return c1, c2
        z = 15.5
        while not fit(z): z -= 0.25
        c1, c2 = fit(z); c3 = TEXT_W - c1 - c2
        xs = (x0 + 0.25*cm, x0 + 0.25*cm + c1, x0 + 0.25*cm + c1 + c2); Y = lambda d: H - d*cm
        c.setFont("Title", z)
        for x, t in zip(xs, head): c.drawString(x, Y(4.45), t)
        for i, (name, looks, tell) in enumerate(data):
            top = 5.22 + i*1.17
            c.setFont("Title", z); c.drawString(xs[0], Y(top), name); c.setFont("Hand", z)
            for x, t, w in ((xs[1], looks, c2-0.3*cm), (xs[2], tell, c3)):
                for j, line in enumerate(cell(t, w, z)): c.drawString(x, Y(top) - j*z*1.0, line)
        print("table size", z)
    c.setFont("Hand", 13)                                # running title and author, in the margins
    c.drawCentredString(x0 + 6.4*cm, H - 0.7*cm, "Necromancy and Thaumaturgy")
    c.drawCentredString(x0 + 6.4*cm, 0.5*cm, "Aldwyn Warfoot")
    if n % 2 == 0: finish(c)
c.save()

print("text size", size, "contents size", CSIZE)
for name, ps in sections:
    L = wrap(ps, size); n = sum(len(p.split()) for p in ps)
    print(name, "rows", len(L), "per row", round(n/len(L), 1))
