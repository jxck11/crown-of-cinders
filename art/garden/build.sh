#!/bin/sh
# Rebuilds every graphic of the cinder garden style from code.
# usage: sh build.sh [path to this theme's static folder]
set -e
cd "$(dirname "$0")"
OUT="${1:-../../web/apps/crown-of-cinders/themes/garden/static}"
python3 symbols.py build/svg
python3 scene.py build/scene
python3 kingrig.py build/king
python3 fx.py build/fx
node render.mjs build/svg build/sym 0.75
node render.mjs build/scene build/scene_png 1
node render.mjs build/king build/king_png 1
node render.mjs build/fx build/fx_png 1
python3 pack.py build "$OUT"
mkdir -p "$OUT/assets/fonts"
# the title face ships as woff2 (SIL Open Font License, text beside it); body copy uses Inter from the shared files
python3 -c "
from fontTools.ttLib import TTFont
import sys
f = TTFont('fonts/titanone-TitanOne-Regular.ttf'); f.flavor = 'woff2'; f.save(sys.argv[1])
" "$OUT/assets/fonts/TitanOne.woff2"
cp fonts/titanone-OFL.txt "$OUT/assets/fonts/TitanOne-OFL.txt"
