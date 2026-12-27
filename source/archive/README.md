# Archive: earlier files, kept so nothing is lost

None of these are needed to rebuild the book. The current files are in `../pdf/` and `../../index.html`.

- `templates/`: the early blank tracing templates, no text, A4 landscape with two A5 pages per sheet. Four iterations: `2-up`, `2-up v2`, `text pages`, `3cm header` (the last has 2 pages, the others 1).
- `drafts/`: layout iterations of the book itself, `draft` then `v2` to `v10`, plus `text only`. They use **earlier wording**, not the frozen final text. `v10` is the last version that has the tracing grid.
- `Necromancy and Thaumaturgy aged.pdf`: an aged-paper version, made as a reference only. Its text matches `v10`, so it also has the earlier wording. White paper is the working version for tracing.

## A tracing grid with the final text
`final.py` draws the tracing grid when run without `--plain`. From a copy of `source/`:
```
mkdir out && cp final.md p11.tsv glossary.txt out/ && cd out && python3 ../final.py final.md
```
This writes `Necromancy and Thaumaturgy draft v10.pdf`, now with the final text (the name is left over from the script).
