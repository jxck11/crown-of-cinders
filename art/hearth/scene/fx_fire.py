"""Simulated fire flipbooks: looping flame, burst, smoke puff, tileable fire-wipe edge.
usage: python fx_fire.py <flame|burst|smoke|wipe|all> <outdir>
Frames are written as RGBA PNG (straight alpha; colour is fire on transparent, usable with ADD or NORMAL blend).
"""
import sys, os, numpy as np
from PIL import Image
from lib2d import *
from fluid import Fluid

what, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

FLAME_STOPS = [(0.0, (0.25, 0.0, 0.0)), (0.12, (0.62, 0.04, 0.0)), (0.3, (1.0, 0.24, 0.01)), (0.52, (1.0, 0.52, 0.06)),
               (0.74, (1.0, 0.80, 0.30)), (1.0, (1.0, 0.97, 0.80))]


def fire_rgba(T, lo=0.06, hi=0.9, gamma=0.85, alpha_gain=1.25, soot=None):
    t = np.clip((T - lo) / (hi - lo), 0, 1) ** gamma
    rgb = gradient_map(t, FLAME_STOPS)
    a = np.clip(smooth(T, lo, lo + 0.22) * alpha_gain * (0.45 + 0.55 * t), 0, 1)
    return np.dstack([rgb, a])


def down(a, w, h):
    return resize(a, w, h, Image.LANCZOS)


def save_rgba(a, path):
    a = np.clip(a, 0, 1)
    Image.fromarray((a * 255 + 0.5).astype(np.uint8), 'RGBA').save(path)


def loop_blend(frames, n):
    """frames: 2n frames -> n looping frames by crossfading the second half into the first."""
    out = []
    for i in range(n):
        w = i / n
        out.append(frames[i] * w + frames[i + n] * (1 - w))
    return out


TURB = float(os.environ.get('TURB', '0.8')); PULL = float(os.environ.get('PULL', '0.02')); COOL = float(os.environ.get('COOL', '1.3'))


def sim_flame(n=24, W=192, H=256, S=2, seed=1, width=0.105, wipe=False, vort=0.35):
    w, h = W * S, int(H * 1.3) * S
    fl = Fluid(w, h, seed=seed, vort=vort)
    T = np.zeros((h, w), np.float32)
    rng = np.random.default_rng(seed)
    nz = [tile_noise(h, w, 4, seed=seed + i, base=4 if not wipe else 3) for i in range(3)]
    X, Y = fl.X, fl.Y
    base_y = h - 30 * S
    cx = w / 2
    frames = []
    sub = 5
    dt = 1.0
    warm = 110
    total = warm + 2 * n * sub
    for it in range(total):
        ph = it * 0.9 * S
        n0 = np.roll(nz[0], (int(-ph * 1.3), int(ph * 0.31)), (0, 1))
        n1 = np.roll(nz[1], (int(-ph * 0.7), int(-ph * 0.23)), (0, 1))
        n2 = np.roll(nz[2], (int(-ph * 2.1), int(ph * 0.11)), (0, 1))
        if wipe:
            # a wall of fire along the whole (tileable) width, ragged by noise
            src = np.exp(-((Y - base_y) / (9 * S)) ** 2) * (0.35 + 1.1 * smooth(n0, 0.3, 0.75))
            below = (Y > base_y).astype(np.float32)
            src = np.maximum(src, below * (0.7 + 0.3 * n1))
        else:
            # a bed of fire: several flickering tongues side by side, wide at the base
            src = np.zeros_like(T)
            for q, off in enumerate((-0.62, 0.0, 0.62, -0.3, 0.33)):
                fl_q = 0.35 + 0.9 * smooth(nz[q % 3][(7 + 31 * q) % h, (it * (3 + q)) % w], 0.25, 0.8)
                wd = width * w * (0.42 if q < 3 else 0.3)
                src += np.exp(-((X - cx - off * width * w) / wd) ** 2 - ((Y - base_y) / (7 * S)) ** 2) * fl_q
            src *= (0.55 + 0.75 * smooth(n0, 0.25, 0.75))
        T = np.maximum(T, np.clip(src * 1.25, 0, 1.25))
        # forces: buoyancy + turbulent kicks where it is hot
        fl.v -= dt * 0.55 * S * T
        sm = np.clip(src, 0, 1)
        fl.v = fl.v * (1 - 0.5 * sm) + (-5.0 * S) * 0.5 * sm
        hot = smooth(T, 0.05, 0.5)
        fl.u += dt * (1.3 if wipe else TURB) * S * (n1 - 0.5) * hot
        fl.v += dt * 0.6 * S * (n2 - 0.5) * hot
        if not wipe:
            fl.u -= dt * PULL * (X - cx) * hot / S * np.clip((base_y - Y) / (40.0 * S), 0.2, 1.6)            # entrainment pulls the flame together into a tip
        fl.u *= 0.97; fl.v *= 0.97
        T = fl.step(dt, {'T': T})['T']
        yn = (base_y - Y) / (h * 0.75)
        cool = (0.006 + 0.022 * np.clip(yn, 0, 1) ** 1.5 + 0.016 * smooth(0.5 - n0, 0.0, 0.2)) * (1.0 if wipe else COOL)
        T = np.clip(T * (1 - 0.010) - cool * dt, 0, 1.3)
        T *= fl.edge
        if it >= warm and (it - warm) % sub == sub - 1:
            frames.append(T.copy())
    frames = loop_blend(frames, n)
    out = []
    for Tf in frames:
        crop = Tf[h - H * S - (14 * S if not wipe else 0):h - (14 * S if not wipe else 0)] if not wipe else Tf[base_y - int(H * S * 0.86):base_y + int(H * S * 0.14)]
        Tb = crop + blur(crop, 6 * S) * 0.35                    # inner glow
        rgba = fire_rgba(Tb, lo=0.07, hi=1.05)
        if wipe:
            # solid char body under the flame edge so the strip can cover the screen below it
            hh = crop.shape[0]
            yy = np.mgrid[0:hh, 0:w][0] / hh
            body = smooth(yy, 0.80, 0.97)[..., None]
            char = np.array([0.075, 0.012, 0.004, 1.0], np.float32)
            rgba = rgba * (1 - body) + char * body
            rgba[..., 3] = np.maximum(rgba[..., 3], body[..., 0])
        out.append(down(rgba, W, H))
    return out


