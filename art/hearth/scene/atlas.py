"""Pack frames into a Pixi / TexturePacker JSON-hash atlas with one WebP page (<= 2048 x 2048).
usage: python atlas.py <fx|scene> <framesdir> <outdir>      (also prints the MANIFEST table rows for that atlas)
Frames are trimmed (sourceSize keeps the authored size, anchors are relative to it)."""
import sys, os, glob, json, re
import numpy as np
from PIL import Image

# name pattern -> (anchor, blend, note)
INFO = {
    'fx': [
        (r'fx_white', (0.5, 0.5), 'normal', 'solid white: tint and stretch for washes'),
        (r'fx_glow', (0.5, 0.5), 'add', 'soft round glow, white: tint it'),
        (r'fx_ring', (0.5, 0.5), 'add', 'shock ring: scale 0.2 -> 2.5 while fading, ~350 ms'),
        (r'fx_spark', (0.5, 0.5), 'add', 'spark with a tail along -x: rotate to its velocity'),
        (r'fx_ash(_\d)?', (0.5, 0.5), 'normal', 'ash flake variants: ambient drift, slow tumble'),
        (r'fx_ember_dot', (0.5, 0.5), 'add', 'rising ember mote'),
        (r'fx_smoke(_\d)?', (0.5, 0.5), 'normal', 'smoke puff variants: scale up 1 -> 1.8 and fade over ~900 ms'),
        (r'fx_debris_\d', (0.5, 0.5), 'normal', 'charcoal chips thrown when a slab cracks / a symbol burns away (0-2 have glowing edges)'),
        (r'fx_ray', (0.0, 0.5), 'add', 'moonlight shaft, source at the left end: rotate ~60 deg, alpha 0.15-0.4, breathe slowly'),
        (r'fx_fog', (0.5, 0.5), 'normal or add', 'haze tile, tiles both ways (edge pixels extruded): scroll two layers, alpha 0.1-0.25, tint to the scene'),
        (r'fx_heat_column', (0.5, 1.0), 'add', 'anticipation column light: 200 px core = one cell, 1000 px = five rows'),
        (r'fx_bigwin_rays', (0.5, 0.5), 'add', 'big-win ray burst: two copies counter-rotating behind the tier title'),
        (r'fx_flame_\d\d', (0.5, 0.9), 'add', 'looping flame, 24 frames, 24 fps (exact loop; 20 fps also fine)'),
        (r'fx_burst_\d\d', (0.5, 0.5), 'add', 'burn-away burst, 12 frames, 30 fps, one shot; 200 px = one cell'),
        (r'fx_wipe_\d\d', (0.5, 0.5), 'normal', 'fire-wipe edge, 8 frames looping at 16 fps, tiles horizontally; rows below 90% are solid #FFEDB3: fill beneath with fx_white tinted the same, then fade to the new scene'),
    ],
    'scene': [
        (r'scene_slab_\d', (0.5, 0.5), 'normal', 'cold charcoal slab variants (the bed sprite already has them baked in); for drop-in / crack animations'),
        (r'scene_ember_x\d+', (0.5, 0.5), 'normal', 'ember slab, one state per multiplier value (x2 .. x256); replaces the slab of its cell; 200 px = one cell'),
        (r'scene_ember_glow_x\d+', (0.5, 0.5), 'add', 'additive bloom pass for the matching ember state: draw over the slab (and over the symbol at low alpha); pulse its alpha'),
        (r'scene_ember_\d', (0.5, 0.5), 'normal', 'the four heat levels the code uses now (= x2, x8, x32, x256 states with the bloom baked in)'),
        (r'scene_ember_plate', (0.5, 0.5), 'normal', 'forged plate behind the multiplier number'),
        (r'scene_cell_win', (0.5, 0.5), 'add', 'win highlight for one cell: hot rim + inner glow; pulse alpha'),
        (r'scene_cell_shadow', (0.5, 0.5), 'normal', 'soft contact shadow under a lifted slab / symbol'),
    ],
}
TILES = ('fx_fog', 'fx_wipe_')
NOTRIM = ('fx_white', 'fx_fog', 'fx_wipe_')


