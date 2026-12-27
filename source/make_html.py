#!/usr/bin/env python3
"""Builds 'Necromancy and Thaumaturgy book.html' (one self-contained file) from the final text files.
Layout rules are ported from final.py so the web pages break lines like the printed book."""
import re, json, base64, html, os
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import cm
from fontTools.ttLib import TTFont as FT

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts") + "/"
pdfmetrics.registerFont(TTFont("Hand", FONTS + "Almendra.ttf"))
pdfmetrics.registerFont(TTFont("Title", FONTS + "AlmendraBold.ttf"))
W = lambda t, s, f="Hand": pdfmetrics.stringWidth(t, f, s)
ft = FT(FONTS + "Almendra.ttf"); upm = ft["head"].unitsPerEm
A = ft["hhea"].ascent / upm; D = -ft["hhea"].descent / upm

esc = lambda s: html.escape(s, quote=False)
PW = 14.85                       # page width in cm; 1 "u" = 1% of the page width
K = 100 / PW
PT = 2.54 / 72                   # cm per pt
SLOT = (PW - 12.8) / 2           # 1.025 cm: where the 12.8 cm print box starts
U = lambda c: f"calc(var(--u)*{c*K:.4f})"
UP = lambda pt: U(pt * PT)

def top_for(baseline_cm, size_pt, lh_cm=None):
    """CSS top (cm) of a line box whose text baseline should sit baseline_cm from the page top."""
    fs = size_pt * PT; lh = lh_cm if lh_cm else fs
    return baseline_cm - ((lh - (A + D) * fs) / 2 + A * fs)

# ---------- source text ----------
TITLES = ["On Thaumaturgy", "The Shadowfell", "How the Dead Pass", "Those Who Do Not Pass",
          "Bodies Without Souls", "Made, Not Born", "Manifestations in the World", "Fiends and the Dead",
          "Warding and Laying to Rest", "Telling the Dead Apart", "Glossary"]
raw = open("final.md", encoding="utf-8").read().split("## Notes")[0]
sections = [(t, [p.strip() for p in b.split("\n\n") if p.strip()])
            for t, b in re.findall(r"^## p\d+ (.+?) \(done\)\n(.*?)(?=^## |\Z)", raw, re.M | re.S)]
assert [t for t, _ in sections] == TITLES[:len(sections)] and len(sections) == 9
GLOSS = [l.strip().split(": ", 1) for l in open("glossary.txt", encoding="utf-8") if l.strip()]
head, *data = [l.rstrip("\n").split("\t") for l in open("p11.tsv", encoding="utf-8")]

# ---------- glossary terms made tappable (first mention on each page) ----------
TERM_RX = [(k, re.compile(r"(?<![A-Za-z])" + re.escape(k) + r"(?:s|es)?(?![A-Za-z])", re.I)) for k, _ in GLOSS]
def linkify(paras):
    used, out = set(), []
    for p in paras:
        ms = sorted(((m.start(), m.end(), k) for k, rx in TERM_RX for m in rx.finditer(p)), key=lambda t: (t[0], -(t[1] - t[0])))
        acc, last = [], 0
        for s, e, k in ms:
            if k in used or s < last: continue
            acc.append((s, e, k)); used.add(k); last = e
        res, pos = "", 0
        for s, e, k in acc:
            res += esc(p[pos:s]) + f'<span class="term" tabindex="0" role="button" data-term="{esc(k)}">{esc(p[s:e])}</span>'; pos = e
        out.append(res + esc(p[pos:]))
    return out

# ---------- shared page furniture ----------
def furniture(n):
    return (f'<div class="small runhead" style="top:{U(top_for(0.7, 13))};font-size:{UP(13)}">Necromancy and Thaumaturgy</div>'
            f'<div class="pnum" style="top:{U(top_for(19.7, 18))};font-size:{UP(18)}">{n}</div>'
            f'<div class="small author" style="top:{U(top_for(20.5, 13))};font-size:{UP(13)}">Aldwyn Warfoot</div>')

