# Hearth scene art: manifest

Everything here is built by `./build.sh` (sources in this folder) into
`web/apps/crown-of-cinders/themes/hearth/static/assets/sprites/`. Review sheets: `/home/user/work/handoff/scene-sheet.png`, `fx-sheet.png`.

## How it is made
- `scene.py` + `lib3d.py`: the ruined throne hall, modelled in code, rendered with Blender Cycles (1536 px square, 192 samples, OIDN).
  One camera for every background (20 mm, at the foot of the hearth). `post_bg.py` grades it (cold blue-grey world, fire the only
  saturated colour; or the fire palette for free spins), `crops.py` cuts the wide and tall crops and puts the calm dark centre
  under the board of each layout.
- `board.py`: Cycles renders of the charcoal slabs / ember states (ortho, key top-left, warm rim from below), the hearth bed
  (stone kerb, iron straps, glowing coal floor) and the icon. `boardpost.py` builds the frames and the two bed sprites.
- `fx_flame.py`, `fx_misc.py` (+ `lib2d.py`): simulated / procedural fire, burst, smoke, sparks, light. `atlas.py` packs
  (trimmed frames, JSON-hash, one WebP page per atlas). `fluid.py` / `fx_fire.py`: an earlier fluid-solver attempt, not used.

## Single images
| File | Size | Notes |
|---|---|---|
| `bg_base.webp` | 2048 x 1152 | base game, wide. Hearth mouth / board centre at 50%, 47%. Crop of the square render: x 0-1536, y 20-884, scaled 4/3 |
| `bg_base_portrait.webp` | 1152 x 2048 | base game, tall. Board centre at 50%, 42%. Crop x 408-1128, y 256-1536, scaled 1.6 (softer than the wide one) |
| `bg_feature.webp`, `bg_feature_portrait.webp` | same | free spins: same camera and crops, relit orange-red. Currently the BASE render relit in the grade (`post_bg.py feature`); `scene.py feature` holds a true relit set-up (hearth light from behind the viewer) that was not rendered for lack of CPU: `./build.sh render` picks it up |
| `scene_bed.webp` | 1520 x 1320 | the hearth bed with its 30 cold slabs baked in. Anchor centre. **Inner rect (the 6 x 5 board): x 160, y 160, w 1200, h 1000**; cell (c, r) = x 160 + 200c, y 160 + 200r, 200 x 200. Kerb stones: 90 px around the inner rect (x 70-1450, y 70-1250); the outer 70 px are ash drift and shadow fading to transparent |
| `scene_bed_feature.webp` | 1520 x 1320 | same registration, coal floor roaring, kerb and slab edges fire-lit: crossfade over `scene_bed` |
| `loading_bg.webp`, `loading_bg_portrait.webp` | 2048 x 1152, 1152 x 2048 | loading page: the same hall with the throne uncovered (no dark centre). Same crops as bg_base, so it can crossfade into the game |
| `loading_icon.webp` | 512 x 512 | game icon / thumbnail: a white-hot ember slab among cold ones (opaque, dark ground) |

## Brazier fire positions
Put `fx_flame_00..23` (ADD, anchor 0.5, 0.9) at these points, in background pixels (top-left origin); offset each loop by a few frames.
Add an `fx_glow` (tint 0xFF6A1A, alpha 0.25-0.4, flicker) behind each. In free spins scale the flames x 1.5.

| Fire | bg wide (2048 x 1152) | flame scale | bg tall (1152 x 2048) | flame scale |
|---|---|---|---|---|
| `near_left` | 437, 833 | 1.34 | out of frame | 1.60 |
| `near_right` | 1601, 834 | 1.30 | out of frame | 1.55 |
| `dais_left` | 867, 817 | 0.44 | 388, 603 | 0.53 |
| `dais_right` | 1185, 817 | 0.44 | 769, 603 | 0.53 |
| `foot_left` | out of frame | 1.99 | 19, 1453 | 2.39 |
| `foot_right` | out of frame | 1.99 | 1132, 1453 | 2.39 |

`near_*`: the iron baskets flanking the board; `dais_*`: small ones at the throne (behind the board on most layouts); `foot_*`: the low bowls
at the foot of the hearth (tall crop only, half cut by the screen edge).

