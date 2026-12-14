"""Looping flame flipbook (procedural: upward-scrolling tileable turbulence, warped, shaped and eroded with height;
scroll distances are whole tiles per loop, so the loop is exact with no crossfade).
usage: python fx_flame.py <outdir> [n=24] [W=128] [H=192]
Also used for the fire-wipe edge strip (wide=True: tiles horizontally)."""
import sys, os, numpy as np
from PIL import Image
from lib2d import *

FLAME_STOPS = [(0.0, (0.20, 0.0, 0.0)), (0.10, (0.55, 0.03, 0.0)), (0.26, (0.95, 0.17, 0.01)), (0.46, (1.0, 0.42, 0.04)),
               (0.68, (1.0, 0.70, 0.18)), (0.86, (1.0, 0.90, 0.52)), (1.0, (1.0, 0.98, 0.86))]


def stretched(n, m, seed, base, octaves=5, sy=2, pers=0.55):
    a = tile_noise(n // sy, m, octaves, seed=seed, base=base, persistence=pers)
    return np.asarray(Image.fromarray(np.vstack([a, a[:2]])).resize((m, n + 2 * sy), Image.BICUBIC))[:n]


def flame_frames(n=24, W=128, H=192, S=2, seed=3, wide=False, base_frac=0.9, height=1.0):
    w, h = W * S, H * S
    P = h                                   # noise tile height = frame height
    A = stretched(P, w, seed, 3, 5, sy=3)             # big tongues
    B = stretched(P, w, seed + 1, 6, 5, sy=2)         # mid licks
    C = stretched(P, w, seed + 2, 12, 4, sy=2)        # fine fray
    Wn = stretched(P, w, seed + 3, 2, 3, sy=2)        # sideways warp
    Wn2 = stretched(P, w, seed + 4, 5, 3, sy=2)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    by = h * base_frac
    v = (by - yy) / (by * 0.97) / height     # 0 at the base, 1 at the top of the frame
    vc = np.clip(v, 0, 1.2)
    u = (xx - w / 2) / (w / 2)
    out = []
    for i in range(n):
        t = i / n
        s1 = int(round(t * P)); s2 = int(round(t * 2 * P)); s3 = int(round(t * 3 * P))
        a = np.roll(A, s1, 0); b = np.roll(B, s2, 0); c = np.roll(C, s3, 0)
        wn = np.roll(Wn, s1, 0); wn2 = np.roll(Wn2, s2, 0)
        # sideways displacement grows with height: the tongue wanders, the base stays put
        dx = ((wn - 0.5) * 0.55 * vc ** 1.1 + (wn2 - 0.5) * 0.2 * vc ** 0.8) * w / 2
        xs = np.clip(xx + dx, 0, w - 1).astype(np.int32)
        if wide:
            xs = (xx + dx).astype(np.int32) % w
        ys = yy.astype(np.int32)
        a = a[ys, xs]; b = b[ys, xs]; c = c[ys, xs]
        turb = a * 0.5 + b * 0.33 + c * 0.17
        if wide:
            body = np.ones_like(u)
            wob = 0.0
        else:
            uu = (xs - w / 2) / (w / 2)
            sway = 0.10 * np.sin(2 * np.pi * (t + 0.15)) * vc + 0.05 * np.sin(4 * np.pi * t + 1.0) * vc ** 2
            half = 0.62 * np.clip(1 - vc * 0.92, 0, 1) ** 0.95 + 0.03
            half *= 1 + 0.10 * np.sin(2 * np.pi * (2 * t + vc * 1.5))
            body = 1 - (np.abs(uu - sway) / half) ** 2.2
        hgt = 1 + 0.10 * np.sin(2 * np.pi * t) + 0.05 * np.sin(6 * np.pi * t + 2)
        ridge = 1 - np.abs(b * 2 - 1)                       # bright filaments inside the body
        T = body * 0.50 + 0.36 - (vc / hgt) ** 1.1 * 0.80 + (turb - 0.5) * (1.0 + 2.4 * vc) + (ridge - 0.5) * 0.30 * (0.3 + vc)
        # below the base line: fade out fast into a glowing bed
        below = np.clip((yy - by) / (h * (1 - base_frac)), 0, 1)
        T = T * (1 - below ** 0.7) - below * 0.25
        if not wide:
            T -= np.clip(np.abs(u) - 0.78, 0, 1) * 6
            T -= np.clip(0.06 - yy / h, 0, 1) * 14           # never touch the top edge
        T = np.clip(T, 0, 1.25)
        soft = blur(T, 5 * S)
        Tb = T * 0.9 + soft * 0.3
        tt = np.clip((Tb - 0.04) / 0.92, 0, 1) ** 1.25
        rgb = gradient_map(tt, FLAME_STOPS)
        alpha = np.clip(smooth(Tb, 0.03, 0.22) * (0.62 + 0.5 * tt) * 1.2, 0, 1)
        halo = np.clip(blur(T, 14 * S) * 0.55, 0, 1)        # soft red-orange halo around the body
        ha = halo * 0.55 * (1 - alpha)
        rgba = np.dstack([rgb * alpha[..., None] + np.array([1.0, 0.25, 0.03], np.float32) * ha[..., None], alpha + ha])
        rgba[..., :3] /= np.maximum(rgba[..., 3:], 1e-4)
        out.append(resize(np.clip(rgba, 0, 1), W, H, Image.LANCZOS))
    return out


def strip(frames, path, cols=8, bg=(8, 8, 12)):
    h, w = frames[0].shape[:2]
    rows = (len(frames) + cols - 1) // cols
    sh = Image.new('RGB', (cols * w, rows * h), bg)
    for i, f in enumerate(frames):
        im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8), 'RGBA')
        sh.paste(im, ((i % cols) * w, (i // cols) * h), im)
    sh.save(path)


if __name__ == '__main__':
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    fr = flame_frames(24, 128, 192)
    for i, f in enumerate(fr):
        Image.fromarray((np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'fx_flame_%02d.png' % i))
    strip(fr, os.path.join(OUT, '_strip_flame.png'))
    print('done flame', len(fr))
