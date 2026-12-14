#!/bin/bash
# build.sh: rebuild every lettering + interface asset of the hearth theme from source.
#   PY    = a python with bpy (Blender 5) for the Cycles renders      (default: /home/user/work/art3d/venv/bin/python)
#   WORK  = scratch folder for bakes and renders                      (default: /home/user/work/ui/out)
#   usage: ./build.sh [all|fonts|bake|render|pack]     about 45 min of CPU for "all" on 2 threads
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
PY=${PY:-/home/user/work/art3d/venv/bin/python}; WORK=${WORK:-/home/user/work/ui/out}
STATIC="$HERE/../../../web/apps/crown-of-cinders/themes/hearth/static/assets"
HANDOFF=${HANDOFF:-/home/user/work/handoff}
step=${1:-all}; mkdir -p "$WORK"
if [ $step = all ] || [ $step = fonts ]; then
  # needs fontTools + brotli (PYTHONPATH may point at a folder holding brotli)
  python3 make_fonts.py "$WORK/../fonts_out" && cp "$WORK"/../fonts_out/* "$STATIC/fonts/"
fi
if [ $step = all ] || [ $step = bake ]; then
  for s in a b c type; do python3 sheets.py $s "$WORK"; done          # -> $WORK/sheet_<s>/
  for s in kit cards icon mult; do python3 modal.py $s "$WORK"; done
  python3 words.py "$WORK"
  python3 logo.py stacked 0.8 "$WORK/logo_stacked"; python3 logo.py wide 0.6 "$WORK/logo_wide"
fi
if [ $step = all ] || [ $step = render ]; then
  for d in "$WORK"/sheet_a "$WORK"/sheet_b "$WORK"/sheet_c "$WORK"/sheet_type "$WORK"/sheet_mult "$WORK"/sheet_kit "$WORK"/sheet_cards "$WORK"/sheet_icon "$WORK"/w_* "$WORK"/logo_stacked "$WORK"/logo_wide; do
    THREADS=${THREADS:-2} $PY rsheet.py "$d" "$d.png" ${SPP:-32} 1 | grep -E "RSHEET|Error|Traceback" || true
  done
fi
if [ $step = all ] || [ $step = pack ]; then
  python3 pack.py "$WORK" "$STATIC"
  python3 manifest.py "$WORK/../frames/_packed.json" "$STATIC" > MANIFEST.md
  python3 handoff.py "$WORK/../frames" "$STATIC" "$HANDOFF"
fi
