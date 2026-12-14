# Hearth theme: every asset the code expects

Written by `scripts/hearth-placeholders.py` (edit the tables there, then run it with `--docs`). The code loads exactly these files and
frame names (`src/themes/hearth/assets.ts`); drop real art over the placeholders, same names, and it shows up on the next build
(or at once under `node scripts/dev-demo.mjs`, which watches `themes/hearth/static`).

- All files live under `web/apps/crown-of-cinders/themes/hearth/static/assets/`.
- Atlases: Pixi / TexturePacker JSON-hash (like `static/assets/sprites/game.json`), one WebP page of at most 2048 x 2048 beside the JSON,
  `meta.image` naming it. Frame names are global across atlases, hence the prefixes `sym_ scene_ fx_ bg_ ui_ type_`.
  An atlas may hold MORE frames than listed (extra states, more animation frames): the motion workers pick them up by name.
  Trimmed frames are fine if `spriteSourceSize`/`sourceSize` are right; the sizes below are the untrimmed source sizes.
- Scale: one board cell is 100 units; art is authored at 2 px per unit (a cell = 200 px). The board is 600 x 500 units.
- Anchors are applied by the code (the atlas `anchor` field is optional); the column says where the registration point is.
- ADDITIVE frames are drawn with blend mode add: author them on black-to-transparent, no dark halos.
- Lighting for every object: key light top-left, warm rim from below. Fire is the only saturated colour of the world.

## Atlas `sprites/symbols.json` + `sprites/symbols.webp` (asset key `symbols`, owner: symbols art)

| Frame | Size px | Anchor | Use |
|---|---|---|---|
| `sym_H1.png` | 256 x 256 | 0.5, 0.5 | Crown of Cinders. 200 px = one cell; drawn 1.28 cells wide, centred on the cell |
| `sym_H2.png` | 256 x 256 | 0.5, 0.5 | King's Sword. 200 px = one cell; drawn 1.28 cells wide, centred on the cell |
| `sym_H3.png` | 256 x 256 | 0.5, 0.5 | Chalice of Coals. 200 px = one cell; drawn 1.28 cells wide, centred on the cell |
| `sym_H4.png` | 256 x 256 | 0.5, 0.5 | Signet Ring. 200 px = one cell; drawn 1.28 cells wide, centred on the cell |
| `sym_L1.png` | 256 x 256 | 0.5, 0.5 | Ruby badge, round. 200 px = one cell; drawn 1.28 cells wide, centred on the cell |
| `sym_L2.png` | 256 x 256 | 0.5, 0.5 | Amber badge, hexagon. 200 px = one cell; drawn 1.28 cells wide, centred on the cell |
| `sym_L3.png` | 256 x 256 | 0.5, 0.5 | Emerald badge, diamond. 200 px = one cell; drawn 1.28 cells wide, centred on the cell |
| `sym_L4.png` | 256 x 256 | 0.5, 0.5 | Sapphire badge, kite shield. 200 px = one cell; drawn 1.28 cells wide, centred on the cell |
| `sym_L5.png` | 256 x 256 | 0.5, 0.5 | Amethyst badge, teardrop. 200 px = one cell; drawn 1.28 cells wide, centred on the cell |
| `sym_W.png` | 256 x 256 | 0.5, 0.5 | Wild: molten-gold seal reading WILD. 200 px = one cell; drawn 1.28 cells wide, centred on the cell |
| `sym_S.png` | 256 x 256 | 0.5, 0.5 | Scatter: burning brazier (BONUS). 200 px = one cell; drawn 1.28 cells wide, centred on the cell |
| `sym_P.png` | 256 x 256 | 0.5, 0.5 | Phoenix emblem. 200 px = one cell; drawn 1.28 cells wide, centred on the cell |

## Atlas `sprites/scene.json` + `sprites/scene.webp` (asset key `scene`, owner: scene art)