def title_html(t):
    lines = [t]
    if W(t, 42, "Title") > 12 * cm:
        w = t.split()
        lines = min(([" ".join(w[:i]), " ".join(w[i:])] for i in range(1, len(w))),
                    key=lambda s: max(W(a, 42, "Title") for a in s))
    assert all(W(a, 42, "Title") <= 12.4 * cm for a in lines), t
    bases = (3.2,) if len(lines) == 1 else (2.3, 3.6)
    spans = "".join(f"<span>{esc(a)}{' ' if i < len(lines) - 1 else ''}</span>" for i, a in enumerate(lines))
    return f'<h2 class="ptitle" style="top:{U(top_for(bases[0], 42, 1.3))};line-height:{U(1.3)};font-size:{UP(42)}">{spans}</h2>'

SKULL = ('<svg class="skull" viewBox="-3.4 -3.9 6.8 7.6" aria-hidden="true"><g fill="var(--paper2)" stroke="#2b1c0f" stroke-width=".32" stroke-linejoin="round">'
         '<rect x="-1.8" y=".8" width="3.6" height="2.6" rx=".8"/><ellipse cx="0" cy="-.85" rx="3.1" ry="2.75"/></g>'
         '<g fill="#2b1c0f"><ellipse cx="-1.3" cy="-.3" rx=".85" ry=".8"/><ellipse cx="1.3" cy="-.3" rx=".85" ry=".8"/>'
         '<path d="M0 .5 L-.45 1.3 L.45 1.3Z"/></g><g stroke="#2b1c0f" stroke-width=".28" stroke-linecap="round">'
         '<path d="M-.7 2.3V3.3M0 2.3V3.3M.7 2.3V3.3"/></g></svg>')

pages = {}

# ---------- page 1: contents ----------
CSIZE = 28
while max(W(t, CSIZE) for t in TITLES) > 10.4 * cm: CSIZE -= 0.25
rows = ""
for i, t in enumerate(TITLES):
    base = 6.73 + i
    rows += (f'<div class="crow" data-goto="p{i+2}" role="link" tabindex="0" style="top:{U(top_for(base, CSIZE, 1.0))};left:{U(SLOT)};width:{U(12.8)};'
             f'height:{U(1.0)};line-height:{U(1.0)};font-size:{UP(CSIZE)}">{SKULL}<span class="ct">{esc(t)}</span><span class="cn">{i+2}</span></div>')
pages["p1"] = title_html("Contents") + rows + furniture(1)

# ---------- pages 2-10: prose ----------
for n, (t, paras) in enumerate(sections, start=2):
    body = "".join(f"<p>{p}</p>" for p in linkify(paras))
    pages[f"p{n}"] = (title_html(t) + f'<div class="body" style="left:{U(SLOT + 0.25)};width:{U(12.3)};font-size:{UP(15.5)}">{body}</div>' + furniture(n))

# ---------- page 11: table (column widths worked out the same way as the print) ----------
TEXT_W = 12.3 * cm
def cell(t, w, z):
    out, cur = [], ""
    for word in t.split():
        nxt = (cur + " " + word).strip()
        if W(nxt, z) > w and cur: out.append(cur); cur = word
        else: cur = nxt
    return out + [cur]
def fit(z):
    c1 = max(W(r[0], z, "Title") for r in data) + 0.3 * cm
    rest = TEXT_W - c1
    for k in range(60, 140):
        c2 = k * 0.05 * cm; c3 = rest - c2
        if all(len(cell(r[1], c2 - 0.3 * cm, z)) <= 2 and len(cell(r[2], c3, z)) <= 2
               and max(W(w, z) for w in (r[1] + " " + r[2]).split()) < min(c2 - 0.3 * cm, c3) for r in data):
            return c1, c2
