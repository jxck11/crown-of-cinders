#!/usr/bin/env bash
# Regenerates the whole hearth audio set from the sample sources: every cue, the sprites in the game, the front end's
# cue list, the measurements, the docs and the listening demo. About 12 minutes on one core.
#   bash make.sh            everything          bash make.sh fetch | music | sfx | sprites | verify | docs | demo | sheet
# Scratch (samples, rendered WAVs, reports) lives in $HEARTH_AUDIO_WORK (default /home/user/work/audio), not in the repo.
set -euo pipefail
cd "$(dirname "$0")"
export HEARTH_AUDIO_WORK="${HEARTH_AUDIO_WORK:-/home/user/work/audio}"
step="${1:-all}"
run() { [ "$step" = all ] || [ "$step" = "$1" ]; }

run fetch   && { [ -d "$HEARTH_AUDIO_WORK/src/vcsl/.git" ] && [ -d "$HEARTH_AUDIO_WORK/src/vsco/.git" ] && [ "$step" = all ] || bash fetch.sh; }
run music   && python3 music.py                 # bgm_*.wav            -> $HEARTH_AUDIO_WORK/out
run sfx     && python3 sfx.py                   # sfx_*.wav, amb_*.wav -> $HEARTH_AUDIO_WORK/out
run sprites && python3 build.py                 # encode + round-trip checks -> web/.../themes/hearth/static/assets/audio, src/themes/hearth/audio/names.ts
run verify  && python3 verify.py                # measure as shipped   -> out/verify/report.md, stats.json (exit 1 if any check fails)
run docs    && python3 docs.py                  # CUES.md
run demo    && python3 demo.py                  # handoff/audio-demo.mp3
run sheet   && python3 sheet.py                 # handoff/audio-spectrograms.png
echo "done: $step"
