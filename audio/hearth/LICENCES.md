# Crown of Cinders, hearth theme: audio sources and licences

Every sound in `themes/hearth/static/assets/audio/` was rendered by the scripts in this folder from the two sample
libraries below, plus signals computed by the scripts themselves. No generative model, no soundfont, no stock music,
no third-party loops. Both libraries are CC0 1.0 (public domain dedication): no attribution is required and
commercial use is allowed. A credit line is still good manners: "Instrument samples: Versilian Studios (VSCO-2 CE, VCSL), CC0."

| Source | Author | URL | Pinned commit | Licence | Licence text |
|---|---|---|---|---|---|
| VSCO-2 Community Edition | Versilian Studios (Sam Gossner and contributors) | https://github.com/sgossner/VSCO-2-CE | `440300901dfe9275fd84e0b7763af1f8443ae62e` | CC0 1.0 Universal | `licences/VSCO-2-CE_LICENSE_CC0.txt` (the repository's `LICENSE`, verbatim) |
| Versilian Community Sample Library (VCSL) | Versilian Studios (Sam Gossner and contributors) | https://github.com/sgossner/VCSL | `c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e` | CC0 1.0 Universal | `licences/VCSL_LICENSE_CC0.txt` (the repository's `LICENSE`, verbatim) |
| Original work of this project | the scripts in this folder | `lib.py`, `music.py`, `sfx.py` | | project's own | n/a |

CC0 1.0 legal code: https://creativecommons.org/publicdomain/zero/1.0/legalcode

## What comes from where

**VSCO-2 CE** (`$HEARTH_AUDIO_WORK/src/vsco`)
- Strings: cello, viola and violin sections (spiccato, sustain with vibrato, tremolo, pizzicato), solo violin, solo contrabass.
- Brass: French horn, trumpet, tenor trombone (sustain, staccato), tuba. Woodwind: oboe.
- Percussion: "ethnic large" drum (mallet and sticks), log drum, bell-tree scrapes.
- Foley ("Miscellania Raw"): brick scrapes, glass breaks, chain, metal hits, room tone.

**VCSL** (`$HEARTH_AUDIO_WORK/src/vcsl`)
- Plucked and bowed: dan tranh zither (the "dulcimer" voice), folk harp, bowed psaltery.
- Winds: baroque tenor and bass recorder, pipe organ, didgeridoo.
- Tuned percussion: tubular bells, hand chimes, glockenspiel, bowed vibraphone, wine glasses.
- Drums: frame drums, concert bass drum, timpani, toms, darbuka, rope-tension snare.
- Metal and wood: anvil, brake drum, gong, clash and suspended cymbals (hits, rolls, scrapes, bowed), bell tree,
  mark tree, sleigh bells, triangle, finger cymbals, tambourine, shakers, cabasa, claves, woodblock, slapstick, ratchet,
  guiro, cajon, slit drum, ocean drum.

**Computed by the scripts (original)**
- Reverb impulse responses (`lib.make_ir`), envelopes, LFOs, filter sweeps, granular re-arrangement of the recordings above.
- The "choir" is not a choir sample: it is the string and recorder samples through vowel formant filters (`lib.vowel`).
- Fire, wind, whooshes and crackle are built from the recordings (ocean drum, cymbal rolls, ratchet, guiro, claves,
  brick, glass), not from synthesised noise.
- The compositions (the Crown motif, harmony, arrangement, every stinger) were written for this game in `music.py`
  and `sfx.py`.

The exact folders fetched are listed in `fetch.sh`.

## Tools (no audio content of theirs is in the output)

Python 3, numpy, scipy (BSD), soundfile / libsndfile (BSD / LGPL), pyloudnorm (MIT), matplotlib, Pillow,
pedalboard (GPLv3: used offline as a filter and compressor library on our own machine; not distributed, not linked
into the game), ffmpeg with libvorbis and the native AAC encoder (encoding only).

## Not used

The scouting phase's proof set used the MuseScore_General soundfont (MIT) for a choir patch; the production set does
not: nothing from any soundfont is in the shipped files. Not used either: FluidR3_GM, Sonatina Symphonic Orchestra,
anything with a non-commercial or attribution-required licence, any AI music or sound generator.

## The game's player library

Playback uses howler.js (MIT, https://github.com/goldfire/howler.js), already a dependency of `web/packages/utils-sound`.
