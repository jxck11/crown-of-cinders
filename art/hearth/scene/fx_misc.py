"""All FX frames that are not the flame loop: burst, sparks, ash, smoke, debris, ring, rays, wipe, fog, heat column.
usage: python fx_misc.py <outdir> [only,...]   Frames are straight-alpha RGBA PNG."""
import sys, os, math, numpy as np
from PIL import Image, ImageDraw
from lib2d import *
from fx_flame import FLAME_STOPS, stretched, flame_frames, strip

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None


def want(k):
    return ONLY is None or k in ONLY


def put(name, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(OUT, name + '.png'))


def grid(w, h):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return xx + 0.5, yy + 0.5


def add_rgba(rgb, inten):
    """additive sprite: colour normalised, alpha = intensity"""
    inten = np.clip(inten, 0, 1)
    return np.dstack([np.broadcast_to(np.asarray(rgb, np.float32), inten.shape + (3,)) if np.ndim(rgb) == 1 else rgb, inten])


def fire_add(T, gamma=1.0):
    t = np.clip(T, 0, 1) ** gamma
    rgb = gradient_map(t, FLAME_STOPS)
    a = np.clip(smooth(T, 0.02, 0.28) * (0.55 + 0.55 * t) * 1.15, 0, 1)
    return np.dstack([rgb, a])


# ---------------------------------------------------------------- basics
if want('basic'):
    put('fx_white', np.ones((8, 8, 4), np.float32))
    x, y = grid(256, 256); r = np.hypot(x - 128, y - 128) / 128
    g_ = np.clip(1 - r, 0, 1)
    put('fx_glow', add_rgba((1, 1, 1), g_ ** 2.2 * 0.85 + np.exp(-(r / 0.16) ** 2) * 0.35))
    # ember mote: hot core, orange skirt
    x, y = grid(32, 32); r = np.hypot(x - 16, y - 16) / 16
    core = np.exp(-(r / 0.22) ** 2); sk = np.clip(1 - r, 0, 1) ** 2.4
    rgb = gradient_map(np.clip(0.45 + core * 0.6, 0, 1), FLAME_STOPS)
    put('fx_ember_dot', np.dstack([rgb, np.clip(core + sk * 0.7, 0, 1)]))
    # spark: hot point with a tapered streak (points along +x: rotate to the velocity) and a faint cross flare
    S = 4; x, y = grid(64 * S, 64 * S); x = (x / S - 32) / 32; y = (y / S - 32) / 32
    core = np.exp(-((x / 0.10) ** 2 + (y / 0.10) ** 2))
    tail = np.exp(-(y / (0.035 + 0.05 * np.clip(x + 0.9, 0, 2))) ** 2) * np.clip(1 - np.abs(x - 0.05) / 0.85, 0, 1) ** 1.6 * (x < 0.25)
    flare = np.exp(-(x / 0.03) ** 2) * np.clip(1 - np.abs(y) / 0.6, 0, 1) ** 3 * 0.5
    halo = np.clip(1 - np.hypot(x, y), 0, 1) ** 3 * 0.35
    I = np.clip(core * 1.2 + tail * 0.85 + flare + halo, 0, 1)
    rgb = gradient_map(np.clip(0.42 + core * 0.7 + tail * 0.25, 0, 1), FLAME_STOPS)
    put('fx_spark', resize(np.dstack([rgb, I]), 64, 64))