def sim_burst(n=16, W=256, S=2, seed=5):
    w = h = int(W * 1.25) * S
    fl = Fluid(w, h, seed=seed, vort=0.4)
    rng = np.random.default_rng(seed)
    X, Y = fl.X, fl.Y
    cx, cy = w / 2, h / 2 + 6 * S
    R = np.hypot(X - cx, Y - cy)
    ang = np.arctan2(Y - cy, X - cx)
    nz = [tile_noise(h, w, 5, seed=seed + i, base=3) for i in range(3)]
    lobes = 0.75 + 0.5 * nz[0]
    T = np.zeros((h, w), np.float32)
    Sm = np.zeros((h, w), np.float32)        # smoke left behind
    frames = []
    sub = 4
    for it in range(n * sub):
        t = it / (n * sub)
        div = None
        if it < 10:
            core = np.exp(-(R / (20 * S * lobes)) ** 2)
            T = np.maximum(T, core * 1.3)
            div = core * 1.7 * (1 - it / 10)
        fl.v -= 0.05 * S * T
        hot = smooth(T, 0.04, 0.4)
        fl.u += 0.5 * S * (np.roll(nz[1], it * 3, 0) - 0.5) * hot
        fl.v += 0.5 * S * (np.roll(nz[2], it * 3, 1) - 0.5) * hot
        fl.u *= 0.965; fl.v *= 0.965
        Sm = np.maximum(Sm, T * 0.8)
        r = fl.step(1.0, {'T': T, 'S': Sm}, div)
        T, Sm = r['T'], r['S']
        cool = 0.004 + 0.035 * t * t + 0.02 * (nz[0] < 0.42) * t
        T = np.clip(T * (1 - 0.015 - 0.05 * t) - cool, 0, 1.4)
        Sm = Sm * (1 - 0.03 - 0.07 * t)
        if it % sub == sub - 1:
            frames.append((T.copy(), Sm.copy()))
    out = []
    for i, (Tf, Sf) in enumerate(frames):
        Tb = Tf + blur(Tf, 7 * S) * 0.45
        rgba = fire_rgba(Tb, lo=0.05, hi=1.0, gamma=0.75, alpha_gain=1.4)
        # dark red smoke remnant, only where no flame
        sa = np.clip(smooth(Sf, 0.05, 0.6) * 0.5 * (1 - rgba[..., 3]), 0, 1)
        sm = np.dstack([np.full_like(sa, 0.32), np.full_like(sa, 0.05), np.full_like(sa, 0.02), sa])
        a = rgba[..., 3:] + sm[..., 3:] * (1 - rgba[..., 3:])
        rgb = (rgba[..., :3] * rgba[..., 3:] + sm[..., :3] * sm[..., 3:] * (1 - rgba[..., 3:])) / np.maximum(a, 1e-4)
        full = np.dstack([rgb, a])
        m = (w - W * S) // 2
        out.append(down(full[m:m + W * S, m:m + W * S], W, W))
    return out


