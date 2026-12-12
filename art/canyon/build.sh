#!/bin/sh
# Rebuilds every graphic of the Coyote Canyon theme from code.
# usage: sh build.sh [path to this theme's static folder]
# The file names match the first theme's, so ../pack.py packs both.
set -e
cd "$(dirname "$0")"
OUT="${1:-../../web/apps/crown-of-cinders/themes/canyon/static}"
python3 symbols.py build/svg
python3 scene.py build/scene
python3 extras.py build/extras
python3 coyote.py build/king
python3 premium.py build/premium
node render.mjs build/svg build/relit 0.75
node render.mjs build/premium build/premium_relit 0.75
node render.mjs build/scene build/scene_png 1 bg_base,bg_feature
node render.mjs build/scene build/scene_png 2 frame_bg,frame_edge,frame_glow,cell_tile
node render.mjs build/extras build/extras_png 1
node render.mjs build/king build/king_png 1
# the effect sprites the first theme paints with numpy are flat cartoon drawings here
mkdir -p build/fx_png
for n in win_frame shock flare rays puff shard fog flame_0 flame_1 flame_2 flame_3 flame_4 flame_5 flame_6 flame_7 \
	burst_0 burst_1 burst_2 burst_3 burst_4 burst_5 burst_6 burst_7 burst_8 burst_9 burst_10 burst_11 \
	coin_0 coin_1 coin_2 coin_3 coin_4 coin_5 coin_6 coin_7; do cp build/extras_png/$n.png build/fx_png/$n.png; done
python3 ../pack.py build "$OUT"
python3 finish.py build "$OUT"