## Atlas `scene.json` + `scene.webp` (1024 x 1354)
| Frame | Size | Anchor | Blend | Use |
|---|---|---|---|---|
| `scene_cell_win.png` | 256 x 256 | 0.5, 0.5 | add | win highlight for one cell: hot rim + inner glow; pulse alpha |
| `scene_ember_1.png` | 256 x 256 | 0.5, 0.5 | normal | the four heat levels the code uses now (= x2, x8, x32, x256 states with the bloom baked in) |
| `scene_ember_2.png` | 256 x 256 | 0.5, 0.5 | normal | the four heat levels the code uses now (= x2, x8, x32, x256 states with the bloom baked in) |
| `scene_ember_3.png` | 256 x 256 | 0.5, 0.5 | normal | the four heat levels the code uses now (= x2, x8, x32, x256 states with the bloom baked in) |
| `scene_ember_4.png` | 256 x 256 | 0.5, 0.5 | normal | the four heat levels the code uses now (= x2, x8, x32, x256 states with the bloom baked in) |
| `scene_ember_glow_x128.png` | 256 x 256 | 0.5, 0.5 | add | additive bloom pass for the matching ember state: draw over the slab (and over the symbol at low alpha); pulse its alpha |
| `scene_ember_glow_x16.png` | 256 x 256 | 0.5, 0.5 | add | additive bloom pass for the matching ember state: draw over the slab (and over the symbol at low alpha); pulse its alpha |
| `scene_ember_glow_x2.png` | 256 x 256 | 0.5, 0.5 | add | additive bloom pass for the matching ember state: draw over the slab (and over the symbol at low alpha); pulse its alpha |
| `scene_ember_glow_x256.png` | 256 x 256 | 0.5, 0.5 | add | additive bloom pass for the matching ember state: draw over the slab (and over the symbol at low alpha); pulse its alpha |
| `scene_ember_glow_x32.png` | 256 x 256 | 0.5, 0.5 | add | additive bloom pass for the matching ember state: draw over the slab (and over the symbol at low alpha); pulse its alpha |
| `scene_ember_glow_x4.png` | 256 x 256 | 0.5, 0.5 | add | additive bloom pass for the matching ember state: draw over the slab (and over the symbol at low alpha); pulse its alpha |
| `scene_ember_glow_x64.png` | 256 x 256 | 0.5, 0.5 | add | additive bloom pass for the matching ember state: draw over the slab (and over the symbol at low alpha); pulse its alpha |
| `scene_ember_glow_x8.png` | 256 x 256 | 0.5, 0.5 | add | additive bloom pass for the matching ember state: draw over the slab (and over the symbol at low alpha); pulse its alpha |
| `scene_ember_plate.png` | 128 x 64 | 0.5, 0.5 | normal | forged plate behind the multiplier number |
| `scene_ember_x128.png` | 256 x 256 | 0.5, 0.5 | normal | ember slab, one state per multiplier value (x2 .. x256); replaces the slab of its cell; 200 px = one cell |
| `scene_ember_x16.png` | 256 x 256 | 0.5, 0.5 | normal | ember slab, one state per multiplier value (x2 .. x256); replaces the slab of its cell; 200 px = one cell |
| `scene_ember_x2.png` | 256 x 256 | 0.5, 0.5 | normal | ember slab, one state per multiplier value (x2 .. x256); replaces the slab of its cell; 200 px = one cell |
| `scene_ember_x256.png` | 256 x 256 | 0.5, 0.5 | normal | ember slab, one state per multiplier value (x2 .. x256); replaces the slab of its cell; 200 px = one cell |
| `scene_ember_x32.png` | 256 x 256 | 0.5, 0.5 | normal | ember slab, one state per multiplier value (x2 .. x256); replaces the slab of its cell; 200 px = one cell |
| `scene_ember_x4.png` | 256 x 256 | 0.5, 0.5 | normal | ember slab, one state per multiplier value (x2 .. x256); replaces the slab of its cell; 200 px = one cell |
| `scene_ember_x64.png` | 256 x 256 | 0.5, 0.5 | normal | ember slab, one state per multiplier value (x2 .. x256); replaces the slab of its cell; 200 px = one cell |
| `scene_ember_x8.png` | 256 x 256 | 0.5, 0.5 | normal | ember slab, one state per multiplier value (x2 .. x256); replaces the slab of its cell; 200 px = one cell |
| `scene_slab_0.png` | 256 x 256 | 0.5, 0.5 | normal | cold charcoal slab variants (the bed sprite already has them baked in); for drop-in / crack animations |
| `scene_slab_1.png` | 256 x 256 | 0.5, 0.5 | normal | cold charcoal slab variants (the bed sprite already has them baked in); for drop-in / crack animations |
| `scene_slab_2.png` | 256 x 256 | 0.5, 0.5 | normal | cold charcoal slab variants (the bed sprite already has them baked in); for drop-in / crack animations |
| `scene_slab_3.png` | 256 x 256 | 0.5, 0.5 | normal | cold charcoal slab variants (the bed sprite already has them baked in); for drop-in / crack animations |

