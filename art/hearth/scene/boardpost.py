"""Post for the board renders.
usage: python boardpost.py slabs <slabs_render.png> <framesdir>     -> scene_slab_*, scene_ember_*, scene_ember_glow_*, plate, win highlight
       python boardpost.py bed <bed_render.png> <framesdir> <outdir> -> scene_bed.png, scene_bed_feature.png (1520 x 1320)
The slab sheet is 4 x 3 tiles (row 0 cold variants, rows 1-2 ember states 1..8) at 256 px per board cell;
everything is brought to the game scale of 200 px per cell."""
import sys, os, numpy as np
from PIL import Image
from lib2d import *

MODE = sys.argv[1]
MULTS = [2, 4, 8, 16, 32, 64, 128, 256]
LEVELS = {1: 0, 2: 2, 3: 4, 4: 7}          # code heat level -> ember state index (x2, x8, x32, x256)


def states(T):
    """eight multiplier states from the rendered tiles (T[4] is the same slab barely cracked, T[5..11] hotter and hotter)"""
    cold = T[4]
    d = np.clip(T[5][..., :3] - cold[..., :3], 0, 1)
    x2 = cold.copy(); x2[..., :3] = np.clip(cold[..., :3] + d * np.array([0.62, 0.20, 0.10], np.float32), 0, 1)     # dull red veins
    top = T[11].copy()
    L = top[..., :3].max(-1, keepdims=True)
    top[..., :3] = np.clip(top[..., :3] + (1 - top[..., :3]) * smooth(L, 0.75, 1.0) * 0.30, 0, 1)                 # white-hot
    return [x2, T[5], T[6], T[7], T[8], T[9], T[10], top]