def sim_smoke(n=14, W=160, S=2, seed=9):
    w = h = int(W * 1.3) * S
    fl = Fluid(w, h, seed=seed, vort=0.25)
    X, Y = fl.X, fl.Y
    cx, cy = w / 2, h * 0.6
    R = np.hypot(X - cx, Y - cy)
    nz = [tile_noise(h, w, 5, seed=seed + i, base=3) for i in range(3)]
    D = np.zeros((h, w), np.float32)
    frames = []
    sub = 5
    for it in range(n * sub):
        t = it / (n * sub)
        div = None
        if it < 12:
            core = np.exp(-(R / (22 * S * (0.7 + 0.6 * nz[0]))) ** 2)
            D = np.maximum(D, core)
            div = core * 0.9 * (1 - it / 12)
        fl.v -= 0.018 * S * D
        m = smooth(D, 0.03, 0.4)
        fl.u += 0.22 * S * (np.roll(nz[1], it * 2, 0) - 0.5) * m
        fl.v += 0.22 * S * (np.roll(nz[2], it * 2, 1) - 0.5) * m
        fl.u *= 0.97; fl.v *= 0.97
        D = fl.step(1.0, {'D': D}, div)['D']
        D = np.clip(D * (1 - 0.006 - 0.02 * t) - 0.002 * t, 0, 1)
        if it % sub == sub - 1:
            frames.append(D.copy())
    out = []
    for i, Df in enumerate(frames):
        t = i / (len(frames) - 1)
        a = smooth(Df, 0.04, 0.7) * (0.85 - 0.25 * t)
        # lit from top-left: fake shading from the density gradient
        gy, gx = np.gradient(blur(Df, 3 * S))
        light = np.clip(0.5 + (gx + gy) * -9.0, 0, 1)
        v = 0.16 + 0.34 * light
        rgb = np.dstack([v * 0.92, v * 0.95, v * 1.04])
        full = np.dstack([rgb, a])
        m = (w - W * S) // 2
        out.append(down(full[m:m + W * S, m:m + W * S], W, W))
    return out


def strip(frames, path, cols=8, bg=(8, 8, 12)):
    h, w = frames[0].shape[:2]
    rows = (len(frames) + cols - 1) // cols
    sh = Image.new('RGB', (cols * w, rows * h), bg)
    for i, f in enumerate(frames):
        im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8), 'RGBA')
        sh.paste(im, ((i % cols) * w, (i // cols) * h), im)
    sh.save(path)


jobs = ['flame', 'burst', 'smoke', 'wipe'] if what == 'all' else [what]
for j in jobs:
    if j == 'flame':
        fr = sim_flame(24, 128, 192, S=int(os.environ.get('S', '2')), width=float(os.environ.get('WIDTH', '0.2')), vort=float(os.environ.get('VORT', '0.25')))
        nm = 'fx_flame_%02d'
    elif j == 'burst':
        fr = sim_burst(12, 256)
        nm = 'fx_burst_%02d'
    elif j == 'smoke':
        fr = sim_smoke(14, 160)
        nm = 'fx_smoke_%02d'
    elif j == 'wipe':
        fr = sim_flame(12, 384, 192, S=1, seed=21, wipe=True)
        nm = 'fx_wipe_%02d'
    for i, f in enumerate(fr):
        save_rgba(f, os.path.join(OUT, (nm % i) + '.png'))
    strip(fr, os.path.join(OUT, '_strip_%s.png' % j), cols=8 if j != 'wipe' else 4)
    print('done', j, len(fr))