# ---------------------------------------------------------------- ash flakes + debris (normal blend)
def shard(size, seed, n=7, col=(0.30, 0.31, 0.34), rough=0.35, glow=False, S=4):
    rng = np.random.default_rng(seed)
    w = size * S
    ang = np.sort(rng.uniform(0, 2 * np.pi, n))
    rad = (0.5 + rng.uniform(-rough, rough, n) * 0.5) * w * 0.42
    asp = rng.uniform(0.45, 1.0); rot = rng.uniform(0, np.pi)
    pts = []
    for a, r in zip(ang, rad):
        px, py = r * math.cos(a), r * math.sin(a) * asp
        pts.append((w / 2 + px * math.cos(rot) - py * math.sin(rot), w / 2 + px * math.sin(rot) + py * math.cos(rot)))
    m = Image.new('L', (w, w), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    m = np.asarray(m).astype(np.float32) / 255
    hgt = blur(m, w * 0.08) * m + tile_noise(w, w, 4, seed=seed, base=4) * 0.5 * m      # chunky faceted height
    gy, gx = np.gradient(hgt)
    lit = np.clip(0.55 + (-gx - gy) * w * 0.035, 0.1, 1.5)                               # key light top-left
    tex = 0.75 + 0.5 * tile_noise(w, w, 4, seed=seed + 9, base=8)
    rgb = np.asarray(col, np.float32) * (lit * tex)[..., None]
    if glow:
        edge = np.clip(m - blur(m, w * 0.05), 0, 1) * 3 * (tile_noise(w, w, 3, seed=seed + 5, base=3) > 0.45)
        warm = np.clip(gy * w * 0.05, 0, 1) * m                                            # warm rim from below
        rgb = rgb + np.array([1.0, 0.33, 0.04], np.float32) * (np.clip(edge, 0, 1) * 0.9 + warm * 0.5)[..., None]
    return resize(np.dstack([rgb, m]), size, size)


if want('bits'):
    for i in range(4):
        a = shard(32, 40 + i, n=6 + i, col=(0.42, 0.43, 0.46) if i % 2 == 0 else (0.20, 0.20, 0.22), rough=0.6)
        a[..., 3] *= 0.9
        put('fx_ash' if i == 0 else 'fx_ash_%d' % i, a)
    for i in range(4):
        put('fx_debris_%d' % i, shard(48, 60 + i, n=5 + i, col=(0.10, 0.10, 0.115), rough=0.4, glow=i < 3))

# ---------------------------------------------------------------- smoke puffs (normal blend)
def smoke(size, seed):
    S = 2; w = size * S
    rng = np.random.default_rng(seed)
    x, y = grid(w, w)
    wx = (tile_noise(w, w, 3, seed=seed + 20, base=2) - 0.5) * w * 0.30
    wy = (tile_noise(w, w, 3, seed=seed + 21, base=2) - 0.5) * w * 0.30
    xs, ys = x + wx, y + wy                                    # billows: the round puff is pushed about by a slow flow
    D = np.zeros((w, w), np.float32)
    for k in range(6):
        a = rng.uniform(0, 2 * np.pi); d = abs(rng.normal(0, 0.10)) * w
        r = rng.uniform(0.17, 0.27) * w
        cx, cy = w / 2 + d * math.cos(a), w / 2 + d * math.sin(a)
        D = np.maximum(D, np.clip(1 - ((xs - cx) ** 2 + (ys - cy) ** 2) / (r * r), 0, 1))
    n = tile_noise(w, w, 6, seed=seed, base=3, persistence=0.62); n2 = tile_noise(w, w, 5, seed=seed + 1, base=7, persistence=0.6)
    D = np.clip(D ** 0.8 * (0.30 + 1.0 * n) - (1 - n2) * 0.16, 0, 1)
    D *= smooth(np.clip(1.0 - np.hypot(x - w / 2, y - w / 2) / (w * 0.49), 0, 1), 0.0, 0.3)
    hsm = blur(D, w * 0.018)
    gy, gx = np.gradient(hsm)
    lit = np.clip(0.5 + (-gx - gy * 1.2) * w * 0.022, 0, 1)
    v = 0.16 + 0.30 * lit + 0.10 * n2
    rgb = np.dstack([v * 0.93, v * 0.96, v * 1.05])
    a = smooth(D, 0.03, 0.55) * 0.8
    return resize(np.dstack([rgb, a]), size, size)


if want('smoke'):
    put('fx_smoke', smoke(256, 5))
    put('fx_smoke_1', smoke(160, 12))
    put('fx_smoke_2', smoke(160, 8))

# ---------------------------------------------------------------- shock ring, big-win rays, moon shaft, fog, heat column (ADD)
if want('light'):
    S = 2; w = 256 * S; x, y = grid(w, w); r = np.hypot(x - w / 2, y - w / 2) / (w / 2); th = np.arctan2(y - w / 2, x - w / 2)
    k = np.arange(w); 
    an = tile_noise(8, 512, 4, seed=4, base=2)[3]                       # angular breakup (tileable along the angle)
    ai = an[((th + np.pi) / (2 * np.pi) * 511).astype(np.int32)]
    R0 = 0.80
    rim = np.exp(-((r - R0) / 0.022) ** 2) * (0.55 + 0.6 * ai)
    inner = np.clip((r - 0.25) / (R0 - 0.25), 0, 1) ** 3.5 * (r < R0) * 0.55
    outer = np.exp(-np.clip(r - R0, 0, 1) / 0.06) * (r >= R0) * 0.5
    I = (rim + inner + outer) * np.clip((0.99 - r) / 0.08, 0, 1)
    rgb = np.dstack([np.ones_like(I), 0.93 + 0.07 * rim, 0.80 + 0.2 * np.clip(rim, 0, 1)])
    put('fx_ring', resize(np.dstack([rgb, np.clip(I, 0, 1)]), 256, 256))

    # big-win rays: uneven blades of light from the centre (rotate slowly, two copies counter-rotating)
    w = 512; x, y = grid(w, w); r = np.hypot(x - w / 2, y - w / 2) / (w / 2); th = np.arctan2(y - w / 2, x - w / 2)
    u = (th + np.pi) / (2 * np.pi)
    a1 = np.asarray(Image.fromarray(tile_noise(8, 96, 2, seed=11, base=2, persistence=0.6)[2:3]).resize((1024, 1), Image.BICUBIC))[0]; a2 = tile_noise(8, 1024, 3, seed=12, base=2)[5]
    blades = smooth(a1[(u * 1023).astype(np.int32)], 0.40, 0.85)
    length = 0.55 + 0.45 * a2[(u * 1023).astype(np.int32)]
    I = blades * np.clip(1 - r / length, 0, 1) ** 1.3 * smooth(r, 0.02, 0.16) + np.exp(-(r / 0.12) ** 2) * 0.5
    I *= np.clip((0.99 - r) / 0.1, 0, 1)
    rgb = gradient_map(np.clip(0.50 + 0.5 * (1 - r) ** 1.5 * blades, 0, 1), FLAME_STOPS)
    put('fx_bigwin_rays', np.dstack([rgb, np.clip(I * 0.95, 0, 1)]))

    # moonlight shaft: source at the left centre, widening, streaked along its length, dying toward the far end
    w, h = 512, 128; x, y = grid(w, h); u = x / w; v = (y - h / 2) / (h / 2)
    half = 0.30 + 0.66 * u
    vv = v / half
    st = tile_noise(64, 8, 4, seed=21, base=8, persistence=0.6)[:, 2]     # streaks across the width, constant along the shaft
    si = np.clip(((vv * 0.5 + 0.5) * 63), 0, 63).astype(np.int32)
    streak = 0.55 + 0.75 * st[si]
    dust = 0.85 + 0.3 * tile_noise(h, w, 4, seed=22, base=3)
    I = np.clip(1 - np.abs(vv), 0, 1) ** 1.2 * streak * dust * smooth(u, 0.0, 0.05) * np.clip(1 - u, 0, 1) ** 0.8 * np.clip((1 - np.abs(v)) / 0.08, 0, 1)
    put('fx_ray', add_rgba((0.72, 0.84, 1.0), np.clip(I * 0.75, 0, 1)))

    # fog / haze tile (tiles both ways; scroll two copies at different speeds; tint to the scene)
    f = tile_noise(256, 256, 5, seed=31, base=2, persistence=0.5)
    f = smooth(f, 0.30, 0.95) * 0.6
    put('fx_fog', np.dstack([np.full((256, 256, 3), 1.0, np.float32) * np.array([0.80, 0.86, 1.0], np.float32), f]))

    # anticipation heat column: 200 px core, licks of flame at the foot, shimmering streaks up five rows
    w, h = 256, 1024; x, y = grid(w, h); u = (x - w / 2) / 100.0; v = 1 - y / h
    A = stretched(h, w, 51, 3, 5, sy=4); B = stretched(h, w, 52, 8, 4, sy=4)
    prof = np.clip(1 - np.abs(u) ** 2.6, 0, 1) * np.clip((1.28 - np.abs(u)) / 0.3, 0, 1)
    edge = np.exp(-((np.abs(u) - 0.93) / 0.07) ** 2) * 0.55                              # hot seams along the column edges
    T = prof * (0.22 + 0.50 * (1 - v) ** 1.6) + (A - 0.5) * 0.35 * prof + (B - 0.5) * 0.2 * prof + edge * (1 - v) ** 0.8 * (0.5 + A)
    foot = np.clip(1 - v / 0.14, 0, 1) ** 1.5 * prof * (0.5 + 0.9 * B)
    T = (T + foot * 0.75) * smooth(v, 0.0, 0.012) * np.clip((1 - v) / 0.12, 0, 1)
    T *= np.clip((1.28 - np.abs(u)) / 0.25, 0, 1)
    rgb = gradient_map(np.clip(0.30 + T * 0.75, 0, 1), FLAME_STOPS)
    put('fx_heat_column', np.dstack([rgb, np.clip(T * 0.95, 0, 1)]))

# ---------------------------------------------------------------- burst (ADD, 12 frames, 30 fps)
def burst(n=12, size=256, seed=7):
    S = 2; w = size * S
    rng = np.random.default_rng(seed)
    x, y = grid(w, w); cx = cy = w / 2
    dx, dy = x - cx, y - cy
    r = np.hypot(dx, dy); th = np.arctan2(dy, dx)
    u = (th + np.pi) / (2 * np.pi)
    lob = tile_noise(8, 1024, 4, seed=seed, base=2, persistence=0.6)[3][(u * 1023).astype(np.int32)]
    N1 = tile_noise(w, w, 5, seed=seed + 1, base=4, persistence=0.6); N2 = tile_noise(w, w, 4, seed=seed + 2, base=9)
    Rmax = 0.47 * w
    # sparks
    P = [(rng.uniform(0, 2 * np.pi), rng.uniform(0.45, 1.05), rng.uniform(0.5, 1.0), rng.uniform(0.6, 1.6)) for _ in range(34)]
    out = []
    for i in range(n):
        t = (i + 0.6) / n
        R = Rmax * (1 - (1 - t) ** 2.6) * (0.72 + 0.4 * lob)
        # the turbulence is carried outward with the flame
        sc = 0.45 + 0.55 * (1 - (1 - t) ** 2.6)
        xs = (cx + dx / sc * 0.6).astype(np.int32) % w; ys = (cy + dy / sc * 0.6 - t * 30 * S).astype(np.int32) % w
        turb = N1[ys, xs] * 0.65 + N2[ys, xs] * 0.35
        rn = r / np.maximum(R, 1)
        body = np.clip(1 - rn ** 2.4, 0, 1)
        heat = (1 - t) ** 1.15
        hole = np.clip(1 - rn / 0.62, 0, 1) * t ** 1.4 * 1.5                         # burns out from the middle: a torn ring of fire
        T = body * (0.30 + 0.95 * heat) + (turb - 0.5) * (0.35 + 1.7 * t) * (body > 0) - hole - t ** 2.2 * 0.55
        if i == 0:
            T += np.exp(-(r / (0.16 * w)) ** 2) * 0.8
        T = np.clip(T, 0, 1.3) * np.clip((0.49 * w - r) / (0.05 * w), 0, 1)
        T = T * 0.9 + blur(T, 5 * S) * 0.3
        rgba = fire_add(T, 1.1)
        # sparks: short streaks flying out, slowing, cooling
        sp = np.zeros((w, w), np.float32)
        for (a, spd, life, sz) in P:
            tl = t / life
            if tl >= 1:
                continue
            d1 = (1 - (1 - tl) ** 2.2) * spd * Rmax * 1.05
            d0 = max(0.0, d1 - (1 - tl) ** 1.5 * 26 * S * spd)
            for q in np.linspace(0, 1, 7):
                d = d0 + (d1 - d0) * q
                px, py = cx + d * math.cos(a), cy + d * math.sin(a) - 8 * S * tl
                rr = (1.3 + 1.2 * q) * sz * S * 0.8
                x0, x1, y0, y1 = int(px - 4 * rr), int(px + 4 * rr) + 1, int(py - 4 * rr), int(py + 4 * rr) + 1
                if x0 < 0 or y0 < 0 or x1 >= w or y1 >= w:
                    continue
                sp[y0:y1, x0:x1] += np.exp(-((x[y0:y1, x0:x1] - px) ** 2 + (y[y0:y1, x0:x1] - py) ** 2) / (rr * rr)) * (0.25 + 0.75 * q) * (1 - tl) ** 0.8
        sp = np.clip(sp, 0, 1)
        sc_rgb = gradient_map(np.clip(0.5 + sp * 0.5, 0, 1), FLAME_STOPS)
        a = np.clip(rgba[..., 3] + sp, 0, 1)
        rgb = (rgba[..., :3] * rgba[..., 3:] + sc_rgb * sp[..., None]) / np.maximum(rgba[..., 3:] + sp[..., None], 1e-4)
        out.append(resize(np.dstack([np.clip(rgb, 0, 1), a]), size, size))
    return out


if want('burst'):
    fr = burst()
    for i, f in enumerate(fr):
        put('fx_burst_%02d' % i, f)
    strip(fr, os.path.join(OUT, '_strip_burst.png'), cols=6)

# ---------------------------------------------------------------- fire wipe edge (8 frames, tiles horizontally)
if want('wipe'):
    fr = flame_frames(8, 256, 192, S=2, seed=23, wide=True, base_frac=0.80)
    res = []
    for f in fr:
        h = f.shape[0]
        yy = (np.mgrid[0:h, 0:256][0] / h).astype(np.float32)
        body = smooth(yy, 0.66, 0.90)[..., None]                   # below the flame line: solid, so the sheet behind is covered
        hot = np.array([1.0, 0.93, 0.70, 1.0], np.float32)
        f = f * (1 - body) + hot * body
        res.append(f)
    for i, f in enumerate(res):
        put('fx_wipe_%02d' % i, f)
    strip(res, os.path.join(OUT, '_strip_wipe.png'), cols=4)
print('fx_misc done')