Ember escalation: x2 dull red veins at the rim, x4 orange cracks, x8 cracks reach in, x16 plates start to glow, x32 mostly lit,
x64 yellow, x128 yellow-white, x256 white-hot. Suggested step animation: crossfade to the next state over 180 ms while the glow
pass flashes to alpha 1.6 and settles at 0.7-1.0 (slow +-10% pulse, faster for higher states); spawn `fx_debris_*`, `fx_spark`.

## Atlas `fx.json` + `fx.webp` (1792 x 1976)
ADD frames carry colour in RGB and intensity in alpha (no dark halos).
| Frame | Size | Anchor | Blend | Use |
|---|---|---|---|---|
| `fx_ash.png` | 32 x 32 | 0.5, 0.5 | normal | ash flake variants: ambient drift, slow tumble |
| `fx_ash_1.png` | 32 x 32 | 0.5, 0.5 | normal | ash flake variants: ambient drift, slow tumble |
| `fx_ash_2.png` | 32 x 32 | 0.5, 0.5 | normal | ash flake variants: ambient drift, slow tumble |
| `fx_ash_3.png` | 32 x 32 | 0.5, 0.5 | normal | ash flake variants: ambient drift, slow tumble |
| `fx_bigwin_rays.png` | 512 x 512 | 0.5, 0.5 | add | big-win ray burst: two copies counter-rotating behind the tier title |
| `fx_burst_00.png` | 256 x 256 | 0.5, 0.5 | add | burn-away burst, 12 frames, 30 fps, one shot; 200 px = one cell |
| `fx_burst_01.png` | 256 x 256 | 0.5, 0.5 | add | burn-away burst, 12 frames, 30 fps, one shot; 200 px = one cell |
| `fx_burst_02.png` | 256 x 256 | 0.5, 0.5 | add | burn-away burst, 12 frames, 30 fps, one shot; 200 px = one cell |
| `fx_burst_03.png` | 256 x 256 | 0.5, 0.5 | add | burn-away burst, 12 frames, 30 fps, one shot; 200 px = one cell |
| `fx_burst_04.png` | 256 x 256 | 0.5, 0.5 | add | burn-away burst, 12 frames, 30 fps, one shot; 200 px = one cell |
| `fx_burst_05.png` | 256 x 256 | 0.5, 0.5 | add | burn-away burst, 12 frames, 30 fps, one shot; 200 px = one cell |
| `fx_burst_06.png` | 256 x 256 | 0.5, 0.5 | add | burn-away burst, 12 frames, 30 fps, one shot; 200 px = one cell |
| `fx_burst_07.png` | 256 x 256 | 0.5, 0.5 | add | burn-away burst, 12 frames, 30 fps, one shot; 200 px = one cell |
| `fx_burst_08.png` | 256 x 256 | 0.5, 0.5 | add | burn-away burst, 12 frames, 30 fps, one shot; 200 px = one cell |
| `fx_burst_09.png` | 256 x 256 | 0.5, 0.5 | add | burn-away burst, 12 frames, 30 fps, one shot; 200 px = one cell |
| `fx_burst_10.png` | 256 x 256 | 0.5, 0.5 | add | burn-away burst, 12 frames, 30 fps, one shot; 200 px = one cell |
| `fx_burst_11.png` | 256 x 256 | 0.5, 0.5 | add | burn-away burst, 12 frames, 30 fps, one shot; 200 px = one cell |
| `fx_debris_0.png` | 48 x 48 | 0.5, 0.5 | normal | charcoal chips thrown when a slab cracks / a symbol burns away (0-2 have glowing edges) |
| `fx_debris_1.png` | 48 x 48 | 0.5, 0.5 | normal | charcoal chips thrown when a slab cracks / a symbol burns away (0-2 have glowing edges) |
| `fx_debris_2.png` | 48 x 48 | 0.5, 0.5 | normal | charcoal chips thrown when a slab cracks / a symbol burns away (0-2 have glowing edges) |
| `fx_debris_3.png` | 48 x 48 | 0.5, 0.5 | normal | charcoal chips thrown when a slab cracks / a symbol burns away (0-2 have glowing edges) |
| `fx_ember_dot.png` | 32 x 32 | 0.5, 0.5 | add | rising ember mote |
| `fx_flame_00.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_01.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_02.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_03.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_04.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_05.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_06.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_07.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_08.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_09.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_10.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_11.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_12.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_13.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_14.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_15.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_16.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_17.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_18.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_19.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_20.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_21.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_22.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_flame_23.png` | 128 x 192 | 0.5, 0.9 | add | looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine) |
| `fx_fog.png` | 256 x 256 | 0.5, 0.5 | normal or add | haze tile, tiles both ways (edge pixels extruded): scroll two layers, alpha 0.1-0.25, tint to the scene |
| `fx_glow.png` | 256 x 256 | 0.5, 0.5 | add | soft round glow, white: tint it |
| `fx_heat_column.png` | 256 x 1024 | 0.5, 1.0 | add | anticipation column light: 200 px core = one cell, 1000 px = five rows |
| `fx_ray.png` | 512 x 128 | 0.0, 0.5 | add | moonlight shaft, source at the left end: rotate ~60 deg, alpha 0.15-0.4, breathe slowly |
| `fx_ring.png` | 256 x 256 | 0.5, 0.5 | add | shock ring: scale 0.2 -> 2.5 while fading, ~350 ms |
| `fx_smoke.png` | 256 x 256 | 0.5, 0.5 | normal | smoke puff variants: scale up 1 -> 1.8 and fade over ~900 ms |
| `fx_smoke_1.png` | 160 x 160 | 0.5, 0.5 | normal | smoke puff variants: scale up 1 -> 1.8 and fade over ~900 ms |
| `fx_smoke_2.png` | 160 x 160 | 0.5, 0.5 | normal | smoke puff variants: scale up 1 -> 1.8 and fade over ~900 ms |
| `fx_spark.png` | 64 x 64 | 0.5, 0.5 | add | spark with a tail along -x: rotate to its velocity |
| `fx_white.png` | 8 x 8 | 0.5, 0.5 | normal | solid white: tint and stretch for washes |
| `fx_wipe_00.png` | 256 x 192 | 0.5, 0.5 | normal | fire-wipe edge, 8 frames looping at 16 fps, tiles horizontally; rows below 90% are solid #FFEDB3: fill beneath with fx_white tinted the same, then fade to the new scene |
| `fx_wipe_01.png` | 256 x 192 | 0.5, 0.5 | normal | fire-wipe edge, 8 frames looping at 16 fps, tiles horizontally; rows below 90% are solid #FFEDB3: fill beneath with fx_white tinted the same, then fade to the new scene |
| `fx_wipe_02.png` | 256 x 192 | 0.5, 0.5 | normal | fire-wipe edge, 8 frames looping at 16 fps, tiles horizontally; rows below 90% are solid #FFEDB3: fill beneath with fx_white tinted the same, then fade to the new scene |
| `fx_wipe_03.png` | 256 x 192 | 0.5, 0.5 | normal | fire-wipe edge, 8 frames looping at 16 fps, tiles horizontally; rows below 90% are solid #FFEDB3: fill beneath with fx_white tinted the same, then fade to the new scene |
| `fx_wipe_04.png` | 256 x 192 | 0.5, 0.5 | normal | fire-wipe edge, 8 frames looping at 16 fps, tiles horizontally; rows below 90% are solid #FFEDB3: fill beneath with fx_white tinted the same, then fade to the new scene |
| `fx_wipe_05.png` | 256 x 192 | 0.5, 0.5 | normal | fire-wipe edge, 8 frames looping at 16 fps, tiles horizontally; rows below 90% are solid #FFEDB3: fill beneath with fx_white tinted the same, then fade to the new scene |
| `fx_wipe_06.png` | 256 x 192 | 0.5, 0.5 | normal | fire-wipe edge, 8 frames looping at 16 fps, tiles horizontally; rows below 90% are solid #FFEDB3: fill beneath with fx_white tinted the same, then fade to the new scene |
| `fx_wipe_07.png` | 256 x 192 | 0.5, 0.5 | normal | fire-wipe edge, 8 frames looping at 16 fps, tiles horizontally; rows below 90% are solid #FFEDB3: fill beneath with fx_white tinted the same, then fade to the new scene |

