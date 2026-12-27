import asyncio, re, json, os, sys, warnings; warnings.filterwarnings("ignore")
from playwright.async_api import async_playwright
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import cm
pdfmetrics.registerFont(TTFont("Hand", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Almendra.ttf")))
URL = "file://" + os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "Necromancy and Thaumaturgy book.html")
norm = lambda s: re.sub(r"\s+", " ", s).strip()
raw = open("final.md", encoding="utf-8").read().split("## Notes")[0]
sections = [(t, [p.strip() for p in b.split("\n\n") if p.strip()]) for t, b in re.findall(r"^## p\d+ (.+?) \(done\)\n(.*?)(?=^## |\Z)", raw, re.M | re.S)]
gloss = [l.strip() for l in open("glossary.txt", encoding="utf-8") if l.strip()]
tsv = [l.rstrip("\n").split("\t") for l in open("p11.tsv", encoding="utf-8")]
def wrap_rows(paras, size=15.5, TEXT_W=12.3*cm, INDENT=0.6*cm):          # the print's own wrapping
    n = 0
    for p in paras:
        cur, ind = "", INDENT; n += 1
        for w in p.split():
            t = (cur + " " + w).strip()
            if pdfmetrics.stringWidth(t, "Hand", size) > TEXT_W - ind and cur: n += 1; cur, ind = w, 0
            else: cur = t
    return n
ok = True
def check(name, cond, extra=""):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name, extra)

