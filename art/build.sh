#!/bin/sh
# Rebuilds every graphic from code. usage: sh build.sh [path to the game app's static folder]
set -e
cd "$(dirname "$0")"
python3 make_fonts.py
python3 symbols.py build/svg
python3 scene.py build/scene
python3 extras.py build/extras
python3 king.py build/king
python3 premium.py build/premium
node render.mjs build/svg build/png2x 2
node render.mjs build/scene build/scene_png 1 bg_base,bg_feature
node render.mjs build/scene build/scene_png 2 frame_bg,frame_edge,frame_glow
node render.mjs build/extras build/extras_png 1
node render.mjs build/king build/king_png 1
node render.mjs build/premium build/premium_png 0.5
python3 pack.py build "${1:-../web/apps/crown-of-cinders/static}"
node render.mjs studio build/studio_png 2
python3 studio_logo.py build/studio_png "${1:-../web/apps/crown-of-cinders/static}"