def put(path, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(path)


def tiles(src):
    im = Image.open(src).convert('RGBA')
    p = im.width // 4
    out = []
    for r in range(3):
        for c in range(4):
            t = im.crop((c * p, r * p, (c + 1) * p, (r + 1) * p))
            n = int(round(p * 200 / 256.0))
            t = t.resize((n, n), Image.LANCZOS)
            o = (n - 256) // 2
            a = np.asarray(t.crop((o, o, o + 256, o + 256))).astype(np.float32) / 255
            # charcoal, not grey stone: pull the unlit surface down (the hall is dark) but leave everything that glows
            hot = np.maximum(smooth(a[..., 0] - a[..., 2], 0.06, 0.30), smooth(a[..., :3].max(-1), 0.5, 0.8))[..., None]
            dark = a[..., :3] ** 1.12 * np.array([0.60, 0.63, 0.70], np.float32)
            a[..., :3] = dark * (1 - hot) + a[..., :3] * hot
            out.append(a)
    return out


def glow_of(t, k):
    """bloom of the hot parts of an ember tile; k = 0..1 heat"""
    rgb, a = t[..., :3] * t[..., 3:], t[..., 3]
    mx = rgb.max(-1)
    src = rgb * smooth(mx, 0.42, 0.85)[..., None]
    g = blur(src, 4) * 0.55 + blur(src, 12) * (0.45 + 0.25 * k) + blur(src, 30) * (0.30 + 0.75 * k)
    g = g * np.array([1.0, 0.72, 0.5], np.float32) * (0.80 + 0.15 * k)       # bloom is redder than its source
    yy, xx = np.mgrid[0:256, 0:256].astype(np.float32)
    d = np.minimum(np.minimum(xx, 255 - xx), np.minimum(yy, 255 - yy))
    g = g * (1 - 0.85 * smooth(mx, 0.35, 0.9))[..., None]                       # added over the slab: leave its bright parts alone, bloom the dark ones
    return g * smooth(d, 0.0, 26.0)[..., None]                                 # reaches zero at the frame edge


def add_sprite(g):
    inten = np.clip(g.max(-1), 0, 1)
    return np.dstack([g / np.maximum(g.max(-1, keepdims=True), 1e-4), inten])


def plate():
    S = 4; w, h = 128 * S, 64 * S
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # rounded lozenge with clipped corners
    dx = np.abs(xx - w / 2) / (w / 2 - 6 * S); dy = np.abs(yy - h / 2) / (h / 2 - 7 * S)
    sd = 1 - np.maximum(np.maximum(dx, dy), (dx + dy * 0.55) / 1.22)          # > 0 inside
    m = smooth(sd, 0.0, 0.035)
    n1 = tile_noise(h, w, 5, seed=3, base=3); n2 = tile_noise(h, w, 4, seed=4, base=14)
    dents = blur((tile_noise(h, w, 2, seed=8, base=7) > 0.62).astype(np.float32), 5 * S)
    hgt = smooth(sd, 0.0, 0.22) * 1.0 - smooth(sd, 0.30, 0.42) * 0.35 + n1 * 0.10 + n2 * 0.03 - dents * 0.10   # raised rim, sunk field
    for cx in (0.115, 0.885):                                                 # rivets
        r = np.hypot(xx - cx * w, yy - h / 2) / (4.6 * S)
        hgt += np.sqrt(np.clip(1 - r * r, 0, 1)) * 0.45
    gy, gx = np.gradient(blur(hgt, 1.2 * S))
    k = 9.0 * S
    nx, ny = -gx * k, -gy * k
    nz = 1 / np.sqrt(nx * nx + ny * ny + 1); nx *= nz; ny *= nz
    key = np.clip(nx * -0.5 + ny * -0.6 + nz * 0.62, 0, 1)                    # cold key, top-left
    rim = np.clip(ny * 0.9 + nz * 0.1, 0, 1)                                  # warm rim from below
    spec = np.clip(nx * -0.35 + ny * -0.45 + nz * 0.82, 0, 1) ** 24
    base = np.array([0.075, 0.075, 0.085], np.float32) * (0.7 + 0.6 * n1)[..., None]
    rgb = base * (0.35 + 1.5 * key)[..., None] + np.array([0.80, 0.86, 1.0], np.float32) * spec[..., None] * 0.35 \
        + np.array([1.0, 0.33, 0.06], np.float32) * (rim ** 1.5 * 0.55)[..., None]
    field = smooth(sd, 0.34, 0.46)[..., None]
    rgb = rgb * (1 - 0.45 * field)                                            # dark field for the number
    return resize(np.dstack([rgb, m]), 128, 64)


def win_cell():
    S = 2; w = 256 * S
    yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
    half = 97 * S; rad = 14 * S
    qx = np.abs(xx - w / 2) - (half - rad); qy = np.abs(yy - w / 2) - (half - rad)
    sd = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rad     # rounded-square distance
    n = tile_noise(w, w, 4, seed=5, base=5)
    rim = np.exp(-(sd / (2.2 * S)) ** 2)
    hot = np.exp(-(np.abs(sd) / (9 * S)) ** 1.3) * (0.45 + 0.5 * n)
    spill = np.exp(-np.clip(sd, 0, None) / (11 * S)) * (sd > 0) * 0.5
    inner = np.clip(1 + sd / (half * 0.9), 0, 1) ** 2.2 * (sd <= 0) * 0.42
    I = np.clip(rim * 0.9 + hot * 0.7 + spill + inner, 0, 1)
    d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, w - 1 - yy))
    I *= smooth(d, 0, 12 * S)
    rgb = gradient_map(np.clip(0.45 + rim * 0.6 + hot * 0.2, 0, 1), FIRE_STOPS)
    return resize(np.dstack([rgb, I]), 256, 256)


