# Source: Necromancy and Thaumaturgy

Everything needed to rebuild the prop book by Aldwyn Warfoot. Full project notes are in [`../necromancy_thaumaturgy_book_status.md`](../necromancy_thaumaturgy_book_status.md).

## Contents
- `final.md`, `p11.tsv`, `glossary.txt`: the frozen book text (pages 2-10 prose, the page 11 table, the page 12 glossary).
- `final.py`: print layout, 6 sheets with 2 A5 pages each (`--plain` = white paper).
- `cover.py`: the cover sheet.
- `booklet.py`: imposes the final pages and the cover into the stapled booklet (4 sheets, double-sided, flip on short edge).
- `booklet_check.py`: fold simulation and pixel compare of every half against its source page.
- `make_html.py`, `book.css`, `book.js`: build the single-file interactive HTML book (fonts embedded).
- `html_check.py`: browser test of the HTML (Playwright + Chrome).
- `fonts/`: Almendra Regular and Bold (SIL Open Font License, see `fonts/LICENSE-Almendra.txt`).
- `pdf/`: the delivered print files. `final` is for printing and tracing, `cover` is one sheet, `booklet` is ready to staple.
- `archive/`: earlier templates, drafts and an aged-paper version, kept so nothing is lost. They use earlier wording. See `archive/README.md`.
- `build.sh`: runs all of the above into `out/` (not committed).

## Rebuild
```
pip install reportlab pymupdf fonttools numpy
./build.sh
```
- Optional browser test: `pip install playwright` then `./build.sh --check` (needs Chrome).
- Output lands in `source/out/`. Copy `out/index.html` over `../index.html` to update the published book.
- To change the text, edit `final.md`, `p11.tsv` or `glossary.txt` and rebuild. The cover only changes if the title or author does (`cover.py`).

## Printing the booklet
- A4, landscape, Actual size (not Fit), two-sided, **flip on short edge**.
- Test with PDF pages 3-4 first: page 2 should be on the back of page 1, page 11 on the back of page 12, and everything upright. If the backs come out upside down, switch to flip on long edge.
- Stack the sheets in print order (sheet 1 outermost), fold on the middle line with the cover outside, staple twice on the fold.
