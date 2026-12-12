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
node render.mjs build/scene build/scene_png 2 frame_bg,frame_edge,frame_glow,cell_tile
node render.mjs build/extras build/extras_png 1
node render.mjs build/king build/king_png 1
node render.mjs build/premium build/premium_png 1
# volume and gloss for the symbols, then the painted effect sprites
python3 relight.py build/png2x build/relit 384
python3 relight.py build/premium_png build/premium_relit 384 h1_head,h1_jaw,s_crown,w_plate,w_text,p_tail,p_wing_l,p_wing_r,p_body
python3 fx.py build/fx_png
python3 pack.py build "${1:-../web/apps/crown-of-cinders/static}"
node render.mjs studio build/studio_png 2
python3 studio_logo.py build/studio_png "${1:-../web/apps/crown-of-cinders/static}"
