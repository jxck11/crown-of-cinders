#!/usr/bin/env python3
"""Placeholder art and sound for the `hearth` theme, behind the SAME file names and frame names the
real assets will use (the list is published in src/themes/hearth/ASSETS.md, which this script writes).

  python3 scripts/hearth-placeholders.py            write placeholders + ASSETS.md
  python3 scripts/hearth-placeholders.py --docs     only rewrite ASSETS.md

SAFE TO RE-RUN: a file is only written when it is missing or is still the placeholder this script
wrote last time (its hash is kept in themes/hearth/.placeholders.json). Real art is never
overwritten. Every placeholder is a flat labelled slab: nothing here is meant to ship.
"""
import hashlib, json, os, shutil, sys
from PIL import Image, ImageDraw, ImageFont

APP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = os.path.join(APP, 'themes', 'hearth', 'static')
BASE = os.path.join(APP, 'static')
DOC = os.path.join(APP, 'src', 'themes', 'hearth', 'ASSETS.md')
MANIFEST = os.path.join(APP, 'themes', 'hearth', '.placeholders.json')
DOCS_ONLY = '--docs' in sys.argv

COLD, COLD2, ASH, FIRE, GOLD, HOT, WHITE = (58, 70, 86), (36, 44, 56), (24, 26, 32), (232, 96, 28), (240, 180, 60), (255, 224, 150), (255, 255, 255)
SYMBOLS = {
    'H1': ('Crown of Cinders', (214, 150, 50)), 'H2': ("King's Sword", (190, 196, 210)), 'H3': ('Chalice of Coals', (200, 110, 50)),
    'H4': ('Signet Ring', (190, 150, 90)), 'L1': ('Ruby badge, round', (190, 40, 60)), 'L2': ('Amber badge, hexagon', (220, 150, 30)),
    'L3': ('Emerald badge, diamond', (40, 150, 90)), 'L4': ('Sapphire badge, kite shield', (50, 100, 200)),
    'L5': ('Amethyst badge, teardrop', (140, 80, 190)), 'W': ('Wild: molten-gold seal reading WILD', (250, 200, 80)),
    'S': ('Scatter: burning brazier (BONUS)', (240, 110, 30)), 'P': ('Phoenix emblem', (255, 235, 180)),
}

# name, w, h, colour, label, anchor, use. Sizes are in art pixels; "u" in the notes is a board unit
# (one cell is 100 u; the board is 600 x 500 u). All art is drawn at 2 px per unit unless noted.
def sym_frames():
    return [(f'sym_{k}.png', 256, 256, v[1], k, (0.5, 0.5), f'{v[0]}. 200 px = one cell; drawn 1.28 cells wide, centred on the cell') for k, v in SYMBOLS.items()]

