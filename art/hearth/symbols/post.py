"""Post for Hearth symbols: HDR bloom + tonemap of linear renders, preview sheets.

usage: python post.py prev <out.png> <a.npz> [b.npz ...]     quick art-direction sheet (256 + 96 px + grey)
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def load(path):
    return np.load(path)['a'].astype(np.float32)


def box1(a, r, axis):
    if r < 1:
        return a
    pad = [(0, 0)] * a.ndim; pad[axis] = (r + 1, r)
    c = np.cumsum(np.pad(a, pad, mode='constant'), axis=axis, dtype=np.float64)
    n = a.shape[axis]
    hi = np.take(c, range(2 * r + 1, 2 * r + 1 + n), axis=axis)
    lo = np.take(c, range(0, n), axis=axis)
    return ((hi - lo) / (2 * r + 1)).astype(np.float32)


def blur(a, sigma):
    """gaussian approximation: three box blurs"""
    r = max(1, int(round(sigma * 0.95)))
    for _ in range(3):
        a = box1(box1(a, r, 0), r, 1)
    return a


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def shoulder(x, a=0.62):
    return np.where(x < a, x, a + (1 - a) * np.tanh((x - a) / (1 - a)))


def bloom_of(rgb, amount=1.0, thresh=1.5):
    """bloom from true HDR overbrights (emitters), in linear light"""
    S = rgb.shape[0] / 512
    src = np.clip(rgb - thresh, 0, 6.0)
    acc = np.zeros_like(rgb)
    for sig, w in ((2.5, 0.22), (8, 0.11), (22, 0.06), (50, 0.022)):
        acc += blur(src, sig * S) * w
    return acc * amount


def tonemap(a, bloom=1.0, exposure=1.0, contrast=1.12, sat=1.08, alpha_from_light=True):
    """linear premultiplied RGBA float -> straight-alpha sRGB uint8 image"""
    rgb = np.clip(a[..., :3], 0, None) * exposure
    al = np.clip(a[..., 3], 0, 1)
    if bloom:
        rgb = rgb + bloom_of(rgb, bloom)
    d = srgb(shoulder(rgb))
    # gentle S-curve + saturation on display values
    d = np.clip(0.5 + (d - 0.5) * contrast - 0.012, 0, 1) if contrast != 1 else d
    lum = d @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    d = np.clip(lum[..., None] + (d - lum[..., None]) * sat, 0, 1)
    if alpha_from_light:
        al2 = np.maximum(al, np.clip(d.max(-1) * 1.15, 0, 1))
    else:
        al2 = al
    out = np.where(al2[..., None] > 1e-3, d / np.maximum(al2[..., None], 1e-3), 0)
    res = np.dstack([np.clip(out, 0, 1), al2])
    return Image.fromarray((res * 255 + 0.5).astype(np.uint8), 'RGBA')


def glow_image(a, bloom=1.6, gain=1.0):
    """emission-only pass -> additive sprite (alpha = brightness, so it also works in normal blend)"""
    rgb = np.clip(a[..., :3], 0, None) * gain
    rgb = rgb + bloom_of(rgb, bloom, 0.6)
    d = srgb(shoulder(rgb))
    al = np.clip(d.max(-1) * 1.1, 0, 1)
    out = np.where(al[..., None] > 1e-3, d / np.maximum(al[..., None], 1e-3), 0)
    return Image.fromarray((np.dstack([np.clip(out, 0, 1), al]) * 255 + 0.5).astype(np.uint8), 'RGBA')


def down(im, size):
    """premultiplied-alpha aware downscale"""
    if im.size[0] == size:
        return im
    a = np.asarray(im).astype(np.float32) / 255
    pm = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
    chans = [Image.fromarray(pm[..., i], 'F').resize((size, size), Image.LANCZOS) for i in range(4)]
    pm = np.dstack([np.asarray(c) for c in chans])
    al = np.clip(pm[..., 3], 0, 1)
    rgb = np.where(al[..., None] > 1e-3, pm[..., :3] / np.maximum(al[..., None], 1e-3), 0)
    return Image.fromarray((np.dstack([np.clip(rgb, 0, 1), al]) * 255 + 0.5).astype(np.uint8), 'RGBA')


_rng = np.random.default_rng(7)


def slab(n, seed=0, lit=0.0):
    """stand-in charcoal hearth slab for contact sheets (the scene team owns the real one)"""
    rng = np.random.default_rng(seed)
    base = np.zeros((n, n, 3), np.float32) + np.array([0.075, 0.08, 0.095], np.float32)
    no = rng.normal(0, 1, (n, n)).astype(np.float32)
    no = blur(no, n / 60) * 6 + blur(no, n / 12) * 20
    base *= (1 + no[..., None] * 0.16)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    edge = np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy))
    bev = np.clip(edge / 0.045, 0, 1)
    base *= (0.45 + 0.55 * bev)[..., None]
    base += (np.clip(1 - yy / 0.05, 0, 1) * bev * 0.05)[..., None]
    vig = np.clip(1 - ((xx - 0.5) ** 2 + (yy - 0.5) ** 2) * 1.2, 0, 1)
    base *= (0.75 + 0.3 * vig)[..., None]
    if lit:
        base += np.array([0.5, 0.14, 0.02], np.float32) * lit * (1 - vig)[..., None]
    im = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8), 'RGB').convert('RGBA')
    return im


def on_slab(sym, cell, scale=0.94, seed=0, shadow=True):
    bg = slab(cell, seed)
    s = int(cell * scale)
    sp = down(sym, s) if sym.size[0] >= s else sym.resize((s, s), Image.LANCZOS)
    o = (cell - s) // 2
    if shadow:
        al = sp.split()[3].filter(ImageFilter.GaussianBlur(cell * 0.035))
        sh = Image.new('RGBA', sp.size, (0, 0, 0, 255)); sh.putalpha(al.point(lambda v: int(v * 0.55)))
        bg.alpha_composite(sh, (o + int(cell * 0.01), o + int(cell * 0.03)))
    bg.alpha_composite(sp, (o, o))
    return bg


def prev(out, files):
    ims = [tonemap(load(f)) for f in files]
    n = len(ims)
    W = n * 266 + 10
    sheet = Image.new('RGB', (W, 266 + 110 + 110 + 10), (10, 10, 13))
    for i, im in enumerate(ims):
        c = on_slab(im, 256, seed=i)
        sheet.paste(c.convert('RGB'), (10 + i * 266, 10))
        c96 = on_slab(im, 96, seed=i)
        sheet.paste(c96.convert('RGB'), (10 + i * 266, 276))
        sheet.paste(c96.convert('L').convert('RGB'), (10 + i * 266 + 106, 276))
        c64 = on_slab(im, 64, seed=i)
        sheet.paste(c64.convert('RGB'), (10 + i * 266, 386))
        # silhouette
        sil = down(im, 96).split()[3].point(lambda v: 255 if v > 128 else 30)
        sheet.paste(sil.convert('RGB'), (10 + i * 266 + 106, 386))
    sheet.save(out)


IDS = ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'W', 'S', 'P']


def board(ims, cell=150, cols=6, rows=5, seed=5, gap=6):
    """mock 6x5 board with a realistic mix: mostly lows, some premiums, the odd special"""
    import random
    rnd = random.Random(seed)
    pool = ['L1'] * 7 + ['L2'] * 7 + ['L3'] * 6 + ['L4'] * 6 + ['L5'] * 6 + ['H4'] * 4 + ['H3'] * 4 + ['H2'] * 3 + ['H1'] * 3 + ['W'] * 2 + ['S'] * 2 + ['P'] * 1
    W = cols * (cell + gap) + gap; H = rows * (cell + gap) + gap
    out = Image.new('RGB', (W, H), (7, 7, 9))
    small = {k: v for k, v in ims.items()}
    picks = [rnd.choice(pool) for _ in range(cols * rows)]
    for must, at in (('W', 8), ('S', 3), ('S', 22), ('P', 16), ('H1', 13)):
        picks[at] = must
    for i, k in enumerate(picks):
        c = on_slab(small[k], cell, seed=i + 40)
        out.paste(c.convert('RGB'), (gap + (i % cols) * (cell + gap), gap + (i // cols) * (cell + gap)))
    return out


def sheet(out, indir, grey_out=None):
    ims = {k: tonemap(load(os.path.join(indir, k + '.npz'))) for k in IDS if os.path.exists(os.path.join(indir, k + '.npz'))}
    for k in IDS:
        ims.setdefault(k, Image.new('RGBA', (256, 256)))
    cell = 256; gap = 8
    top = Image.new('RGB', (6 * (cell + gap) + gap, 2 * (cell + gap) + gap), (7, 7, 9))
    for i, k in enumerate(IDS):
        c = on_slab(ims[k], cell, seed=i)
        top.paste(c.convert('RGB'), (gap + (i % 6) * (cell + gap), gap + (i // 6) * (cell + gap)))
    row96 = Image.new('RGB', (top.size[0], 96 + 2 * gap), (7, 7, 9))
    for i, k in enumerate(IDS):
        row96.paste(on_slab(ims[k], 96, seed=i).convert('RGB'), (gap + i * (96 + gap), gap))
    b = board(ims)
    W = max(top.size[0], b.size[0])
    full = Image.new('RGB', (W, top.size[1] + row96.size[1] + b.size[1]), (7, 7, 9))
    full.paste(top, ((W - top.size[0]) // 2, 0)); full.paste(row96, (0, top.size[1]))
    full.paste(b, ((W - b.size[0]) // 2, top.size[1] + row96.size[1]))
    full.save(out)
    if grey_out:
        full.convert('L').save(grey_out)


if __name__ == '__main__':
    if sys.argv[1] == 'strip':     # strip <out.png> <dir> <ID> <cell>
        import glob
        fs = sorted(glob.glob(os.path.join(sys.argv[3], sys.argv[4] + '_win_*.npz')))
        cell = int(sys.argv[5]) if len(sys.argv) > 5 else 128
        im = Image.new('RGB', (len(fs) * (cell + 4) + 4, cell + 8), (7, 7, 9))
        for i, f in enumerate(fs):
            im.paste(on_slab(tonemap(load(f)), cell, 1.0, seed=3, shadow=False).convert('RGB'), (4 + i * (cell + 4), 4))
        im.save(sys.argv[2]); sys.exit()
    if sys.argv[1] == 'sheet':
        sheet(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
        sys.exit()
    if sys.argv[1] == 'prev':
        prev(sys.argv[2], sys.argv[3:])
    elif sys.argv[1] == 'png':
        tonemap(load(sys.argv[2])).save(sys.argv[3])