if MODE == 'slabs':
    src, D = sys.argv[2], sys.argv[3]
    os.makedirs(D, exist_ok=True)
    T = tiles(src)
    E = states(T)
    for i in range(4):
        put(os.path.join(D, 'scene_slab_%d.png' % i), T[i])
    for s in range(8):
        t = E[s]; k = s / 7.0
        g = glow_of(t, k)
        # the slab itself, with only a tight bloom kept inside its own outline
        tight = blur(t[..., :3] * t[..., 3:] * smooth((t[..., :3] * t[..., 3:]).max(-1), 0.5, 0.9)[..., None], 3) * 0.5
        rgb = np.clip(t[..., :3] + tight, 0, 1)
        put(os.path.join(D, 'scene_ember_x%d.png' % MULTS[s]), np.dstack([rgb, t[..., 3]]))
        put(os.path.join(D, 'scene_ember_glow_x%d.png' % MULTS[s]), add_sprite(g))
    for lvl, s in LEVELS.items():
        t = E[s]; g = glow_of(t, s / 7.0)
        pm = t[..., :3] * t[..., 3:]
        gi = np.clip(g.max(-1), 0, 1)
        out_pm = pm + g * (1 - pm) * (1 - 0.75 * t[..., 3:])
        a = np.clip(t[..., 3] + gi * (1 - t[..., 3]), 0, 1)
        put(os.path.join(D, 'scene_ember_%d.png' % lvl), np.dstack([np.clip(out_pm / np.maximum(a[..., None], 1e-4), 0, 1), a]))
    put(os.path.join(D, 'scene_ember_plate.png'), plate())
    put(os.path.join(D, 'scene_cell_win.png'), win_cell())
    print('slabs done')