## Deviations from ASSETS.md
- `fx_flame`: 24 frames (`fx_flame_00..23`), authored for 24 fps, instead of 16 at 20 fps. Frames 00..15 alone do NOT loop: play all 24.
- Extra frames (not in ASSETS.md): `scene_slab_0..3`, `scene_ember_x2..x256`, `scene_ember_glow_x2..x256`, `scene_cell_win`,
  `fx_ash_1..3`, `fx_smoke_1..2`, `fx_debris_0..3`, `fx_bigwin_rays`, `fx_fog`, `fx_wipe_00..07`.
- Extra files: `loading_bg.webp`, `loading_bg_portrait.webp`, `loading_icon.webp`.
- `scene_ember_1..4` are the x2, x8, x32, x256 states with their bloom baked in (same names and sizes as listed).
- Everything else has the listed names, sizes and anchors. Frames are trimmed in the atlas (`sourceSize` = the listed size).

## Known weaknesses
- The slab / ember frames come from the full-resolution slab render made with an earlier setting of the ember material in `board.py`
  (the current file has a later tuning that was only previewed at low resolution); a re-render will differ slightly in the hot states.
- Tall backgrounds are a 1.6 x enlargement of the square render (wide ones 1.33 x): a dedicated 9:16 render would be sharper.
- Feature background: regrade, not a relit render (see above).
