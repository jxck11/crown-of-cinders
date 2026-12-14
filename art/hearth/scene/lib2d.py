"""numpy/PIL helpers shared by the scene post, fx and packing scripts."""
import numpy as np
from PIL import Image


def load(path):
    """PNG (8/16 bit) -> float32 RGBA or RGB in 0..1"""
    im = Image.open(path)
    a = np.asarray(im)
    if a.dtype == np.uint16:
        return a.astype(np.float32) / 65535.0
    return a.astype(np.float32) / 255.0


def save(a, path, **kw):
    a = np.clip(a, 0, 1)
    im = Image.fromarray((a * 255 + 0.5).astype(np.uint8))
    im.save(path, **kw)
    return im


def to_img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))


def _box1d(a, r, axis):
    if r < 1:
        return a
    a = np.moveaxis(a, axis, 0)
    n = a.shape[0]
    pad = np.concatenate([np.repeat(a[:1], r + 1, 0), a, np.repeat(a[-1:], r, 0)], 0)
    c = np.cumsum(pad, 0, dtype=np.float64)
    out = (c[2 * r + 1:2 * r + 1 + n] - c[:n]) / (2 * r + 1)
    return np.moveaxis(out.astype(np.float32), 0, axis)


def blur(a, sigma, wrap=False):
    """approximate gaussian (3 box passes). a: HxW or HxWxC float"""
    if sigma <= 0.3:
        return a
    # big blurs: work at reduced resolution
    if sigma > 12 and not wrap:
        f = int(min(8, sigma // 6))
        h, w = a.shape[:2]
        if a.ndim == 2:
            small = np.asarray(Image.fromarray(a).resize((max(1, w // f), max(1, h // f)), Image.BILINEAR))
            small = blur(small, sigma / f)
            return np.asarray(Image.fromarray(small).resize((w, h), Image.BICUBIC))
        return np.dstack([blur(a[..., i], sigma) for i in range(a.shape[2])])
    r = max(1, int(round(sigma * 0.92)))
    out = a.astype(np.float32)
    if wrap:
        p = 3 * r + 2
        out = np.pad(out, [(p, p), (p, p)] + [(0, 0)] * (a.ndim - 2), mode='wrap')
    for _ in range(3):
        out = _box1d(_box1d(out, r, 0), r, 1)
    if wrap:
        out = out[p:-p, p:-p]
    return out


def resize(a, w, h, method=Image.LANCZOS):
    if a.ndim == 2:
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((w, h), method))
    return np.dstack([np.asarray(Image.fromarray(a[..., i].astype(np.float32)).resize((w, h), method)) for i in range(a.shape[2])])


def lum(rgb):
    return rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tile_noise(n, m, octaves=5, seed=0, base=4, persistence=0.55):
    """seamlessly tileable fbm value noise, n rows x m cols"""
    rng = np.random.default_rng(seed)
    out = np.zeros((n, m), np.float32)
    amp = 1.0
    tot = 0
    for o in range(octaves):
        ky = base * 2 ** o
        kx = max(1, int(round(ky * m / n)))
        g = rng.random((ky, kx)).astype(np.float32)
        g = np.pad(g, ((2, 2), (2, 2)), mode='wrap')
        big = np.asarray(Image.fromarray(g).resize(((kx + 4) * (m // kx + 1), (ky + 4) * (n // ky + 1)), Image.BICUBIC))
        sy, sx = big.shape[0] / (ky + 4), big.shape[1] / (kx + 4)
        y0, x0 = int(round(2 * sy)), int(round(2 * sx))
        crop = big[y0:y0 + int(round(ky * sy)), x0:x0 + int(round(kx * sx))]
        crop = np.asarray(Image.fromarray(crop).resize((m, n), Image.BILINEAR))
        out += crop * amp
        tot += amp
        amp *= persistence
    out /= tot
    return (out - out.min()) / (out.max() - out.min() + 1e-9)


FIRE_STOPS = [(0.0, (0, 0, 0)), (0.18, (0.35, 0.02, 0.0)), (0.38, (0.85, 0.12, 0.0)), (0.6, (1.0, 0.42, 0.03)),
              (0.8, (1.0, 0.75, 0.22)), (1.0, (1.0, 0.97, 0.82))]


def gradient_map(v, stops=FIRE_STOPS):
    v = np.clip(v, 0, 1)
    xs = np.array([s[0] for s in stops], np.float32)
    out = np.zeros(v.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(v, xs, np.array([s[1][c] for s in stops], np.float32))
    return out