| Frame | Size px | Anchor | Use |
|---|---|---|---|
| `scene_ember_1.png` | 256 x 256 | 0.5, 0.5 | ember slab, heat level 1 of 4 (x2-x4): the cold slab of the bed cracked and glowing; replaces the slab of its cell; 200 px = one cell, glow may spill to the 256 px edge |
| `scene_ember_2.png` | 256 x 256 | 0.5, 0.5 | ember slab, heat level 2 of 4 (x5-x9): the cold slab of the bed cracked and glowing; replaces the slab of its cell; 200 px = one cell, glow may spill to the 256 px edge |
| `scene_ember_3.png` | 256 x 256 | 0.5, 0.5 | ember slab, heat level 3 of 4 (x10-x49): the cold slab of the bed cracked and glowing; replaces the slab of its cell; 200 px = one cell, glow may spill to the 256 px edge |
| `scene_ember_4.png` | 256 x 256 | 0.5, 0.5 | ember slab, heat level 4 of 4 (x50-x256): the cold slab of the bed cracked and glowing; replaces the slab of its cell; 200 px = one cell, glow may spill to the 256 px edge |
| `scene_ember_plate.png` | 128 x 64 | 0.5, 0.5 | small forged plate behind the multiplier number at the lower edge of an ember cell (live text on top) |

## Atlas `sprites/fx.json` + `sprites/fx.webp` (asset key `fx`, owner: scene art)

| Frame | Size px | Anchor | Use |
|---|---|---|---|
| `fx_white.png` | 8 x 8 | 0.5, 0.5 | solid white, tinted and stretched for washes and wipes |
| `fx_glow.png` | 256 x 256 | 0.5, 0.5 | soft round glow, drawn ADDITIVE and tinted; white-to-transparent falloff |
| `fx_ring.png` | 256 x 256 | 0.5, 0.5 | shock ring, ADDITIVE |
| `fx_spark.png` | 64 x 64 | 0.5, 0.5 | one spark, ADDITIVE |
| `fx_ash.png` | 32 x 32 | 0.5, 0.5 | one ash flake (ambient drift, normal blend) |
| `fx_ember_dot.png` | 32 x 32 | 0.5, 0.5 | one rising ember mote, ADDITIVE |
| `fx_smoke.png` | 256 x 256 | 0.5, 0.5 | smoke puff, normal blend |
| `fx_ray.png` | 512 x 128 | 0.0, 0.5 | moonlight shaft, ADDITIVE, anchored at its source end |
| `fx_heat_column.png` | 256 x 1024 | 0.5, 1.0 | column of heat over one reel while it is anticipated, ADDITIVE; 200 px = one cell wide, 1000 px = five rows, anchored at the bottom |
| `fx_flame_00.png .. fx_flame_15.png` | 128 x 192 | 0.5, 0.9 | flame loop, 16 frames at 20 fps, ADDITIVE, anchored at its base |
| `fx_burst_00.png .. fx_burst_11.png` | 256 x 256 | 0.5, 0.5 | burn-away burst when a symbol leaves, 12 frames at 30 fps, ADDITIVE; 200 px = one cell |

## Atlas `sprites/ui.json` + `sprites/ui.webp` (asset key `ui`, owner: lettering+ui art)

| Frame | Size px | Anchor | Use |
|---|---|---|---|
| `ui_panel.png` | 512 x 256 | 0.5, 0.5 | forged plaque behind the free-spin counter and the tumble-win readout (live text on top) |
| `ui_panel_wide.png` | 1024 x 640 | 0.5, 0.5 | large plaque behind the free-spins intro, retrigger and outro pages |
| `ui_toggle_off.png` | 552 x 392 | 0.5, 0.5 | Ember Spins switch, full size (desktop), off; title, text and price are live text on top |
| `ui_toggle_on.png` | 552 x 392 | 0.5, 0.5 | same, lit |
| `ui_toggle_small_off.png` | 460 x 140 | 0.5, 0.5 | Ember Spins switch, compact (phones, tablet), off |
| `ui_toggle_small_on.png` | 460 x 140 | 0.5, 0.5 | same, lit |
| `ui_load_track.png` | 900 x 64 | 0.5, 0.5 | loading bar, empty channel |
| `ui_load_fill.png` | 900 x 64 | 0.5, 0.5 | loading bar, full; revealed left to right by a mask |

