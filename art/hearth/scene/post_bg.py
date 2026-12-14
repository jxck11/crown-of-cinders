"""Grade a raw hall render into a game background.
usage: python post_bg.py <base|feature> <in.png> <out.png> [calm=1]
"""
import sys, numpy as np
from PIL import Image
from lib2d import *

mode, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
calm = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
a = load(src)[..., :3]
H, W = a.shape[:2]
k = W / 2048.0
rng = np.random.default_rng(3)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
u, v = xx / W, yy / H

L = lum(a)
warm = smooth(a[..., 0] - a[..., 2], 0.03, 0.22)             # fire-lit mask

if mode == 'base':
    # cold world: pull everything that is not fire toward a desaturated blue-grey
    grey = L[..., None] * np.array([0.86, 0.97, 1.16], np.float32)
    cold = a * 0.55 + grey * 0.45
    hot = np.clip(a * np.array([1.12, 0.94, 0.72], np.float32), 0, 1)
    hotL = lum(hot)[..., None]
    hot = np.clip(hotL + (hot - hotL) * 1.45, 0, 1)           # fire is the only saturated colour
    out = cold * (1 - warm[..., None]) + hot * warm[..., None]
    out = np.clip(out, 0, 1) ** 1.12                           # deepen
    out = out * 1.18
else:
    # roaring hearth: map tone through a fire palette, keep some of the rendered colour
    Lc = np.clip(L * 1.25, 0, 1) ** 0.92
    stops = [(0.0, (0.012, 0.004, 0.010)), (0.15, (0.13, 0.016, 0.012)), (0.38, (0.50, 0.075, 0.015)), (0.62, (0.90, 0.30, 0.04)),
             (0.82, (1.0, 0.62, 0.16)), (1.0, (1.0, 0.93, 0.66))]
    gm = gradient_map(Lc, stops)
    out = gm * 0.62 + a * np.array([1.1, 0.8, 0.62], np.float32) * 0.5
    # a breath of cold left in the far shadows so the orange has something to burn against
    shadow = (1 - smooth(L, 0.02, 0.22)) * 0.10
    out += shadow[..., None] * np.array([0.02, 0.07, 0.2], np.float32)

# bloom
bright = np.clip(out - 0.62, 0, 1) * 2.2
bl = blur(bright, 6 * k) * 0.45 + blur(bright, 22 * k) * 0.4 + blur(bright, 70 * k) * 0.35
out = 1 - (1 - np.clip(out, 0, 1)) * (1 - np.clip(bl, 0, 1))

# contrast curve
out = np.clip(out, 0, 1)
out = out * out * (3 - 2 * out) * 0.55 + out * 0.45

# vignette + calm centre (the board sits there)
r = np.hypot((u - 0.5) * 1.0, (v - 0.5) * 1.0)
vig = 1 - 0.55 * smooth(r, 0.38, 0.78)
out *= vig[..., None]
cx = np.exp(-(((u - 0.5) / 0.27) ** 2 + ((v - 0.53) / 0.24) ** 2) ** 1.5)
out *= (1 - 0.42 * calm * cx)[..., None]
soft = blur(out, 5 * k)
cm = (cx * 0.5 * calm)[..., None]
out = out * (1 - cm) + soft * cm

# fine grain so gradients do not band after webp
out += (rng.random((H, W, 1)).astype(np.float32) - 0.5) * 0.012
save(out, dst)
print('saved', dst)