z = 15.5
while not fit(z): z -= 0.25
c1, c2 = fit(z); c3 = TEXT_W - c1 - c2
cols = f"{U(c1/cm)} {U(c2/cm)} {U((c3)/cm)}"
def trow(cells, baseline, head=False):
    c = "".join(f'<div class="c{j}{" b" if head or j == 0 else ""}">{esc(x)}</div>' for j, x in enumerate(cells))
    return (f'<div class="trow" style="top:{U(top_for(baseline, z, z*PT))};left:{U(SLOT + 0.25)};width:{U(12.3)};'
            f'grid-template-columns:{cols};font-size:{UP(z)};line-height:{U(z*PT)}">{c}</div>')
tbl = trow(head, 4.45, True) + "".join(trow(r, 5.22 + i * 1.17) for i, r in enumerate(data))
pages["p11"] = title_html("Telling the Dead Apart") + tbl + furniture(11)
print("table size", z, "cols cm", round(c1/cm, 2), round(c2/cm, 2), round(c3/cm, 2))

# ---------- page 12: glossary (two columns, split and spaced like the print) ----------
COL, HANG = 6.0 * cm, 0.35 * cm
def layout(k, v, zz):
    out, bold, plain, ind = [], "", "", 0
    for word, is_key in [(w, True) for w in (k + ":").split()] + [(w, False) for w in v.split()]:
        nb = (bold + " " + word).strip() if is_key else bold
        np_ = plain if is_key else (plain + " " + word).strip()
        used = W(nb, zz, "Title") + (W(" ", zz) if nb and np_ else 0) + W(np_, zz)
        if used > COL - ind and (bold or plain):
            out.append((ind, bold, plain)); ind = HANG
            bold, plain = (word, "") if is_key else ("", word)
        else:
            bold, plain = nb, np_
    return out + [(ind, bold, plain)]
gs = 15.5
while True:
    blocks = [layout(k, v, gs) for k, v in GLOSS]
    h = [len(x) for x in blocks]; pitch = gs * 1.06
    cut = min(range(1, len(h)), key=lambda i: max(sum(h[:i]), sum(h[i:])))
    if max(sum(h[:cut]), sum(h[cut:])) * pitch <= 14.9 * cm: break
    gs -= 0.25
gl = ""
for col, part in enumerate((blocks[:cut], blocks[cut:])):
    used = sum(len(bl) for bl in part) * pitch
    gap = min((14.9 * cm - used) / max(len(part) - 1, 1), 0.35 * pitch)
    ents = ""
    for bl in part:
        lines = "".join(f'<span class="gl{" h" if ind else ""}"><b>{esc(b)}</b>{" " if b and p else ""}{esc(p)} </span>' for ind, b, p in bl)
        ents += f'<div class="gent" style="margin-bottom:{U(gap/cm)}">{lines}</div>'
    base1 = 4 + 0.85 * pitch / cm
    gl += (f'<div class="gcol" style="top:{U(top_for(base1, gs, pitch/cm))};left:{U(SLOT + 0.2 + col*6.4)};width:{U(6.0)};'
           f'font-size:{UP(gs)};line-height:{U(pitch/cm)}">{ents}</div>')
pages["p12"] = title_html("Glossary") + f'<div class="glossary">{gl}</div>' + furniture(12)
print("glossary size", gs, "split", sum(h[:cut]), sum(h[cut:]))