## Atlas `sprites/type.json` + `sprites/type.webp` (asset key `type`, owner: lettering+ui art)

| Frame | Size px | Anchor | Use |
|---|---|---|---|
| `type_tier_smoulder.png` | 1000 x 250 | 0.5, 0.5 | win tier title "SMOULDER" in forged lettering |
| `type_tier_blaze.png` | 1000 x 250 | 0.5, 0.5 | win tier title "BLAZE" in forged lettering |
| `type_tier_inferno.png` | 1000 x 250 | 0.5, 0.5 | win tier title "INFERNO" in forged lettering |
| `type_tier_rebirth.png` | 1000 x 250 | 0.5, 0.5 | win tier title "REBIRTH" in forged lettering |
| `type_tier_max.png` | 1000 x 250 | 0.5, 0.5 | win tier title "MAX WIN" in forged lettering |
| `type_free_spins.png` | 1000 x 250 | 0.5, 0.5 | title on the intro page and the counter |
| `type_total_win.png` | 1000 x 250 | 0.5, 0.5 | title on the outro page |
| `type_feature_rebirth.png` | 1000 x 250 | 0.5, 0.5 | feature name "REBIRTH SPINS" |
| `type_feature_inferno.png` | 1000 x 250 | 0.5, 0.5 | feature name "INFERNO SPINS" |
| `type_feature_phoenix.png` | 1000 x 250 | 0.5, 0.5 | feature name "PHOENIX RISING" |
| `type_num_0.png` | 96 x 128 | 0.5, 0.5 | forged numeral, fixed width 96 px so count-ups do not jitter |
| `type_num_1.png` | 96 x 128 | 0.5, 0.5 | forged numeral, fixed width 96 px so count-ups do not jitter |
| `type_num_2.png` | 96 x 128 | 0.5, 0.5 | forged numeral, fixed width 96 px so count-ups do not jitter |
| `type_num_3.png` | 96 x 128 | 0.5, 0.5 | forged numeral, fixed width 96 px so count-ups do not jitter |
| `type_num_4.png` | 96 x 128 | 0.5, 0.5 | forged numeral, fixed width 96 px so count-ups do not jitter |
| `type_num_5.png` | 96 x 128 | 0.5, 0.5 | forged numeral, fixed width 96 px so count-ups do not jitter |
| `type_num_6.png` | 96 x 128 | 0.5, 0.5 | forged numeral, fixed width 96 px so count-ups do not jitter |
| `type_num_7.png` | 96 x 128 | 0.5, 0.5 | forged numeral, fixed width 96 px so count-ups do not jitter |
| `type_num_8.png` | 96 x 128 | 0.5, 0.5 | forged numeral, fixed width 96 px so count-ups do not jitter |
| `type_num_9.png` | 96 x 128 | 0.5, 0.5 | forged numeral, fixed width 96 px so count-ups do not jitter |
| `type_num_x.png` | 96 x 128 | 0.5, 0.5 | forged numeral, fixed width 96 px so count-ups do not jitter |
| `type_num_plus.png` | 96 x 128 | 0.5, 0.5 | forged numeral, fixed width 96 px so count-ups do not jitter |
| `type_num_comma.png` | 96 x 128 | 0.5, 0.5 | forged numeral, fixed width 96 px so count-ups do not jitter |
| `type_num_dot.png` | 96 x 128 | 0.5, 0.5 | forged numeral, fixed width 96 px so count-ups do not jitter |

## Single images