ATLASES = {
    'symbols': dict(owner='symbols art', frames=sym_frames()),
    'scene': dict(owner='scene art', frames=[
        *[(f'scene_ember_{n}.png', 256, 256, (90 + n * 40, 40 + n * 22, 20), f'EMBER {n}', (0.5, 0.5),
           f'ember slab, heat level {n} of 4 ({["x2-x4", "x5-x9", "x10-x49", "x50-x256"][n - 1]}): the cold slab of the bed cracked and glowing; replaces the slab of its cell; 200 px = one cell, glow may spill to the 256 px edge') for n in (1, 2, 3, 4)],
        ('scene_ember_plate.png', 128, 64, (30, 20, 16), 'x00', (0.5, 0.5), 'small forged plate behind the multiplier number at the lower edge of an ember cell (live text on top)'),
    ]),
    'fx': dict(owner='scene art', frames=[
        ('fx_white.png', 8, 8, WHITE, '', (0.5, 0.5), 'solid white, tinted and stretched for washes and wipes'),
        ('fx_glow.png', 256, 256, FIRE, 'GLOW', (0.5, 0.5), 'soft round glow, drawn ADDITIVE and tinted; white-to-transparent falloff'),
        ('fx_ring.png', 256, 256, GOLD, 'RING', (0.5, 0.5), 'shock ring, ADDITIVE'),
        ('fx_spark.png', 64, 64, HOT, 'SPK', (0.5, 0.5), 'one spark, ADDITIVE'),
        ('fx_ash.png', 32, 32, (150, 156, 168), '', (0.5, 0.5), 'one ash flake (ambient drift, normal blend)'),
        ('fx_ember_dot.png', 32, 32, FIRE, '', (0.5, 0.5), 'one rising ember mote, ADDITIVE'),
        ('fx_smoke.png', 256, 256, (70, 74, 84), 'SMOKE', (0.5, 0.5), 'smoke puff, normal blend'),
        ('fx_ray.png', 512, 128, (150, 170, 210), 'MOON RAY', (0.0, 0.5), 'moonlight shaft, ADDITIVE, anchored at its source end'),
        ('fx_heat_column.png', 256, 1024, FIRE, 'ANTICIPATION', (0.5, 1.0), 'column of heat over one reel while it is anticipated, ADDITIVE; 200 px = one cell wide, 1000 px = five rows, anchored at the bottom'),
        *[(f'fx_flame_{n:02d}.png', 128, 192, (255, 120 + n * 6, 30), f'F{n:02d}', (0.5, 0.9), 'flame loop, 16 frames at 20 fps, ADDITIVE, anchored at its base') for n in range(16)],
        *[(f'fx_burst_{n:02d}.png', 256, 256, (255, 200 - n * 12, 60), f'B{n:02d}', (0.5, 0.5), 'burn-away burst when a symbol leaves, 12 frames at 30 fps, ADDITIVE; 200 px = one cell') for n in range(12)],
    ]),
    'ui': dict(owner='lettering+ui art', frames=[
        ('ui_panel.png', 512, 256, COLD2, 'PANEL', (0.5, 0.5), 'forged plaque behind the free-spin counter and the tumble-win readout (live text on top)'),
        ('ui_panel_wide.png', 1024, 640, COLD2, 'WIDE PANEL', (0.5, 0.5), 'large plaque behind the free-spins intro, retrigger and outro pages'),
        ('ui_toggle_off.png', 552, 392, COLD2, 'EMBER TOGGLE OFF', (0.5, 0.5), 'Ember Spins switch, full size (desktop), off; title, text and price are live text on top'),
        ('ui_toggle_on.png', 552, 392, (120, 52, 20), 'EMBER TOGGLE ON', (0.5, 0.5), 'same, lit'),
        ('ui_toggle_small_off.png', 460, 140, COLD2, 'TOGGLE OFF', (0.5, 0.5), 'Ember Spins switch, compact (phones, tablet), off'),
        ('ui_toggle_small_on.png', 460, 140, (120, 52, 20), 'TOGGLE ON', (0.5, 0.5), 'same, lit'),
        ('ui_load_track.png', 900, 64, ASH, 'LOAD TRACK', (0.5, 0.5), 'loading bar, empty channel'),
        ('ui_load_fill.png', 900, 64, FIRE, 'LOAD FILL', (0.5, 0.5), 'loading bar, full; revealed left to right by a mask'),
    ]),
    'type': dict(owner='lettering+ui art', frames=[
        *[(f'type_tier_{k}.png', 1000, 250, GOLD, t, (0.5, 0.5), f'win tier title "{t}" in forged lettering') for k, t in
          [('smoulder', 'SMOULDER'), ('blaze', 'BLAZE'), ('inferno', 'INFERNO'), ('rebirth', 'REBIRTH'), ('max', 'MAX WIN')]],
        ('type_free_spins.png', 1000, 250, GOLD, 'FREE SPINS', (0.5, 0.5), 'title on the intro page and the counter'),
        ('type_total_win.png', 1000, 250, GOLD, 'TOTAL WIN', (0.5, 0.5), 'title on the outro page'),
        *[(f'type_feature_{k}.png', 1000, 250, FIRE, t, (0.5, 0.5), f'feature name "{t}"') for k, t in
          [('rebirth', 'REBIRTH SPINS'), ('inferno', 'INFERNO SPINS'), ('phoenix', 'PHOENIX RISING')]],
        *[(f'type_num_{k}.png', 96, 128, HOT, t, (0.5, 0.5), 'forged numeral, fixed width 96 px so count-ups do not jitter') for k, t in
          [*[(str(d), str(d)) for d in range(10)], ('x', 'x'), ('plus', '+'), ('comma', ','), ('dot', '.')]],
    ]),
}
# standalone images: (path under assets/, w, h, colour, label, use, owner)
IMAGES = [
    ('sprites/bg_base.webp', 2048, 1152, COLD2, 'BG BASE 16:9: ruined throne hall, night', 'base game background for desktop / landscape / tablet. Cover-fitted; the hearth mouth (where the board sits) is at 50% across, 47% down. Keep the middle dark and low in detail.', 'scene art'),
    ('sprites/bg_base_portrait.webp', 1152, 2048, COLD2, 'BG BASE PORTRAIT', 'base game background for upright phones; hearth mouth at 50% across, 42% down', 'scene art'),
    ('sprites/bg_feature.webp', 2048, 1152, (110, 40, 22), 'BG FEATURE 16:9: hearth roaring', 'free spins background, same camera as bg_base, relit orange-red', 'scene art'),
    ('sprites/bg_feature_portrait.webp', 1152, 2048, (110, 40, 22), 'BG FEATURE PORTRAIT', 'free spins background for upright phones', 'scene art'),
    ('sprites/scene_bed.webp', 1520, 1320, ASH, 'HEARTH BED: 6 x 5 slabs', 'the hearth bed: NO frame; 6 x 5 charcoal slabs set in the hearth. 2 px per unit: the 600 x 500 u board is the central 1200 x 1000 px, each slab 200 x 200 px, 160 px of surround on every side that fades to transparent. Anchor centre.', 'scene art'),
    ('sprites/scene_bed_feature.webp', 1520, 1320, (60, 26, 16), 'HEARTH BED, FEATURE', 'same registration, relit for free spins (crossfaded over scene_bed)', 'scene art'),
    ('sprites/logo.webp', 1024, 640, GOLD, 'LOGO (stacked)', 'stacked logo lockup: loading page, portrait and tablet header. Transparent background.', 'lettering+ui art'),
    ('sprites/logo_wide.webp', 1600, 400, GOLD, 'LOGO (one line)', 'one-line logo lockup: desktop and landscape side area', 'lettering+ui art'),
    *[(f'symbols/{k}.webp', 256, 256, v[1], k, f'{v[0]}: picture for the HTML pay table (same art as sym_{k}.png)', 'symbols art') for k, v in SYMBOLS.items()],
]
# bet mode pictures of the buy page and the browser icon: today the first theme's files show through
INHERITED = [
    ('ui/buy_ember.webp', 'lettering+ui art', 'picture of the Ember Spins card on the buy page'),
    ('ui/buy_freespins.webp', 'lettering+ui art', 'picture of the Rebirth Spins card'),
    ('ui/buy_inferno.webp', 'lettering+ui art', 'picture of the Inferno Spins card'),
    ('ui/buy_phoenix.webp', 'lettering+ui art', 'picture of the Phoenix Rising card'),
    ('../favicon.png', 'lettering+ui art', 'browser tab icon'),
]
FONTS = [
    ('fonts/hearth-display.woff2', 'fonts/Cinzel.woff2', "family 'Hearth Display': the OFL display face (titles, numbers drawn on the canvas). PLACEHOLDER = Cinzel, must be replaced."),
    ('fonts/hearth-text.woff2', 'fonts/Inter.woff2', "family 'Hearth Text': the OFL text face (small UI text). PLACEHOLDER = Inter, must be replaced."),
]
# new cue -> entry of the first theme's sprite that stands in for it
MUSIC = {'bgm_main': 'bgm_main', 'bgm_feature': 'bgm_feature', 'bgm_bigwin': 'bgm_bigwin'}
MUSIC_LATER = ['bgm_intro', 'bgm_feature_intro', 'bgm_feature_outro', 'amb_hall']
def ladder(base, count, old): return {f'{base}_{n}': old for n in range(1, count + 1)}
SFX = {
    **ladder('sfx_spin_start', 2, 'sfx_spin'), **ladder('sfx_reel_land', 6, 'sfx_reel_stop'), 'sfx_reel_land_fast': 'sfx_reel_stop',
    **ladder('sfx_scatter_land', 4, 'sfx_scatter_land'), **ladder('sfx_wild_land', 2, 'sfx_wild_land'),
    'sfx_anticipation': 'sfx_anticipation', 'sfx_anticipation_resolve': 'sfx_scatter_land', 'sfx_anticipation_miss': 'sfx_btn',
    **ladder('sfx_win', 4, 'sfx_win'), **ladder('sfx_tumble_burn', 4, 'sfx_explode'), **ladder('sfx_tumble_drop', 3, 'sfx_reel_stop'),
    **ladder('sfx_ember_step', 8, 'sfx_ember'), 'sfx_ember_collect': 'sfx_ember', 'sfx_phoenix': 'sfx_phoenix',
    'sfx_countup': 'sfx_countup', 'sfx_countup_end': 'sfx_win_end', 'sfx_bigwin_start': 'sfx_bigwin_start',
    'sfx_bigwin_tier_2': 'sfx_bigwin_start', 'sfx_bigwin_tier_3': 'sfx_bigwin_start', 'sfx_bigwin_tier_4': 'sfx_bigwin_start', 'sfx_max_win': 'sfx_bigwin_start',
    'sfx_trigger': 'sfx_trigger', 'sfx_retrigger': 'sfx_retrigger', 'sfx_transition_in': 'sfx_transition', 'sfx_transition_out': 'sfx_transition',
    'sfx_spins_counter': 'sfx_btn', 'sfx_total_win': 'sfx_win_end', 'sfx_bonus_buy_open': 'sfx_btn', 'sfx_bonus_buy_confirm': 'sfx_btn',
    **ladder('sfx_btn', 2, 'sfx_btn'), 'sfx_bet_up': 'sfx_btn', 'sfx_bet_down': 'sfx_btn', 'sfx_menu_open': 'sfx_btn', 'sfx_menu_close': 'sfx_btn',
    'sfx_autoplay_start': 'sfx_btn', 'sfx_autoplay_stop': 'sfx_btn', 'sfx_error': 'sfx_btn',
}

