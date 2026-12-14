#!/usr/bin/env bash
# Fetches the sample sources of the hearth audio set (both CC0) at the pinned commits, as sparse checkouts
# (about 4.8 GB on disk; only the folders that lib.py / music.py / sfx.py read). Nothing fetched here is shipped.
#   HEARTH_AUDIO_WORK=/path/to/work bash fetch.sh        (default /home/user/work/audio)
# Needs: git >= 2.27. Python side (make.sh): numpy scipy soundfile pedalboard pyloudnorm matplotlib pillow, and ffmpeg
# with libvorbis, aac and libmp3lame.
set -euo pipefail
WORK="${HEARTH_AUDIO_WORK:-/home/user/work/audio}"
mkdir -p "$WORK/src" "$WORK/out" "$WORK/cache"

fetch() { # name url commit paths...
	local name="$1" url="$2" commit="$3"; shift 3
	local dir="$WORK/src/$name"
	if [ ! -d "$dir/.git" ]; then
		git clone --filter=blob:none --no-checkout "$url" "$dir"
	fi
	git -C "$dir" sparse-checkout init --no-cone
	git -C "$dir" sparse-checkout set --no-cone "$@"
	git -C "$dir" fetch --filter=blob:none origin "$commit" 2>/dev/null || true
	git -C "$dir" checkout --quiet "$commit"
	echo "$name at $(git -C "$dir" rev-parse --short HEAD): $(du -sh "$dir" | cut -f1)"
}

# VSCO-2 Community Edition, Versilian Studios, CC0 1.0
fetch vsco https://github.com/sgossner/VSCO-2-CE.git 440300901dfe9275fd84e0b7763af1f8443ae62e \
  '/LICENSE' \
  '/Strings/Cello Section/' \
  '/Strings/Viola Section/' \
  '/Strings/Violin Section/' \
  '/Strings/Solo Contrabass/' \
  '/Brass/F Horn/sus/' \
  '/Brass/F Horn/stac/' \
  '/Brass/Trumpet/sus/' \
  '/Brass/Trumpet/stac/' \
  '/Brass/Tenor Trombone/sus/' \
  '/Brass/Tenor Trombone/stac/' \
  '/Brass/Tuba/sus/' \
  '/Percussion/' \
  '/Miscellania Raw/' \
  '/Woodwinds/Oboe/' \
  '/Woodwinds/Bassoon/sus/' \
  '/Woodwinds/Flute/susvib/' \
  '/Strings/Solo Violin/Arco Vib/' \
  '/Strings/Harp/' \
  '/VSCO 1 Percussion/drums/other/ethnic/giant/' \
  '/VSCO 1 Percussion/varMetal/various/' \
  '/VSCO 1 Percussion/varWood/log_drum/' \
  '/Brass/Trumpet/susvib/' \
  '/Brass/Tenor Trombone/vib/'


# Versilian Community Sample Library (VCSL), Versilian Studios, CC0 1.0
fetch vcsl https://github.com/sgossner/VCSL.git c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e \
  '/LICENSE' \
  '/Chordophones/Zithers/Dan Tranh/' \
  '/Chordophones/Zithers/Psaltery, Bowed and Plucked/' \
  '/Chordophones/Composite Chordophones/Folk Harp/' \
  '/Chordophones/Composite Chordophones/Concert Harp/' \
  '/Idiophones/Struck Idiophones/Anvil/' \
  '/Idiophones/Struck Idiophones/Bell Tree/' \
  '/Idiophones/Struck Idiophones/Brake Drum/' \
  '/Idiophones/Struck Idiophones/Clash Cymbals 1/' \
  '/Idiophones/Struck Idiophones/Gong 1/' \
  '/Idiophones/Struck Idiophones/Gong 2/' \
  '/Idiophones/Struck Idiophones/Hand Chimes/' \
  '/Idiophones/Struck Idiophones/Glockenspiel/' \
  '/Idiophones/Struck Idiophones/Mark Trees/' \
  '/Idiophones/Struck Idiophones/Suspended Cymbal 1/' \
  '/Idiophones/Struck Idiophones/Tubular Bells 1/' \
  '/Idiophones/Struck Idiophones/Tubular Bells 2/' \
  '/Idiophones/Struck Idiophones/Shaker, Small/' \
  '/Idiophones/Struck Idiophones/Tambourine 1/' \
  '/Idiophones/Struck Idiophones/Woodblock/' \
  '/Idiophones/Struck Idiophones/Slapstick/' \
  '/Idiophones/Struck Idiophones/Ratchet/' \
  '/Idiophones/Struck Idiophones/Cabasa/' \
  '/Idiophones/Struck Idiophones/Claves/' \
  '/Idiophones/Struck Idiophones/Finger Cymbals/' \
  '/Idiophones/Struck Idiophones/Triangles/' \
  '/Idiophones/Friction Idiophones/Wine Glasses/' \
  '/Membranophones/Other Membranophones/Ocean Drum/' \
  '/Membranophones/Struck Membranophones/Bass Drum 2/' \
  '/Membranophones/Struck Membranophones/Frame Drum/' \
  '/Membranophones/Struck Membranophones/Timpani 1/' \
  '/Membranophones/Struck Membranophones/Tom 1/' \
  '/Membranophones/Struck Membranophones/Darbuka/' \
  '/Aerophones/Edge-blown Aerophones/Pipe Organ/' \
  '/Aerophones/Edge-blown Aerophones/Renaissance Organ/' \
  '/Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder/' \
  '/Aerophones/Edge-blown Aerophones/Baroque Bass Recorder/' \
  '/Aerophones/Lip Aerophones/Didgeridoo/' \
  '/Idiophones/Struck Idiophones/Sleigh Bells/' \
  '/Idiophones/Struck Idiophones/Shaker, Large/' \
  '/Idiophones/Struck Idiophones/Vibraphone/Bowed/' \
  '/Idiophones/Struck Idiophones/Guiro/' \
  '/Idiophones/Struck Idiophones/Cajon/' \
  '/Idiophones/Struck Idiophones/Slit Drum/' \
  '/Idiophones/Struck Idiophones/Suspended Cymbal 2/' \
  '/Idiophones/Struck Idiophones/Clash Cymbals 2/' \
  '/Membranophones/Struck Membranophones/Snare Drum, Rope Tension/' \
  '/Membranophones/Struck Membranophones/Tom 2/' \
  '/Membranophones/Struck Membranophones/Bass Drum 1/' \
  '/Idiophones/Struck Idiophones/Tubular Glockenspiel/' \
  '/Idiophones/Struck Idiophones/Vibraslap/'

echo "sources ready in $WORK/src (the pitch-analysis cache in $WORK/cache is rebuilt on first use)"
