# Necromancy and Thaumaturgy: prop book, full project status

Updated 27 Dec 2026. In-world book by **Aldwyn Warfoot**, found in the Osborne Manor library (Chapter 1). It is player-facing, so nothing in it may leak campaign secrets: see the "keep out of the player book" list in `claude/necromancy_thaumaturgy_research.md` (not repeated here).

## Status
- **Print book (12 A5 pages): done.** Text frozen, see Appendix A.
- **Cover: done.** Front = title + one candle + author. Back = empty frame.
- **Stapled-booklet PDF (4 sheets, double-sided): done.**
- **Source files, fonts and PDFs: in the repo under `source/`.** A clean rebuild from a fresh copy gave a byte-identical HTML and pixel-identical PDFs.
- **Interactive HTML book: done and pushed to GitHub.** Not yet embedded in Notion. Not tested inside Notion.
- **Your job, not started by Claude:** trace the printed pages by hand and draw the illustrations.

## Where everything is
- **HTML book:** GitHub repo https://github.com/sentonnes/necromancy-and-thaumaturgy-book, branch `main`, file `index.html` (first commit `315e87d`). It was renamed from "Necromancy and Thaumaturgy book.html" so GitHub Pages can serve it from the repo root. GitHub Pages is **not** enabled yet (see "Hosting and Notion").
- **This file** is in the repo as `necromancy_thaumaturgy_book_status.md`. The repo copy is the master; the Claude project holds a mirror.
- **PDFs**, in [`source/pdf/`](source/pdf/):
  - `Necromancy and Thaumaturgy final.pdf`: 6 sheets, 2 pages per A4 landscape sheet, white, text only. For printing and tracing.
  - `Necromancy and Thaumaturgy cover.pdf`: 1 sheet, back cover left, front cover right.
  - `Necromancy and Thaumaturgy booklet.pdf`: 8 PDF pages = 4 sheets printed on both sides, ready to staple.
- **Build scripts, text and fonts:** [`source/`](source/). See `source/README.md` and "Rebuild notes".
- **Your own docs, not edited by Claude:** `claude/necromancy_thaumaturgy_draft.md` (may be older than Appendix A, check it) and `claude/necromancy_thaumaturgy_research.md`. The research doc's Cover section still lists the back-cover box "From the library of Osborne Manor", which you dropped.

## Page map (page numbers are printed on the pages)
1. Contents
2. On Thaumaturgy
3. The Shadowfell
4. How the Dead Pass
5. Those Who Do Not Pass
6. Bodies Without Souls
7. Made, Not Born
8. Manifestations in the World
9. Fiends and the Dead
10. Warding and Laying to Rest
11. Telling the Dead Apart (table: Dead / Looks like / Tell, 12 rows, alphabetical)
12. Glossary (21 entries, alphabetical)

## Print layout spec (rebuild reference)
- **Sheet:** A4 landscape (29.7 x 21 cm), two pages of 14.85 x 21 cm. Sheet k holds pages 2k-1 (left) and 2k (right). A 12.8 cm wide content box is centred in each half.
- **Look:** white paper, text only (no grid lines or columns on text pages), ink RGB (0.17, 0.11, 0.06) = #2b1c0f, a mid-sheet divider line RGB (0.35, 0.24, 0.12) at 0.8 pt. The divider is the cut line on the 2-up sheets and the fold line in the booklet.
- **Fonts:** Almendra Regular and Almendra Bold (from `@fontsource/almendra`, SIL OFL). Chosen as a scribe-style font that is not Comic Sans.
- **Header:** 3 cm tall (1 to 4 cm from the top). Title 42 pt Almendra Bold, centred. A title wider than 12 cm splits into two balanced lines (baselines 2.3 and 3.6 cm; one-line titles sit at 3.2 cm).
- **Margins on every page:** running title "Necromancy and Thaumaturgy" 13 pt in the top margin, author "Aldwyn Warfoot" 13 pt in the bottom margin, page number 18 pt centred (baseline 19.7 cm from the top).
- **Body (pages 2-10):** Almendra 15.5 pt. Text block 12.3 cm wide, first-line indent 0.6 cm, no gap between paragraphs. Line step = min(1 cm, 15 cm / number of lines), starting at 4 cm. Pages 6, 8, 9 and 10 therefore use tighter steps (about 0.94 or 0.88 cm) instead of smaller type.
- **Contents (page 1):** title "Contents". 11 entries, one line each, a small skull beside each, page number on the right. Font auto-fitted so the widest title is at most 10.4 cm (25.5 pt). Rows 1 cm apart.
- **Table (page 11):** 15.0 pt. First column bold, at most two lines per cell. Header baseline 4.45 cm, first row 5.22 cm, row pitch 1.17 cm.
- **Glossary (page 12):** 15.5 pt, two columns 6.0 cm wide (10 entries, then 11), hanging indent 0.35 cm, term in bold.
- **Tracing:** you print, trace by hand and draw your own illustrations. An aged-paper version was made only as a reference. White is the working version.

