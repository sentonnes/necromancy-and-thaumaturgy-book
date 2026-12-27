import fitz
cm = 72/2.54
final = fitz.open("Necromancy and Thaumaturgy final.pdf")
cover = fitz.open("Necromancy and Thaumaturgy cover.pdf")
r = final[0].rect; W, H = r.width, r.height; HALF = W/2
GAP = 2                                    # pt kept clear around the centre line, redrawn below
O = {"L": 0, "R": HALF}
def urange(side): return (0, HALF - GAP) if side == "L" else (GAP, HALF)

def source(item):                           # -> (doc, page index, 'L'/'R' half it lives on)
    if item == "back":  return cover, 0, "L"
    if item == "front": return cover, 0, "R"
    return final, (item - 1)//2, "L" if item % 2 else "R"

# Saddle-stitch order, 4 sheets: (front-left, front-right, back-left, back-right)
SHEETS = [("back", "front", None, None),
          (12, 1, 2, 11),
          (10, 3, 4, 9),
          (8, 5, 6, 7)]

out = fitz.open()
def side(left, right, fold_line=True):
    pg = out.new_page(width=W, height=H)
    for slot, item in (("L", left), ("R", right)):
        if item is None: continue
        doc, pno, s = source(item)
        u0, u1 = urange(s)
        pg.show_pdf_page(fitz.Rect(O[slot] + u0, 0, O[slot] + u1, H), doc, pno,
                         clip=fitz.Rect(O[s] + u0, 0, O[s] + u1, H))
    if fold_line:
        pg.draw_line((HALF, 0), (HALF, H), color=(0.35, 0.24, 0.12), width=0.8)

for fl, fr, bl, br in SHEETS:
    side(fl, fr)
    side(bl, br, fold_line=(bl is not None))     # sheet 1 back stays fully blank
out.set_metadata({"title": "Necromancy and Thaumaturgy: booklet for double-sided printing"})
out.save("Necromancy and Thaumaturgy booklet.pdf", garbage=4, deflate=True)
print("saved", len(out), "pages")
