#!/usr/bin/env bash
# Rebuilds every scene-art asset of the hearth theme from source.
#   ./build.sh            post-process + pack from the renders kept in $WORK (minutes, no Blender)
#   ./build.sh render     also re-render with Cycles first (about 1.5 h on 4 free cores)
# Needs: Blender as a Python module (bpy 5.x) for the render step; numpy + Pillow (with WebP) for everything else.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$HERE/../../../web/apps/crown-of-cinders"
SPR="$APP/themes/hearth/static/assets/sprites"
WORK="${WORK:-/home/user/work/scene}"
BPY="${BPY:-/home/user/work/art3d/venv/bin/python}"
PY="${PY:-python3}"
mkdir -p "$WORK/frames" "$WORK/frames_scene" "$WORK/out" "$SPR"
cd "$HERE"

if [ "${1:-}" = "render" ]; then
  # the hall: one square render per mood, same camera (scene.py writes <out>.json with the brazier fire positions)
  "$BPY" scene.py base    1536 192 "$WORK/raw_base.png"
  "$BPY" scene.py feature 1536 192 "$WORK/raw_feature.png"     # optional: see MANIFEST "feature background"
  # the board: 4 x 3 sheet of slabs / ember states at 256 px per cell, and the bed (kerb + coal floor) at 200 px per cell
  PX=384 "$BPY" board.py slabs 96 "$WORK/slabs_p.png"
  "$BPY" board.py bed 40 "$WORK/bed_raw.png"
  "$BPY" board.py icon 64 "$WORK/icon_raw.png"
fi

# backgrounds: grade, then cut the wide and tall crops (crop boxes live in crops.py)
"$PY" post_bg.py base "$WORK/raw_base.png" "$WORK/g_base.png"
"$PY" crops.py "$WORK/g_base.png" "$WORK/out/bg_base.png" "$WORK/out/bg_base_portrait.png"
if [ -f "$WORK/raw_feature.png" ] && [ "${FEATURE_FROM_BASE:-0}" != "1" ]; then
  "$PY" post_bg.py feature "$WORK/raw_feature.png" "$WORK/g_feature.png"
else
  "$PY" post_bg.py feature "$WORK/raw_base.png" "$WORK/g_feature.png"      # relight the base render in the grade
fi
"$PY" crops.py "$WORK/g_feature.png" "$WORK/out/bg_feature.png" "$WORK/out/bg_feature_portrait.png" feature
"$PY" finish.py "$WORK" "$SPR"            # webp export of backgrounds, loading background, icon

# board
"$PY" boardpost.py slabs "$WORK/slabs_p.png" "$WORK/frames_scene"
"$PY" boardpost.py bed "$WORK/bed_raw.png" "$WORK/frames_scene" "$WORK/out"
"$PY" finish.py "$WORK" "$SPR" bed
"$PY" atlas.py scene "$WORK/frames_scene" "$SPR"

# fx
"$PY" fx_flame.py "$WORK/frames"
"$PY" fx_misc.py "$WORK/frames"
"$PY" atlas.py fx "$WORK/frames" "$SPR"

# review sheets
mkdir -p /home/user/work/handoff
"$PY" sheets.py "$SPR" "$WORK/frames_scene" "$WORK/frames" "$WORK/raw_base.png.json" /home/user/work/handoff/scene-sheet.png
"$PY" fxsheet.py "$WORK/frames" /home/user/work/handoff/fx-sheet.png
echo "scene art built into $SPR"