| File | Size px | Asset key | Owner | Use |
|---|---|---|---|---|
| `sprites/bg_base.webp` | 2048 x 1152 | `bgBase` | scene art | base game background for desktop / landscape / tablet. Cover-fitted; the hearth mouth (where the board sits) is at 50% across, 47% down. Keep the middle dark and low in detail. |
| `sprites/bg_base_portrait.webp` | 1152 x 2048 | `bgBasePortrait` | scene art | base game background for upright phones; hearth mouth at 50% across, 42% down |
| `sprites/bg_feature.webp` | 2048 x 1152 | `bgFeature` | scene art | free spins background, same camera as bg_base, relit orange-red |
| `sprites/bg_feature_portrait.webp` | 1152 x 2048 | `bgFeaturePortrait` | scene art | free spins background for upright phones |
| `sprites/scene_bed.webp` | 1520 x 1320 | `sceneBed` | scene art | the hearth bed: NO frame; 6 x 5 charcoal slabs set in the hearth. 2 px per unit: the 600 x 500 u board is the central 1200 x 1000 px, each slab 200 x 200 px, 160 px of surround on every side that fades to transparent. Anchor centre. |
| `sprites/scene_bed_feature.webp` | 1520 x 1320 | `sceneBedFeature` | scene art | same registration, relit for free spins (crossfaded over scene_bed) |
| `sprites/logo.webp` | 1024 x 640 | `logo` | lettering+ui art | stacked logo lockup: loading page, portrait and tablet header. Transparent background. |
| `sprites/logo_wide.webp` | 1600 x 400 | `logoWide` | lettering+ui art | one-line logo lockup: desktop and landscape side area |
| `symbols/H1.webp` | 256 x 256 | (HTML pay table) | symbols art | Crown of Cinders: picture for the HTML pay table (same art as sym_H1.png) |
| `symbols/H2.webp` | 256 x 256 | (HTML pay table) | symbols art | King's Sword: picture for the HTML pay table (same art as sym_H2.png) |
| `symbols/H3.webp` | 256 x 256 | (HTML pay table) | symbols art | Chalice of Coals: picture for the HTML pay table (same art as sym_H3.png) |
| `symbols/H4.webp` | 256 x 256 | (HTML pay table) | symbols art | Signet Ring: picture for the HTML pay table (same art as sym_H4.png) |
| `symbols/L1.webp` | 256 x 256 | (HTML pay table) | symbols art | Ruby badge, round: picture for the HTML pay table (same art as sym_L1.png) |
| `symbols/L2.webp` | 256 x 256 | (HTML pay table) | symbols art | Amber badge, hexagon: picture for the HTML pay table (same art as sym_L2.png) |
| `symbols/L3.webp` | 256 x 256 | (HTML pay table) | symbols art | Emerald badge, diamond: picture for the HTML pay table (same art as sym_L3.png) |
| `symbols/L4.webp` | 256 x 256 | (HTML pay table) | symbols art | Sapphire badge, kite shield: picture for the HTML pay table (same art as sym_L4.png) |
| `symbols/L5.webp` | 256 x 256 | (HTML pay table) | symbols art | Amethyst badge, teardrop: picture for the HTML pay table (same art as sym_L5.png) |
| `symbols/W.webp` | 256 x 256 | (HTML pay table) | symbols art | Wild: molten-gold seal reading WILD: picture for the HTML pay table (same art as sym_W.png) |
| `symbols/S.webp` | 256 x 256 | (HTML pay table) | symbols art | Scatter: burning brazier (BONUS): picture for the HTML pay table (same art as sym_S.png) |
| `symbols/P.webp` | 256 x 256 | (HTML pay table) | symbols art | Phoenix emblem: picture for the HTML pay table (same art as sym_P.png) |

Kept from the first theme and shared by all themes (do not redraw): `sprites/studio_logo.webp`, `sprites/studio_banner.webp`, `sprites/studio_lockup.webp` (1000x Games marks).

## Still showing the FIRST theme's file (no hearth file yet: must be replaced before release)

