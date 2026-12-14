#!/bin/bash
# Regenerates every Hearth symbol asset: Cycles renders -> atlases, pay table images, contact sheets, MANIFEST.md.
# usage: build.sh [render dir]      env: PY = python with bpy 5.x, numpy, Pillow (default: the art3d venv)
# About 35 minutes on 4 cores. Renders are cached in the render dir as linear .npz; delete it for a clean build.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
PY=${PY:-/home/user/work/art3d/venv/bin/python}
OUT=${1:-/home/user/work/symbols/out/final}
STATIC="$HERE/../../../web/apps/crown-of-cinders/themes/hearth/static"
HANDOFF=${HANDOFF:-/home/user/work/handoff}
Q='RENDER|ANIM|Error|Traceback'
# stills (512 px master, 48 spp) + emission-only glow pass
for s in H1 H2 H3 H4 L1 L2 L3 L4 L5 W S P; do "$PY" "$HERE/render.py" $s 512 48 "$OUT" --glow 2>&1 | grep -E "$Q" || true; done
# win animations: specials + crown 20 frames, premiums 14, lows 12 (192 px)
for s in W S P H1; do "$PY" "$HERE/render.py" $s 256 24 "$OUT" --still 0 --anim 20 2>&1 | grep -E "$Q" || true; done
for s in H2 H3 H4; do "$PY" "$HERE/render.py" $s 256 24 "$OUT" --still 0 --anim 14 2>&1 | grep -E "$Q" || true; done
for s in L1 L2 L3 L4 L5; do "$PY" "$HERE/render.py" $s 192 20 "$OUT" --still 0 --anim 12 2>&1 | grep -E "$Q" || true; done
"$PY" "$HERE/pack.py" "$OUT" "$STATIC" "$HANDOFF"