## Cover spec
- One A4 landscape sheet: back cover left, front cover right, each with a double-line border (2.2 pt and 0.8 pt, 0.25 cm apart) inside the 1 cm margin, and the mid-sheet divider.
- **Front:** "Necromancy / and / Thaumaturgy" in Almendra Bold, about 50 pt, auto-fitted so "Thaumaturgy" is at most 11 cm wide ("and" is smaller and regular). One simple candle under the title (flame, wick, wax body, two drips, dish). "Aldwyn Warfoot" in 26 pt near the bottom.
- **Back:** border only. The "From the library of Osborne Manor" box was dropped at your request.

## Stapled booklet (imposition)
- 4 sheets, 8 PDF pages. The inside of each cover is blank. Fold line printed on every side except the back of sheet 1.

| Sheet | Front (left / right) | Back (left / right) |
|---|---|---|
| 1 | back cover / front cover | blank / blank |
| 2 | 12 / 1 | 2 / 11 |
| 3 | 10 / 3 | 4 / 9 |
| 4 | 8 / 5 | 6 / 7 |

- **Print:** A4, landscape, Actual size (not Fit), two-sided, **flip on short edge**. Test with PDF pages 3-4 (sheet 2) first: page 2 should be on the back of page 1, page 11 on the back of page 12, and everything upright. If the backs come out upside down, switch to flip on long edge.
- **Assemble:** stack the sheets in print order (sheet 1 outermost), fold on the middle line with the cover outside, staple twice on the fold.
- **Checked:** a simulated fold gives front cover, blank, pages 1-12, blank, back cover. Every half matches its source page pixel for pixel.

