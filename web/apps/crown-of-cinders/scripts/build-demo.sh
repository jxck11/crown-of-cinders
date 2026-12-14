#!/usr/bin/env bash
# Builds the play-money preview (see src/game/demo.ts) into ./build.
#   THEME=hearth pnpm build:demo        (THEME as in svelte.config.js; default cinders)
# Hash routing does not allow page options, so +layout.ts is set aside for the build.
# One build at a time per checkout: it writes ./build and ./.svelte-kit.
set -u
cd "$(dirname "$0")/.."
log="/tmp/coc-demo-build-${THEME:-cinders}.log"
mv src/routes/+layout.ts /tmp/coc-layout.ts.bak
trap 'mv /tmp/coc-layout.ts.bak src/routes/+layout.ts' EXIT
# vite can stay alive after it has finished writing, so stop it once the site is written
VITE_DEMO=1 pnpm exec vite build > "$log" 2>&1 &
pid=$!
for _ in $(seq 1 300); do
	grep -q "✔ done" "$log" && break
	kill -0 $pid 2>/dev/null || break
	sleep 1
done
sleep 2
kill $pid 2>/dev/null
tail -3 "$log"
grep -q "✔ done" "$log" || exit 1
# which theme this build is (scripts/shoot.mjs checks it)
echo "${THEME:-cinders}" > build/theme.txt