elif MODE == 'bed':
    src, D, OUT = sys.argv[2], sys.argv[3], sys.argv[4]
    raw = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32) / 255
    cut = (raw.shape[1] - 1520) // 2
    bed = raw[cut:cut + 1320, cut:cut + 1520].copy()
    H, W = bed.shape[:2]
    IX, IY, IW, IH = 160, 160, 1200, 1000
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    inner = ((xx >= IX) & (xx < IX + IW) & (yy >= IY) & (yy < IY + IH)).astype(np.float32)
    rng = np.random.default_rng(12)
    slabs = [np.asarray(Image.open(os.path.join(D, 'scene_slab_%d.png' % i))).astype(np.float32) / 255 for i in range(4)]
    n_big = tile_noise(H, W, 5, seed=2, base=3); n_fine = tile_noise(H, W, 4, seed=3, base=24); n_drift = tile_noise(H, W, 4, seed=7, base=5)

    def build(feature):
        rgb = bed[..., :3].copy(); a = bed[..., 3].copy()
        em = smooth(rgb[..., 0] - rgb[..., 2], 0.12, 0.45) * inner            # the glowing coal floor between the slabs
        heat = (0.5 + 0.5 * n_big)
        if feature:
            floor = np.clip(rgb * 1.5 + np.array([0.25, 0.06, 0.0], np.float32) * em[..., None], 0, 1)
        else:
            dull = lum(rgb)[..., None] * np.array([1.5, 0.30, 0.10], np.float32)
            floor = (rgb * 0.35 + dull * 0.4) * heat[..., None] ** 1.5 * 1.1
        rgb = rgb * (1 - inner[..., None]) + floor * inner[..., None]
        # kerb: ash dusting and soot, cold in the base game, fire-lit in the feature
        kerb = (1 - inner) * a
        ash = smooth(n_big * 0.7 + n_fine * 0.3, 0.50, 0.72) * kerb * 0.42
        rgb = rgb * (1 - ash[..., None]) + np.array([0.30, 0.31, 0.33], np.float32) * (0.7 + 0.5 * n_fine)[..., None] * ash[..., None]
        di = np.maximum(np.maximum(IX - xx, xx - (IX + IW)), np.maximum(IY - yy, yy - (IY + IH)))     # distance outside the inner rect
        soot = np.exp(-np.clip(di, 0, None) / 26.0) * kerb * 0.5
        rgb *= (1 - soot[..., None])
        if feature:
            lit = np.exp(-np.clip(di, 0, None) / 60.0) * kerb
            rgb = rgb * (1 + np.array([1.6, 0.35, -0.2], np.float32) * lit[..., None] * 0.9) + np.array([0.30, 0.06, 0.0], np.float32) * lit[..., None] * 0.35
            rgb = rgb * np.array([1.12, 0.92, 0.8], np.float32)
        else:
            lit = np.exp(-np.clip(di, 0, None) / 30.0) * kerb
            rgb = rgb + np.array([0.20, 0.035, 0.0], np.float32) * lit[..., None] * 0.35
        rgb = rgb * (1 - kerb[..., None]) + rgb ** 1.1 * np.array([0.60, 0.63, 0.70], np.float32) * (1.0 if not feature else 1.35) * kerb[..., None]
        # slabs, each with a contact shadow, a little tone variation
        r2 = np.random.default_rng(12)
        layer = np.zeros((H, W, 4), np.float32)
        for row in range(5):
            for col in range(6):
                s = slabs[int(r2.integers(0, 4))].copy()
                s[..., :3] *= r2.uniform(0.86, 1.1)
                x0, y0 = IX + col * 200 - 28, IY + row * 200 - 28
                reg = layer[y0:y0 + 256, x0:x0 + 256]
                sa = s[..., 3:]
                reg[..., :3] = reg[..., :3] * (1 - sa) + s[..., :3] * sa
                reg[..., 3:] = reg[..., 3:] + sa * (1 - reg[..., 3:])
        sa = layer[..., 3]
        sh = np.roll(blur(sa, 5), (5, 4), (0, 1)) * 0.75
        rgb *= (1 - sh * (1 - sa))[..., None]
        srgb = layer[..., :3]
        if feature:
            # warm light from the bed below wraps the slab edges; faces stay dark so symbols read
            edge = np.clip(blur(sa, 7) - blur(sa, 2) + 0.02, 0, 1) * 3.0
            srgb = srgb * np.array([1.25, 0.88, 0.70], np.float32) + np.array([1.0, 0.25, 0.03], np.float32) * (np.clip(1 - blur(sa, 9), 0, 1) * 1.6)[..., None] * 0.55
        rgb = rgb * (1 - sa[..., None]) + srgb * sa[..., None]
        # bloom from the joints over the slab edges
        hot = rgb * smooth(rgb[..., 0] - rgb[..., 2], 0.25, 0.6)[..., None] * inner[..., None]
        bl = blur(hot, 5) * 0.5 + blur(hot, 18) * 0.5
        rgb = np.clip(rgb + bl * (1.25 if feature else 0.55), 0, 1)
        # the bed sits in the floor: wide soft shadow (and fire spill in the feature) fading to nothing by the sprite edge
        dout = np.maximum(np.maximum(IX - 90 - xx, xx - (IX + IW + 90)), np.maximum(IY - 90 - yy, yy - (IY + IH + 90)))
        fall = np.exp(-np.clip(dout, 0, None) / 22.0)
        edge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
        fall *= smooth(edge, 0, 55)
        if feature:
            under_rgb = np.array([0.34, 0.05, 0.0], np.float32); under_a = fall * 0.72
        else:
            under_rgb = np.array([0.004, 0.005, 0.008], np.float32); under_a = fall * 0.78
        # ash drifts bury stretches of the kerb's outer edge and spill onto the floor, so the outline is ragged
        # (a hearth half dug out of the ash, not a UI panel)
        a2 = a * smooth(edge, 0, 8)
        band = np.exp(-(np.clip(np.abs(dout + 8) - 10, 0, None) / 34.0) ** 2)             # strongest along the outer edge of the kerb
        drift = smooth(n_drift * 0.75 + n_fine * 0.25 + band * 0.42, 0.74, 0.90) * smooth(band, 0.05, 0.5) * smooth(edge, 6, 60)
        hgt = blur(drift, 6) + n_fine * 0.08
        gy, gx = np.gradient(hgt)
        shade = np.clip(0.62 + (-gx - gy) * 7.0, 0.25, 1.25)
        ash_rgb = (np.array([0.085, 0.09, 0.105], np.float32) if not feature else np.array([0.20, 0.08, 0.045], np.float32)) * (shade * (0.8 + 0.4 * n_fine))[..., None]
        da = drift * 0.96
        rgb = rgb * (1 - da[..., None]) + ash_rgb * da[..., None]
        a2 = a2 + da * (1 - a2)
        oa = a2 + under_a * (1 - a2)
        orgb = (rgb * a2[..., None] + under_rgb * (under_a * (1 - a2))[..., None]) / np.maximum(oa[..., None], 1e-4)
        return np.dstack([np.clip(orgb, 0, 1), np.clip(oa, 0, 1)])

    os.makedirs(OUT, exist_ok=True)
    put(os.path.join(OUT, 'scene_bed.png'), build(False))
    put(os.path.join(OUT, 'scene_bed_feature.png'), build(True))
    print('bed done')
