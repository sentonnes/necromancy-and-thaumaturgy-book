#!/usr/bin/env bash
# Rebuilds the print PDFs, the stapled booklet and the HTML book from the text files in this folder.
# Usage:  ./build.sh            builds into ./out
#         ./build.sh --check    also runs the browser test on the HTML (needs Playwright + Chrome)
set -euo pipefail
cd "$(dirname "$0")"
rm -rf out && mkdir out
cp final.md p11.tsv glossary.txt book.css book.js out/      # the scripts read these from the working folder
cd out
python3 ../final.py final.md --plain      # -> Necromancy and Thaumaturgy final.pdf   (6 sheets, 2 pages each)
python3 ../cover.py                       # -> Necromancy and Thaumaturgy cover.pdf   (1 sheet)
python3 ../booklet.py                     # -> Necromancy and Thaumaturgy booklet.pdf (4 sheets, double-sided)
python3 ../booklet_check.py               # fold simulation + pixel compare of every half
python3 ../make_html.py                   # -> Necromancy and Thaumaturgy book.html
cp "Necromancy and Thaumaturgy book.html" index.html
if [ "${1:-}" = "--check" ]; then
  python3 ../html_check.py "Necromancy and Thaumaturgy book.html"
fi
echo "Built into $(pwd)"