async def visible(pg):
    return await pg.evaluate("""() => { const L=[...document.getElementById('book').children];
      const st=L.filter(l=>l.classList.contains('flipped')).length, name=f=>f? (f.querySelector('.sheet')||{dataset:{}}).dataset.page:null;
      if(document.getElementById('book').classList.contains('single')) return {single:true, pos:st, cur:name(L[st]&&L[st].querySelector('.face'))};
      return {state:st, left: st>0? name(L[st-1].querySelector('.face.back')):null, right: st<L.length? name(L[st].querySelector('.face.front')):null}; }""")

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        errs = []
        pg = await b.new_page(viewport={"width": 1100, "height": 760})
        pg.on("console", lambda m: errs.append((m.type, m.text)) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
        await pg.goto(URL); await pg.wait_for_selector("body.ready"); await pg.wait_for_timeout(500)

        # 1. text matches the final text, word for word
        T = await pg.evaluate("""() => { const o={}; document.querySelectorAll('template[data-name]').forEach(t=>{const c=t.content;
          o[t.dataset.name]={title:(c.querySelector('.ptitle')||{}).textContent||'', paras:[...c.querySelectorAll('.body p')].map(p=>p.textContent),
          rows:[...c.querySelectorAll('.trow')].map(r=>[...r.children].map(x=>x.textContent)), gl:(c.querySelector('.glossary')||{}).textContent||'',
          crows:[...c.querySelectorAll('.crow')].map(r=>[r.querySelector('.ct').textContent, r.querySelector('.cn').textContent, r.dataset.goto]),
          pnum:(c.querySelector('.pnum')||{}).textContent||''}}); return o; }""")
        bad = [n for n, (t, ps) in enumerate(sections, 2) if [norm(x) for x in T[f"p{n}"]["paras"]] != [norm(x) for x in ps] or norm(T[f"p{n}"]["title"]) != t]
        check("prose pages 2-10 match, paragraph by paragraph, titles too", not bad, f"mismatched pages: {bad}")
        check("table page matches", [r for r in T["p11"]["rows"]] == tsv and norm(T["p11"]["title"]) == "Telling the Dead Apart")
        check("glossary matches (21 entries, in order)", norm(T["p12"]["gl"]) == norm(" ".join(gloss)) and len(gloss) == 21)
        check("contents entries, numbers and links", [(r[0], r[1], r[2]) for r in T["p1"]["crows"]] == [(t, str(i+2), f"p{i+2}") for i, t in enumerate([s[0] for s in sections] + ["Telling the Dead Apart", "Glossary"])])
        check("page numbers 1-12", [T[f"p{n}"]["pnum"] for n in range(1, 13)] == [str(n) for n in range(1, 13)])

        # 2. same line counts as the print, at several sizes; nothing runs into the page number
        for vw, vh in ((1100, 760), (720, 600), (1600, 900)):
            await pg.set_viewport_size({"width": vw, "height": vh}); await pg.wait_for_timeout(400)
            got = await pg.evaluate("""() => { const o={}; document.querySelectorAll('.body').forEach(b=>{ const s=b.closest('.sheet'); const pn=s.querySelector('.pnum').getBoundingClientRect(); const r=b.getBoundingClientRect(); o[s.dataset.page]={lines:+b.dataset.lines, gap:pn.top-r.bottom, px:b.getBoundingClientRect().height}}); return {o, mode:document.getElementById('book').className}; }""")
            exp = {f"p{n}": wrap_rows(ps) for n, (t, ps) in enumerate(sections, 2)}
            check(f"line counts = print at {vw}x{vh} ({'single' if 'single' in got['mode'] else 'spread'})", {k: v['lines'] for k, v in got['o'].items()} == exp, str(exp) if {k: v['lines'] for k, v in got['o'].items()} != exp else "")
            check(f"no page text touches its page number at {vw}x{vh}", all(v['gap'] > 0 for v in got['o'].values()), str({k: round(v['gap']) for k, v in got['o'].items() if v['gap'] <= 0}))
        await pg.set_viewport_size({"width": 1100, "height": 760}); await pg.wait_for_timeout(400)

        # 3. page turns, contents links, glossary pop-up, deep link
        await pg.keyboard.press("ArrowRight"); await pg.wait_for_timeout(1500)
        v = await visible(pg); check("next page: inside cover | contents", v["left"] == "blank" and v["right"] == "p1", str(v))
        await pg.click('.crow[data-goto="p9"]', force=True); await pg.wait_for_timeout(2200)
        v = await visible(pg); check("contents link to p9 -> spread p8|p9", v["left"] == "p8" and v["right"] == "p9", str(v))
        check("address bar hash tracks the page", (await pg.evaluate("location.hash")) == "#p9")
        await pg.click('.term[data-term="Nine Hells"]'); await pg.wait_for_timeout(200)
        tipv = await pg.evaluate("(()=>{const t=document.getElementById('tip'); return [!t.hidden, t.textContent]})()")
        check("tap a glossary term shows its entry", tipv[0] and tipv[1] == [g for g in gloss if g.startswith("Nine Hells")][0], str(tipv[1]))
        await pg.screenshot(path="shot_tip.png")
        await pg.keyboard.press("Escape")
        await pg.click("#cont"); await pg.wait_for_timeout(2200)
        v = await visible(pg); check("Contents button -> p1", v["right"] == "p1", str(v))
        await pg.keyboard.press("End"); await pg.wait_for_timeout(2500)
        v = await visible(pg); check("End key -> back cover", v["state"] == 8 and v["left"] == "back", str(v))
        await pg.screenshot(path="shot_back.png")
        await pg.keyboard.press("Home"); await pg.wait_for_timeout(2500)
        v = await visible(pg); check("Home key -> front cover", v["state"] == 0, str(v))
        await pg.goto(URL + "#p11"); await pg.wait_for_selector("body.ready"); await pg.wait_for_timeout(600)
        v = await visible(pg); check("deep link #p11 -> spread p10|p11", v["left"] == "p10" and v["right"] == "p11", str(v))
        await pg.screenshot(path="shot_p10_11.png")
        await pg.goto(URL + "#glossary"); await pg.wait_for_selector("body.ready"); await pg.wait_for_timeout(600)
        v = await visible(pg); check("deep link #glossary -> p12 on the left", v["left"] == "p12", str(v))
        await pg.screenshot(path="shot_p12.png")
        await pg.goto(URL + "#p5"); await pg.wait_for_selector("body.ready"); await pg.wait_for_timeout(600)
        await pg.keyboard.press("ArrowRight"); await pg.wait_for_timeout(450); await pg.screenshot(path="shot_midflip.png")
        await pg.wait_for_timeout(1200)

        # 4. phone width: single pages, swipe, tap the page edges
        m = await b.new_page(viewport={"width": 390, "height": 800}, has_touch=True, is_mobile=True)
        m.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
        await m.goto(URL); await m.wait_for_selector("body.ready"); await m.wait_for_timeout(500)
        v = await visible(m); check("phone: single-page mode on the cover", v.get("single") and v["cur"] == "cover", str(v))
        await m.screenshot(path="shot_m_cover.png")
        await m.mouse.move(300, 300); await m.mouse.down(); await m.mouse.move(80, 305, steps=6); await m.mouse.up(); await m.wait_for_timeout(1200)
        v = await visible(m); check("phone: swipe left turns to p1", v["cur"] == "p1", str(v))
        await m.tap("body", position={"x": 370, "y": 400}); await m.wait_for_timeout(1000)
        v = await visible(m); check("phone: tap right edge turns to p2", v["cur"] == "p2", str(v))
        await m.screenshot(path="shot_m_p2.png")
        await m.goto(URL + "#p11"); await m.wait_for_selector("body.ready"); await m.wait_for_timeout(500); await m.screenshot(path="shot_m_p11.png")
        await m.goto(URL + "#p12"); await m.wait_for_selector("body.ready"); await m.wait_for_timeout(500); await m.screenshot(path="shot_m_p12.png")
        ov = await m.evaluate("[document.documentElement.scrollWidth, innerWidth]")
        check("phone: no sideways overflow", ov[0] <= ov[1], str(ov))
        check("no console errors or warnings", not errs, str(errs))
        await b.close()
    print("\nALL PASS" if ok else "\nSOMETHING FAILED")
asyncio.run(main())