## Interactive HTML book
- **One self-contained file** (about 140 KB): fonts embedded, no external requests. Works inside a sandboxed iframe.
- **Reading order** mirrors the booklet: front cover, inside cover, pages 1-12, blank, back cover, shown as two-page spreads with a page-turn animation. Narrow screens (phones) switch to one page at a time.
- **Controls:** previous/next buttons, a Contents button, arrow and Page keys, Home and End, swipe, tap the outer edge of a page. Contents rows are clickable. The first mention on each page of any of the 21 glossary terms (plurals included) is tappable and shows that glossary entry.
- **Deep links** by URL hash: `#p1` to `#p12`, `#contents`, `#glossary`, `#cover`, `#back`.
- **Look:** parchment pages, leather covers, flickering candle flame. This is the on-screen copy, not the white print version. You have not yet said whether to keep this look or match the white print.
- **Text:** identical to Appendix A, with the same line breaks as the print (the print's line-step rule is ported).
- **Tested** in Chrome (Playwright): text matches paragraph by paragraph, line counts equal the print at three window sizes, navigation, contents links, glossary pop-ups, hash links, phone width, sandboxed iframe, no console errors.

## Hosting and Notion
1. **GitHub Pages (not enabled yet):** repo Settings, Pages, "Deploy from a branch", `main`, folder `/ (root)`. Free accounts need a public repo for Pages, so check the repo's visibility. The address will follow the pattern `https://sentonnes.github.io/necromancy-and-thaumaturgy-book/` (unverified until Pages is on).
2. **Notion:** on the public `Home` branch, type `/embed` and paste the Pages address. Drag the block wide and tall (about 700 px high). Notion takes the link, not pasted HTML. Link to one page by adding `#p9` and so on.
3. **Public-page cautions:** publishing a Notion page also publishes its subpages, so keep the book under `Home`. Anyone with the embed's address can open it.

## Decisions made
- A5 pages, 12 pages: page 1 is the contents, then 11 sections. Text-only layout, no columns.
- The in-world author is Aldwyn Warfoot, not you. Title and author repeat in the margins of every page.
- Rules baseline is 5.5e. The word used throughout is "Mortal Realm" (never "Material Realm" or "Material Plane").
- Glossary additions: devils, demons, Outer Planes and related terms, in alphabetical order.
- Cover: one candle, back is an empty frame.
- Print for tracing is white. The HTML is parchment and leather (open question above).
- Feywild companion book: cut (27 Dec 2026). Its notes (`claude/feywild_book_plan.md`, `claude/feywild_research.md`) were left in the project, not deleted.
- The repo is public and the author does not mind players finding it, so the full Lich note is kept below.

## Open items
- **Lich row, page 11:** "Comes back if its hidden vessel survives" sits close to the campaign secret about souls held in objects. You kept it. Confirm it is intentional.
- **Research doc:** update its Cover note if you want it to match (back-cover box dropped).
- **Enable GitHub Pages, embed in Notion, test it there.**
- **Decide the HTML look:** parchment and leather, or plain white.

## Rebuild notes
- **Everything is in [`source/`](source/):** `final.md`, `p11.tsv`, `glossary.txt` (the text); `final.py` (print layout); `cover.py`; `booklet.py` (PyMuPDF, clips each half 2 pt short of the centre line and redraws the divider); `booklet_check.py` (fold simulation and pixel compare); `make_html.py` with `book.css` and `book.js`; `html_check.py` (Playwright); `fonts/`; `pdf/`; `build.sh`.
- **Rebuild:** `pip install reportlab pymupdf fonttools numpy`, then `source/build.sh` (add `--check` for the browser test, which needs `playwright` and Chrome). Output goes to `source/out/` (not committed). Copy `out/index.html` over the root `index.html` to update the published book.
- **If the text changes:** edit the three text files in `source/`, rebuild, then replace the PDFs in `source/pdf/` and the root `index.html` with the new ones. The cover only changes if the title or author does.
- **Verified:** a rebuild from a fresh copy of `source/` gave an HTML with the same md5 as the published `index.html`, and PDFs with zero pixel difference and identical text.
- **The earlier parsing script** (`prep.py`, which split the pasted text into the three text files) was not kept. The three text files are the frozen result, and Appendix A has the same text.

---

## Appendix A: final text, frozen as built (printed, booklet and HTML versions)

Copied word for word from the files the books were built from. Page headings below are labels only; the printed titles are the text after the page number.

### p2 On Thaumaturgy

On the topic of thaumaturgy there is much to be said. The commoner may know it better as wonder-working: the practice of calling upon divine beings, and working through the natural world, to get one's desired results. Priests, saints and, above all, occultists who study the world around them have pursued it through the ages.

Yet it has a darker side: necromancy. In this book I will set out both its consequences and its benefits, so that the reader may better guard against it. With the right tools, dedication and daring, one may stand against the undead. It all begins with understanding, which these pages seek to provide.

### p3 The Shadowfell

We turn first to the Shadowfell, an echo of the Mortal Realm as we know it, full of decay and death. Unlike the Feywild, it is bleak, desolate and void of strong colour. The sky is black, with no sun or stars. Night there is near eternal, much like the undead denizens that roam its land.

Passages to this realm can be found where one would expect mass death, such as graveyards and battlefields. At other times, short-lived openings may appear wherever the dead linger, unable to move across. The Shadowfell is where many undead are drawn from, where some may return, and where we hope never to find ourselves.

### p4 How the Dead Pass

The way one naturally passes upon death is much the same for all mortals. There are rare exceptions, but those are a subject for later pages.

Once a mortal has died, their spirit is released and leaves the Mortal Realm for the Outer Planes. This journey differs for every spirit: some take a day, some take months. Most arrive on the Fugue Plane and wait there until a servant of their god or gods collects them and judgement is placed upon them. What follows is determined by how they lived: bliss, punishment or even endless war.

Those left unclaimed wander the Fugue Plane, often unaware that they have died, until one day they fade into oblivion, are collected by the Lord of the Dead, or find themselves in the Shadowfell.

### p5 Those Who Do Not Pass

Not all spirits are released peacefully. Some die in ways that bar their passage from the very beginning: in the grip of extreme emotion, with business unfinished, or by horrific means.

Spirits trapped in the Mortal Realm are known as ghosts, and they take many forms. Not all are aggressive, but most are, and their unnatural state is a danger to mortals. Many behave as they did in life, some not even knowing that they are dead. Others can think of nothing but what binds them to the living.

Their reach into the world is limited, though at times they can move objects. Mortals are not so safe, for a desperate or vengeful ghost may possess the living. If you encounter a ghost, do not approach it. Seek out a cleric, for spirits are easily enraged.

### p6 Bodies Without Souls

So far only spirits have been discussed, but there is the matter of the body as well. Most bodies lie still after death. With the spirit gone, they cease to move, to function, to live. This is not always so.

Almost all undead were once alive. They are powered by a negative energy from the Shadowfell, the very antithesis of life, and this is why the air around them can feel cold. They produce no warmth of their own and they do not sleep. They need no food, though some still crave it, mostly flesh.

They may be bare bones, such as wandering skeletons, or corpses, such as shambling zombies. Some are mindless, while others think but rarely change. The manner of a death will tell how the dead rise. There is no cure for undeath. The walking dead can only be slain.

### p7 Made, Not Born

So far we have only discussed the undead that arise from unnatural circumstance, yet some are made, not born. There are those who create undead servants, mindless things that obey every command and never tire, no matter their burden.

More terrible still are those who choose undeath for themselves, from a fear of death or a hunger for power. Such are liches and mummy lords: monstrous beings who seek an eternity of unlife to fulfil their evil plans.

Some undead even turn those they kill into more of their own, as vampires do with their spawn. This further denies those spirits their afterlife, binding them to the Mortal Realm until they are slain.

### p8 Manifestations in the World

While the undead are easy to recognise on sight, one would want more warning of their presence, given the peril of being near them. Before they come into view, one may catch a whiff of rot from the corpse they inhabit, or hear the grinding of bones that move without flesh. A place will often grow cold, and a sense of loneliness or longing may set in, for the negative energy of the dead stirs dark feelings in the living.

Objects may be haunted too, and not behave as they should: clocks turn backwards, wheels turn on their own and doors open with nobody to open them. Animals are a good guide, as they rarely go near a place they sense to be unnatural. A ghost, when witnessed, looks like frosted glass or a pale fog, and no wall will hold it back. Some undead are unfortunately invisible, and often only a change in temperature betrays them.

### p9 Fiends and the Dead

Undeath is not the only trap for a soul: devils and demons hunger for them too.

Devils, lawful by bargain, are fiends that punish damned souls, whether for how a mortal lived or for a foolish deal struck in return for some favour. In the Nine Hells such a soul is given a body and tormented until its magic is drawn out, then reborn as a lemure with no memory of what it was. Beware the scheming devil, for what it seeks is not in your best interest.

Demons, chaotic by force, are more crass but no less brutal. Where devils bargain, demons raid, snatching the waiting dead from the Fugue Plane before their god's servants can collect them. To the Abyss, a soul is merely fuel for endless war: it may become a mane, a mindless creature sent to die in battle, or be traded as currency.

### p10 Warding and Laying to Rest

How one deals with the undead depends on the manner of their making. A spirit held to the Mortal Realm by unfinished business may move on once that business is done, or once the spirit believes it is.

Other dead can only be bested by steel or flame. Vampires and liches are monstrous foes, not easily slain, and call for special steps to ensure they stay dead.

Magic can aid you. Gentle repose keeps a corpse from rising, protection from evil and good guards against possession, and a cleric may turn the dead away. Many clerics and paladins carry such spells and tools.

A caster's circle of salt and powdered silver will keep the dead out, holy water sears them, and a vampire cannot enter a home uninvited.

Beware, in the noble cause of freeing the undead, not to become one yourself.

### p11 Telling the Dead Apart

| Dead | Looks like | Tell |
|---|---|---|
| Banshee | Wailing spirit | No wail in sunlight |
| Ghost | See-through self | Haunts what mattered; may possess |
| Lich | A deathless spellcaster | Comes back if its hidden vessel survives |
| Mummy | Frail-looking, very strong | Fearful gaze; withering curse |
| Poltergeist | Unseen | Plays cruel tricks |
| Revenant | Own body, or a matching new one | Hunts those who wronged it |
| Shadow | Living silhouette | Saps strength; weak in sunlight |
| Specter | Bodiless spirit | Drawn to darkness |
| Vampire | A charming person | Needs an invitation; rests by day |
| Wight | Withered warrior | Remembers; drains life |
| Will-o'-wisp | Ball of light | Lures others to their doom |
| Wraith | Spectral, life-hungry evil | Weak in sunlight; commands specters |

### p12 Glossary

- Abyss: home of the demons
- Demon: a chaotic fiend that takes souls by force
- Devil: a lawful fiend that takes souls by bargain
- Feywild: a vivid echo of the Mortal Realm
- Fugue Plane: where spirits wait to be collected
- Lemure: the lowest of devils, made from a tormented soul
- Lord of the Dead: gathers those no god has claimed
- Mane: a mindless demon, made from a lost soul
- Mortal Realm: the world of the living
- Mummy lord: a mighty mummy with plans of its own
- Necromancy: the magic of life, death and unlife
- Negative energy: the force that moves the undead
- Nine Hells: home of the devils
- Outer Planes: where spirits go after death
- Possession: a spirit seizing control of the living
- Shadowfell: a bleak, colourless echo of the Mortal Realm
- Skeleton: bare bones that walk
- Spawn: undead made from another's victim
- Thaumaturgy: wonder-working
- Undead: the once-living, moving still
- Zombie: a shambling corpse