def info(kind, name):
    for pat, anchor, blend, note in INFO[kind]:
        if re.fullmatch(pat, name):
            return anchor, blend, note
    return (0.5, 0.5), 'normal', ''


def pack(kind, D, OUT, quality=90):
    names = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(D, kind + '_*.png')))
    items = []
    for n in names:
        im = Image.open(os.path.join(D, n + '.png')).convert('RGBA')
        a = np.asarray(im)
        W, H = im.size
        if n.startswith(NOTRIM):
            x0, y0, x1, y1 = 0, 0, W, H
        else:
            ys, xs = np.where(a[..., 3] > 2)
            x0, x1, y0, y1 = (xs.min(), xs.max() + 1, ys.min(), ys.max() + 1) if len(xs) else (0, 1, 0, 1)
            x0, y0, x1, y1 = max(0, x0 - 1), max(0, y0 - 1), min(W, x1 + 1), min(H, y1 + 1)
        items.append(dict(name=n, im=im.crop((x0, y0, x1, y1)), sx=int(x0), sy=int(y0), W=W, H=H, tile=n.startswith(TILES)))
    PAD = 2
    best = None
    for width in (1024, 1280, 1536, 1792, 2048):
        x = y = PAD; shelf = 0; pos = {}
        for it in sorted(items, key=lambda q: (-q['im'].height, q['name'])):
            w, h = it['im'].size
            if x + w + PAD > width:
                x = PAD; y += shelf + PAD; shelf = 0
            pos[it['name']] = (x, y); x += w + PAD; shelf = max(shelf, h)
        height = y + shelf + PAD
        if height <= 2048 and (best is None or width * height < best[0] * best[1]):
            best = (width, height, pos)
    assert best, 'does not fit in 2048 x 2048'
    width, height, pos = best
    page = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    frames = {}
    rows = []
    for it in items:
        x, y = pos[it['name']]; im = it['im']; w, h = im.size
        if it['tile']:                                     # extrude the edges so a repeated tile has no seam
            page.paste(im.resize((w + 2, h + 2), Image.NEAREST), (x - 1, y - 1))
            page.paste(im.crop((0, 0, 1, h)), (x - 1, y)); page.paste(im.crop((w - 1, 0, w, h)), (x + w, y))
            page.paste(im.crop((0, 0, w, 1)), (x, y - 1)); page.paste(im.crop((0, h - 1, w, h)), (x, y + h))
        page.paste(im, (x, y))
        anchor, blend, note = info(kind, it['name'])
        frames[it['name'] + '.png'] = {'frame': {'x': x, 'y': y, 'w': w, 'h': h}, 'rotated': False,
                                       'trimmed': (w, h) != (it['W'], it['H']),
                                       'spriteSourceSize': {'x': it['sx'], 'y': it['sy'], 'w': w, 'h': h},
                                       'sourceSize': {'w': it['W'], 'h': it['H']}, 'anchor': {'x': anchor[0], 'y': anchor[1]}}
        rows.append('| `%s.png` | %d x %d | %s, %s | %s | %s |' % (it['name'], it['W'], it['H'], anchor[0], anchor[1], blend, note))
    os.makedirs(OUT, exist_ok=True)
    page.save(os.path.join(OUT, kind + '.webp'), quality=quality, method=6, exact=True)
    json.dump({'frames': frames, 'meta': {'app': 'art/hearth/scene/atlas.py', 'image': kind + '.webp', 'format': 'RGBA8888',
                                          'size': {'w': width, 'h': height}, 'scale': '1'}}, open(os.path.join(OUT, kind + '.json'), 'w'), indent=1)
    return (width, height), rows


if __name__ == '__main__':
    size, rows = pack(sys.argv[1], sys.argv[2], sys.argv[3])
    print('page', size, len(rows), 'frames')
    open(os.path.join(sys.argv[2], '_manifest_%s.md' % sys.argv[1]), 'w').write('\n'.join(rows) + '\n')