manifest = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {}
written, kept = [], []
def sha(data): return hashlib.sha1(data).hexdigest()
def put(rel, data):
    """write themes/hearth/static/<rel> unless real art is already there"""
    path = os.path.join(OUT, rel)
    if os.path.exists(path) and manifest.get(rel) != sha(open(path, 'rb').read()):
        kept.append(rel)
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data)
    manifest[rel] = sha(data)
    written.append(rel)
    return True

def font(size):
    try: return ImageFont.load_default(size)
    except TypeError: return ImageFont.load_default()
def slab(w, h, colour, label, alpha=255):
    image = Image.new('RGBA', (w, h), (*colour, alpha))
    if min(w, h) < 24: return image
    draw = ImageDraw.Draw(image)
    edge = max(2, min(w, h) // 40)
    draw.rectangle([0, 0, w - 1, h - 1], outline=(0, 0, 0, 255), width=edge)
    dark = sum(colour) < 380
    ink = (235, 235, 235, 255) if dark else (20, 20, 20, 255)
    size = max(10, min(h // 2, int(w * 1.5 / max(3, len(label))) if label else 10))
    if label:
        box = draw.textbbox((0, 0), label, font=font(size))
        draw.text(((w - box[2] - box[0]) / 2, (h - box[3] - box[1]) / 2), label, fill=ink, font=font(size))
    if min(w, h) >= 120:
        draw.text((edge + 4, edge + 2), 'PLACEHOLDER', fill=ink, font=font(max(10, min(w, h) // 16)))
    return image
def bed(colour, label):
    """the hearth bed: transparent surround, a dark bed and the 6 x 5 slabs, for checking registration"""
    image = Image.new('RGBA', (1520, 1320), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle([110, 110, 1410, 1210], 40, fill=(*[c // 2 for c in colour], 255))
    for reel in range(6):
        for row in range(5):
            x, y = 160 + reel * 200, 160 + row * 200
            draw.rectangle([x + 6, y + 6, x + 194, y + 194], fill=(*colour, 255), outline=(0, 0, 0, 255), width=3)
    draw.text((130, 118), 'PLACEHOLDER ' + label, fill=(235, 235, 235, 255), font=font(30))
    return image
def webp(image, lossless=False):
    import io
    buffer = io.BytesIO()
    image.save(buffer, 'WEBP', quality=70, lossless=lossless)
    return buffer.getvalue()

def pack(name, frames):
    """shelf packing, pages up to 2048 wide; TexturePacker JSON-hash like static/assets/sprites/game.json"""
    x = y = shelf = 0
    places = []
    for frame in frames:
        w, h = frame[1], frame[2]
        if x + w > 2048: x, y, shelf = 0, y + shelf + 4, 0
        places.append((frame, x, y))
        x += w + 4
        shelf = max(shelf, h)
    width = max(px + f[1] for f, px, _ in places)
    height = y + shelf
    assert width <= 2048 and height <= 2048, (name, width, height)
    sheet = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    data = {'frames': {}, 'meta': {'image': f'{name}.webp', 'format': 'RGBA8888', 'size': {'w': width, 'h': height}, 'scale': '1', 'placeholder': True}}
    for (fname, w, h, colour, label, anchor, use), px, py in places:
        inset = 40 if fname.startswith('sym_') else 28 if fname.startswith('scene_ember_') and 'plate' not in fname else 0
        sheet.paste(slab(w - 2 * inset, h - 2 * inset, colour, label, 110 if 'ADDITIVE' in use else 255), (px + inset, py + inset))
        data['frames'][fname] = {'frame': {'x': px, 'y': py, 'w': w, 'h': h}, 'rotated': False, 'trimmed': False,
                                 'spriteSourceSize': {'x': 0, 'y': 0, 'w': w, 'h': h}, 'sourceSize': {'w': w, 'h': h}, 'anchor': {'x': anchor[0], 'y': anchor[1]}}
    # the pair is written together or not at all
    jrel, wrel = f'assets/sprites/{name}.json', f'assets/sprites/{name}.webp'
    jpath = os.path.join(OUT, jrel)
    if os.path.exists(jpath) and manifest.get(jrel) != sha(open(jpath, 'rb').read()):
        kept.extend([jrel, wrel])
        return
    path = os.path.join(OUT, wrel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    blob = webp(sheet, lossless=True)
    open(path, 'wb').write(blob); manifest[wrel] = sha(blob); written.append(wrel)
    blob = json.dumps(data, indent=1).encode()
    open(jpath, 'wb').write(blob); manifest[jrel] = sha(blob); written.append(jrel)

def audio():
    old = json.load(open(os.path.join(BASE, 'assets/audio/sounds.json')))
    def sprite(names):
        return {'src': old['src'], 'sprite': {new: old['sprite'][was] for new, was in names.items()},
                'config': {new: old.get('config', {}).get(was, {'volume': 1}) for new, was in names.items()}, 'placeholder': True}
    put('assets/audio/music.json', json.dumps(sprite(MUSIC), indent=1).encode())
    put('assets/audio/sfx.json', json.dumps(sprite(SFX), indent=1).encode())

def docs():
    lines = ['# Hearth theme: every asset the code expects', '',
             'Written by `scripts/hearth-placeholders.py` (edit the tables there, then run it with `--docs`). The code loads exactly these files and',
             'frame names (`src/themes/hearth/assets.ts`); drop real art over the placeholders, same names, and it shows up on the next build',
             '(or at once under `node scripts/dev-demo.mjs`, which watches `themes/hearth/static`).', '',
             '- All files live under `web/apps/crown-of-cinders/themes/hearth/static/assets/`.',
             '- Atlases: Pixi / TexturePacker JSON-hash (like `static/assets/sprites/game.json`), one WebP page of at most 2048 x 2048 beside the JSON,',
             '  `meta.image` naming it. Frame names are global across atlases, hence the prefixes `sym_ scene_ fx_ bg_ ui_ type_`.',
             '  An atlas may hold MORE frames than listed (extra states, more animation frames): the motion workers pick them up by name.',
             '  Trimmed frames are fine if `spriteSourceSize`/`sourceSize` are right; the sizes below are the untrimmed source sizes.',
             '- Scale: one board cell is 100 units; art is authored at 2 px per unit (a cell = 200 px). The board is 600 x 500 units.',
             '- Anchors are applied by the code (the atlas `anchor` field is optional); the column says where the registration point is.',
             '- ADDITIVE frames are drawn with blend mode add: author them on black-to-transparent, no dark halos.',
             '- Lighting for every object: key light top-left, warm rim from below. Fire is the only saturated colour of the world.', '']
    for name, atlas in ATLASES.items():
        lines += [f'## Atlas `sprites/{name}.json` + `sprites/{name}.webp` (asset key `{name}`, owner: {atlas["owner"]})', '',
                  '| Frame | Size px | Anchor | Use |', '|---|---|---|---|']
        seen = set()
        for fname, w, h, _, _, anchor, use in atlas['frames']:
            stem = fname.rsplit('_', 1)[0] if fname[-6:-4].isdigit() and ('flame' in fname or 'burst' in fname) else None
            if stem:
                if stem in seen: continue
                seen.add(stem)
                count = sum(1 for f in atlas['frames'] if f[0].startswith(stem + '_'))
                fname = f'{stem}_00.png .. {stem}_{count - 1:02d}.png'
            lines.append(f'| `{fname}` | {w} x {h} | {anchor[0]}, {anchor[1]} | {use} |')
        lines.append('')
    lines += ['## Single images', '', '| File | Size px | Asset key | Owner | Use |', '|---|---|---|---|---|']
    for rel, w, h, _, _, use, owner in IMAGES:
        key = '(HTML pay table)' if rel.startswith('symbols/') else '`' + ''.join(p if i == 0 else p.title() for i, p in enumerate(os.path.basename(rel)[:-5].split('_'))) + '`'
        lines.append(f'| `{rel}` | {w} x {h} | {key} | {owner} | {use} |')
    lines += ['', 'Kept from the first theme and shared by all themes (do not redraw): `sprites/studio_logo.webp`, `sprites/studio_banner.webp`, `sprites/studio_lockup.webp` (1000x Games marks).', '',
              '## Still showing the FIRST theme\'s file (no hearth file yet: must be replaced before release)', '', '| File | Owner | Use |', '|---|---|---|']
    lines += [f'| `{rel}` | {owner} | {use} |' for rel, owner, use in INHERITED]
    lines += ['', '## Fonts (owner: lettering+ui art)', '', 'Loaded by family name, so the files can be swapped without a code change. Ship the OFL licence text beside each.', '', '| File | Notes |', '|---|---|']
    lines += [f'| `{rel}` | {note} |' for rel, _, note in FONTS]
    lines += ['', 'The HTML pages (menus, buy page, rules) still name Inter / Cinzel in `web/packages/components-ui-html`; the bet bar worker moves them to these two families.', '',
              '## Audio (owner: audio)', '',
              'Two Howler sprites, each `{ "src": ["./assets/audio/<name>.ogg", ".m4a", ".mp3"], "sprite": { cue: [offsetMs, durationMs, loop?] }, "config": { cue: { "volume": 0..1 } } }`.',
              'The placeholders point both at the first theme\'s `sounds.*` with the new cue names; a cue that is missing from the sprite is silently skipped,',
              'so cues can arrive one by one. Names are the union in `src/themes/hearth/audio/names.ts`; who plays what is `audio/map.ts`.', '',
              '| File | Cues |', '|---|---|',
              f'| `audio/music.json` | {", ".join("`%s`" % k for k in MUSIC)}; later, optional: {", ".join("`%s`" % k for k in MUSIC_LATER)} |',
              f'| `audio/sfx.json` | {", ".join("`%s`" % k for k in SFX)} |', '',
              'When the real sprites are in, add `assets/audio/sounds.json|ogg|m4a|mp3` to `remove` in `themes/hearth/theme.json` (the first theme\'s audio, only needed by the placeholders).', '']
    open(DOC, 'w').write('\n'.join(lines))

if not DOCS_ONLY:
    for name, atlas in ATLASES.items():
        pack(name, atlas['frames'])
    for rel, w, h, colour, label, _, _ in IMAGES:
        put('assets/' + rel, webp(bed(colour, label) if 'scene_bed' in rel else slab(w, h, colour, label, 0 if False else 255)))
    for rel, source, _ in FONTS:
        put('assets/' + rel, open(os.path.join(BASE, 'assets', source), 'rb').read())
    audio()
    json.dump(manifest, open(MANIFEST, 'w'), indent=1, sort_keys=True)
    print(f'written {len(written)} placeholder files; left alone (real art): {kept or "none"}')
docs()
print('ASSETS.md written')
