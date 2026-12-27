import warnings; warnings.filterwarnings("ignore")
import fitz, numpy as np
DPI, G = 100, 8
final = fitz.open("Necromancy and Thaumaturgy final.pdf"); cover = fitz.open("Necromancy and Thaumaturgy cover.pdf")
out = fitz.open("Necromancy and Thaumaturgy booklet.pdf")

HALF_PT = final[0].rect.width/2; SC = 600/HALF_PT           # each half-sheet renders exactly 600 px wide
def render(doc, n):
    p = doc[n].get_pixmap(matrix=fitz.Matrix(SC, SC), alpha=False)
    return np.frombuffer(p.samples, np.uint8).reshape(p.height, p.width, p.n)[:, :, :3].astype(np.int16)
def halves(img):
    m = img.shape[1]//2
    return img[:, :m], img[:, m:2*m]
def cmp(a, b): return np.abs(a - b)[:, G:-G]            # ignore the strip beside the centre line

refs = {}
for k in range(6):
    L, R = halves(render(final, k)); refs[2*k + 1] = L; refs[2*k + 2] = R
cL, cR = halves(render(cover, 0)); refs["back"], refs["front"] = cL, cR
refs["blank"] = np.full_like(cL, 255)

print("page size cm:", [round(x/72*2.54, 2) for x in (out[0].rect.width, out[0].rect.height)], "| pages:", len(out))
ids = []
worst = 0
for n in range(len(out)):
    L, R = halves(render(out, n)); row = []
    for h in (L, R):
        scores = {k: cmp(h, v).mean() for k, v in refs.items()}
        best = min(scores, key=scores.get); second = sorted(scores.values())[1]
        worst = max(worst, scores[best]); row.append(best)
        assert scores[best] < 0.05 and second > 5*max(scores[best], 0.01), (n, best, scores[best], second)
    ids.append(row)
    print(f"PDF page {n+1} (sheet {n//2+1} {'front' if n%2==0 else 'back '}): left={row[0]!s:>5} right={row[1]!s:>5}")
print("worst mean pixel diff vs source:", round(worst, 4))

# fold simulation: flip on the short edge, so the front's right half sits behind the back's left half
b = {}
for i in range(1, 5):
    Lf, Rf = ids[2*(i-1)]; Lb, Rb = ids[2*(i-1)+1]
    b[2*i - 1], b[2*i], b[17 - 2*i], b[18 - 2*i] = Rf, Lb, Rb, Lf
order = [b[j] for j in range(1, 17)]
print("booklet reading order:", order)
print("ORDER OK:", order == ["front", "blank"] + list(range(1, 13)) + ["blank", "back"])
