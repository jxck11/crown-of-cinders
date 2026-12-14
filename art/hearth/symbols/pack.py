"""Turn the linear renders into game assets: tonemapped sprites, glow + shadow passes, trimmed Pixi
JSON-hash atlases (WebP), paytable images, contact sheets and manifest.json.

usage: python pack.py <render dir> <theme static dir> <handoff dir>
"""
import sys, os, json, glob
import numpy as np
from PIL import Image, ImageFilter
import post
from post import IDS, tonemap, glow_image, load, down, on_slab

WIN = {'W': (20, 16), 'S': (20, 16), 'P': (20, 16), 'H1': (20, 16), 'H2': (14, 14), 'H3': (14, 14), 'H4': (14, 14),
       'L1': (12, 15), 'L2': (12, 15), 'L3': (12, 15), 'L4': (12, 15), 'L5': (12, 15)}       # frames, fps
PAGE = 2048
PAD = 2


def trim(im):
    a = np.asarray(im)[..., 3]
    ys, xs = np.where(a > 3)
    if len(xs) == 0:
        return im.crop((0, 0, 1, 1)), (0, 0)
    x0, x1 = max(xs.min() - 1, 0), min(xs.max() + 2, im.size[0])
    y0, y1 = max(ys.min() - 1, 0), min(ys.max() + 2, im.size[1])
    return im.crop((x0, y0, x1, y1)), (int(x0), int(y0))


def pack(frames, base, outdir, extra_meta=None):
    """frames: list of (name, image). Shelf-packs trimmed frames into <=2048 pages. Returns page count."""
    items = []
    for name, im in frames:
        t, off = trim(im)
        items.append((name, t, off, im.size))
    order = sorted(range(len(items)), key=lambda i: (-items[i][1].size[1], -items[i][1].size[0]))
    pages = []; cur = None
    for i in order:
        name, t, off, src = items[i]
        w, h = t.size
        placed = False
        for pg in pages:
            for sh in pg['shelves']:
                if sh['h'] >= h and sh['x'] + w + PAD <= PAGE:
                    pg['put'].append((i, sh['x'], sh['y'])); sh['x'] += w + PAD; placed = True; break
            if placed:
                break
            if pg['y'] + h + PAD <= PAGE:
                pg['shelves'].append(dict(x=PAD + w + PAD, y=pg['y'], h=h))
                pg['put'].append((i, PAD, pg['y'])); pg['y'] += h + PAD; placed = True; break
        if not placed:
            pg = dict(shelves=[dict(x=PAD + w + PAD, y=PAD, h=h)], put=[(i, PAD, PAD)], y=PAD + h + PAD)
            pages.append(pg)
    names = []
    multi = len(pages) > 1
    for pi, pg in enumerate(pages):
        H = min(PAGE, pg['y'])
        Wd = min(PAGE, max(x + items[i][1].size[0] for i, x, y in pg['put']) + PAD)
        sheet = Image.new('RGBA', (Wd, H), (0, 0, 0, 0))
        fr = {}
        for i, x, y in pg['put']:
            name, t, off, src = items[i]
            sheet.paste(t, (x, y))
            fr[name] = {"frame": {"x": x, "y": y, "w": t.size[0], "h": t.size[1]}, "rotated": False, "trimmed": True,
                        "spriteSourceSize": {"x": off[0], "y": off[1], "w": t.size[0], "h": t.size[1]},
                        "sourceSize": {"w": src[0], "h": src[1]}, "anchor": {"x": 0.5, "y": 0.5}}
        stem = base + ('_%d' % pi if multi else '')
        names.append(stem)
        sheet.save(os.path.join(outdir, stem + '.webp'), quality=90, method=6, alpha_quality=100)
        fr = dict(sorted(fr.items()))
        meta = {"image": stem + '.webp', "format": "RGBA8888", "size": {"w": Wd, "h": H}, "scale": "1"}
        anims = {}
        for n in fr:
            if '_win_' in n:
                anims.setdefault(n.rsplit('_', 1)[0], []).append(n)
        doc = {"frames": fr, "meta": meta}
        if anims:
            doc["animations"] = anims
        pg['doc'] = doc; pg['stem'] = stem
    for pi, pg in enumerate(pages):
        if multi and pi == 0:
            pg['doc']['meta']['related_multi_packs'] = [p['stem'] + '.json' for p in pages[1:]]
        if extra_meta:
            pg['doc']['meta'].update(extra_meta)
        json.dump(pg['doc'], open(os.path.join(outdir, pg['stem'] + '.json'), 'w'))
    return [(p['stem'], p['doc']['meta']['size']) for p in pages]


def shadow_of(im256):
    a = np.asarray(im256)[..., 3].astype(np.float32) / 255
    a = np.clip(a * 1.4, 0, 1)
    sh = post.blur(a, 9) * 0.62
    sh = np.asarray(Image.fromarray(sh, 'F').resize((128, 128), Image.BILINEAR))
    out = np.zeros((128, 128, 4), np.uint8); out[..., 3] = np.clip(sh * 255, 0, 255)
    return Image.fromarray(out, 'RGBA')