| File | Owner | Use |
|---|---|---|
| `ui/buy_ember.webp` | lettering+ui art | picture of the Ember Spins card on the buy page |
| `ui/buy_freespins.webp` | lettering+ui art | picture of the Rebirth Spins card |
| `ui/buy_inferno.webp` | lettering+ui art | picture of the Inferno Spins card |
| `ui/buy_phoenix.webp` | lettering+ui art | picture of the Phoenix Rising card |
| `../favicon.png` | lettering+ui art | browser tab icon |

## Fonts (owner: lettering+ui art)

Loaded by family name, so the files can be swapped without a code change. Ship the OFL licence text beside each.

| File | Notes |
|---|---|
| `fonts/hearth-display.woff2` | family 'Hearth Display': the OFL display face (titles, numbers drawn on the canvas). PLACEHOLDER = Cinzel, must be replaced. |
| `fonts/hearth-text.woff2` | family 'Hearth Text': the OFL text face (small UI text). PLACEHOLDER = Inter, must be replaced. |

The HTML pages (menus, buy page, rules) still name Inter / Cinzel in `web/packages/components-ui-html`; the bet bar worker moves them to these two families.

## Audio (owner: audio)

Two Howler sprites, each `{ "src": ["./assets/audio/<name>.ogg", ".m4a", ".mp3"], "sprite": { cue: [offsetMs, durationMs, loop?] }, "config": { cue: { "volume": 0..1 } } }`.
The placeholders point both at the first theme's `sounds.*` with the new cue names; a cue that is missing from the sprite is silently skipped,
so cues can arrive one by one. Names are the union in `src/themes/hearth/audio/names.ts`; who plays what is `audio/map.ts`.

| File | Cues |
|---|---|
| `audio/music.json` | `bgm_main`, `bgm_feature`, `bgm_bigwin`; later, optional: `bgm_intro`, `bgm_feature_intro`, `bgm_feature_outro`, `amb_hall` |
| `audio/sfx.json` | `sfx_spin_start_1`, `sfx_spin_start_2`, `sfx_reel_land_1`, `sfx_reel_land_2`, `sfx_reel_land_3`, `sfx_reel_land_4`, `sfx_reel_land_5`, `sfx_reel_land_6`, `sfx_reel_land_fast`, `sfx_scatter_land_1`, `sfx_scatter_land_2`, `sfx_scatter_land_3`, `sfx_scatter_land_4`, `sfx_wild_land_1`, `sfx_wild_land_2`, `sfx_anticipation`, `sfx_anticipation_resolve`, `sfx_anticipation_miss`, `sfx_win_1`, `sfx_win_2`, `sfx_win_3`, `sfx_win_4`, `sfx_tumble_burn_1`, `sfx_tumble_burn_2`, `sfx_tumble_burn_3`, `sfx_tumble_burn_4`, `sfx_tumble_drop_1`, `sfx_tumble_drop_2`, `sfx_tumble_drop_3`, `sfx_ember_step_1`, `sfx_ember_step_2`, `sfx_ember_step_3`, `sfx_ember_step_4`, `sfx_ember_step_5`, `sfx_ember_step_6`, `sfx_ember_step_7`, `sfx_ember_step_8`, `sfx_ember_collect`, `sfx_phoenix`, `sfx_countup`, `sfx_countup_end`, `sfx_bigwin_start`, `sfx_bigwin_tier_2`, `sfx_bigwin_tier_3`, `sfx_bigwin_tier_4`, `sfx_max_win`, `sfx_trigger`, `sfx_retrigger`, `sfx_transition_in`, `sfx_transition_out`, `sfx_spins_counter`, `sfx_total_win`, `sfx_bonus_buy_open`, `sfx_bonus_buy_confirm`, `sfx_btn_1`, `sfx_btn_2`, `sfx_bet_up`, `sfx_bet_down`, `sfx_menu_open`, `sfx_menu_close`, `sfx_autoplay_start`, `sfx_autoplay_stop`, `sfx_error` |

When the real sprites are in, add `assets/audio/sounds.json|ogg|m4a|mp3` to `remove` in `themes/hearth/theme.json` (the first theme's audio, only needed by the placeholders).