# ---------- covers ----------
CANDLE = '''<svg class="candle" viewBox="-2.5 -0.3 5 8" style="left:%s;top:%s;width:%s;height:%s" aria-hidden="true">
<defs><filter id="glow" x="-150%%" y="-100%%" width="400%%" height="300%%"><feGaussianBlur stdDeviation=".38"/></filter></defs>
<g class="wax" fill="rgba(233,216,176,.07)" stroke="#e8d8b0" stroke-width=".078" stroke-linejoin="round" stroke-linecap="round">
<ellipse cx="0" cy="6.875" rx="2.2" ry=".425"/>
<path d="M-.85 2.55V6.75C-.85 7.05 .85 7.05 .85 6.75V2.55Z"/>
<ellipse cx="0" cy="2.55" rx=".85" ry=".28"/>
<path d="M-.85 2.65C-.85 3.85 -.35 3.85 -.35 2.75" fill="none"/>
<path d="M.25 2.8C.25 4.55 .85 4.55 .85 2.65" fill="none"/>
<path d="M0 2.45V1.9" fill="none" stroke-width=".07"/></g>
<g class="flame"><path d="M0 0C.15 .9 .62 1.15 .62 1.6C.62 2.05 -.62 2.05 -.62 1.6C-.62 1.15 -.15 .9 0 0Z" fill="#ffb347" opacity=".6" filter="url(#glow)"/>
<path d="M0 0C.15 .9 .62 1.15 .62 1.6C.62 2.05 -.62 2.05 -.62 1.6C-.62 1.15 -.15 .9 0 0Z" fill="#f6a93b" stroke="#e8d8b0" stroke-width=".078" stroke-linejoin="round"/>
<path d="M0 .95C.1 1.3 .28 1.45 .28 1.65C.28 1.9 -.28 1.9 -.28 1.65C-.28 1.45 -.1 1.3 0 .95Z" fill="#fff0b3"/></g></svg>'''
cx = PW / 2
cand = CANDLE % (U(cx - 2.5), U(9.4 - 0.3), U(5), U(8))
def line(txt, base, pt, cls, bold=False):
    return f'<div class="{cls}" style="top:{U(top_for(base, pt))};font-size:{UP(pt)}">{esc(txt)}</div>'
frame = (f'<div class="cframe" style="left:{U(SLOT)};top:{U(1)};width:{U(12.8)};height:{U(19)}"></div>'
         f'<div class="cframe thin" style="left:{U(SLOT+0.25)};top:{U(1.25)};width:{U(12.3)};height:{U(18.5)}"></div>')
pages["cover"] = (frame + line("Necromancy", 4.1, 50, "ctitle") + line("and", 5.75, 27.5, "cand") +
                  line("Thaumaturgy", 7.7, 50, "ctitle") + cand + line("Aldwyn Warfoot", 18.4, 26, "cauthor"))
pages["back"] = frame
pages["blank"] = ""

KIND = {"cover": "cover", "back": "cover"}
templates = ""
for name in ["cover", "back", "blank"] + [f"p{i}" for i in range(1, 13)]:
    cls = "sheet cover" if name in ("cover", "back") else "sheet paper"
    templates += f'<template data-name="{name}"><section class="{cls}" data-page="{name}">{pages[name]}</section></template>\n'

CSS = open("book.css", encoding="utf-8").read()
JS = open("book.js", encoding="utf-8").read()
b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
CSS = CSS.replace("%%REG%%", b64(FONTS + "Almendra.ttf")).replace("%%BOLD%%", b64(FONTS + "AlmendraBold.ttf"))
JS = JS.replace("%%A%%", f"{A:.5f}").replace("%%D%%", f"{D:.5f}").replace("%%GLOSS%%", json.dumps(dict(GLOSS), ensure_ascii=False))
out = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Necromancy and Thaumaturgy</title>
<style>{CSS}</style></head>
<body>
<div class="stage" id="stage"><div class="shadowed"><div class="book" id="book"></div></div></div>
<nav class="bar"><button id="prev" aria-label="Previous page">&#8249;</button><button id="cont">Contents</button><button id="next" aria-label="Next page">&#8250;</button></nav>
<div id="tip" role="tooltip" hidden></div>
{templates}
<script>{JS}</script>
</body></html>
'''
open("Necromancy and Thaumaturgy book.html", "w", encoding="utf-8").write(out)
print("hhea A,D", round(A, 3), round(D, 3), "| contents size", CSIZE, "| html bytes", len(out.encode()))