def generic_shadow():
    yy, xx = np.mgrid[0:128, 0:128].astype(np.float32)
    d = np.sqrt(((xx - 63.5) / 56) ** 2 + ((yy - 63.5) / 56) ** 2)
    a = np.clip(1 - d, 0, 1) ** 1.6 * 0.7
    out = np.zeros((128, 128, 4), np.uint8); out[..., 3] = a * 255
    return Image.fromarray(out, 'RGBA')


def main():
    rd, static, handoff = sys.argv[1:4]
    sprites = os.path.join(static, 'assets', 'sprites'); pay = os.path.join(static, 'assets', 'symbols')
    for d in (sprites, pay, handoff):
        os.makedirs(d, exist_ok=True)
    for f in glob.glob(os.path.join(sprites, 'symbols*')):
        os.remove(f)
    hero = {k: tonemap(load(os.path.join(rd, k + '.npz'))) for k in IDS}
    glow = {k: glow_image(load(os.path.join(rd, k + '_glow.npz'))) for k in IDS}
    base = []
    for k in IDS:
        s256 = down(hero[k], 256)
        s256.save(os.path.join(pay, k + '.webp'), quality=92, method=6, alpha_quality=100)
        hero[k].save(os.path.join(pay, k + '_512.webp'), quality=92, method=6, alpha_quality=100)
        base.append(('sym_' + k, s256))
        base.append(('sym_%s_glow' % k, down(glow[k], 256)))
        base.append(('sym_%s_shadow' % k, shadow_of(s256)))
    base.append(('sym_shadow', generic_shadow()))
    fps = {('sym_%s_win' % k): v[1] for k, v in WIN.items()}
    pages = pack(base, 'symbols', sprites)
    win = []; strips = {}
    for k in IDS:
        fs = sorted(glob.glob(os.path.join(rd, k + '_win_*.npz')))
        ims = [tonemap(load(f)) for f in fs]
        strips[k] = ims
        for i, im in enumerate(ims):
            win.append(('sym_%s_win_%02d' % (k, i), im))
    wpages = pack(win, 'symbols_win', sprites, {"fps": fps}) if win else []
    man = {"symbols": IDS, "still": {"size": 256, "frame": "sym_<ID>", "glow": "sym_<ID>_glow (additive, same registration)",
                                      "shadow": "sym_<ID>_shadow (128 px source, draw at 2x under the symbol, offset down ~3% of cell)"},
           "win": {k: {"frames": len(strips[k]), "fps": WIN[k][1], "size": strips[k][0].size[0] if strips[k] else 0,
                       "prefix": 'sym_%s_win_' % k} for k in IDS},
           "atlases": [{"file": s + '.json', "size": sz} for s, sz in pages + wpages]}
    json.dump(man, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'manifest.json'), 'w'), indent=1)
    # ---------------- contact sheets
    tmp = os.path.join(rd, 'sheet_tmp.png')
    post.sheet(tmp, rd, None)
    main_sheet = Image.open(tmp)
    cell = 128
    row = Image.new('RGB', (main_sheet.size[0], 2 * (cell + 8) + 8), (7, 7, 9))
    for i, k in enumerate(IDS):
        g_ = Image.new('RGBA', (cell, cell), (4, 4, 6, 255)); g_.alpha_composite(down(glow[k], cell))
        row.paste(g_.convert('RGB'), (8 + i * (cell + 4), 8))
        s_ = post.slab(cell, i); s_.alpha_composite(shadow_of(down(hero[k], 256)))
        row.paste(s_.convert('RGB'), (8 + i * (cell + 4), 16 + cell))
    full = Image.new('RGB', (main_sheet.size[0], main_sheet.size[1] + row.size[1]), (7, 7, 9))
    full.paste(main_sheet, (0, 0)); full.paste(row, (0, main_sheet.size[1]))
    full.save(os.path.join(handoff, 'symbols-sheet.png'))
    full.convert('L').save(os.path.join(handoff, 'symbols-sheet-grey.png'))
    c = 96
    rows = [k for k in IDS if strips[k]]
    if rows:
        an = Image.new('RGB', (20 * (c + 2) + 4, len(rows) * (c + 4) + 4), (7, 7, 9))
        for r, k in enumerate(rows):
            for i, im in enumerate(strips[k]):
                bg = post.slab(c, 3); bg.alpha_composite(down(im, c) if im.size[0] > c else im)
                an.paste(bg.convert('RGB'), (4 + i * (c + 2), 4 + r * (c + 4)))
        an.save(os.path.join(handoff, 'symbols-anim-sheet.png'))
    print('atlases', pages + wpages)
    for s, sz in pages + wpages:
        print(s, sz, os.path.getsize(os.path.join(sprites, s + '.webp')) // 1024, 'KB')


if __name__ == '__main__':
    main()
