"""forge.py: 2D shape -> forged-relief authoring for the Hearth UI kit.

Shapes are drawn as anti-aliased masks, stacked into a height field with bevel profiles and
painted with materials (iron, gold, stone, bone, steel, ember).  The result (height, normal,
base colour, metal/rough, emission, alpha maps) is saved to a folder that rsheet.py loads into
Blender and renders with Cycles (real geometry, sun shadows, reflections, emissive light).
All public coordinates are FINAL pixels; arrays are held at SS x that ("authored" resolution).
"""
import os, json, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SS = 2          # authored px per final px
AA = 2          # extra supersampling while rasterising masks
FONTS = os.environ.get('HEARTH_FONTS', '/home/user/crown-of-cinders/art/hearth/ui/fonts')
_rng = np.random.default_rng(11)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def fbm(h, w, base=8, octs=5, gain=0.55, seed=0, aniso=(1, 1)):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octs):
        kx = max(2, int(base * 2 ** o * aniso[0] * w / max(w, h))); ky = max(2, int(base * 2 ** o * aniso[1] * h / max(w, h)))
        if kx > w or ky > h:
            break
        t = cv2.resize(r.random((ky, kx), dtype=np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        out += t * amp; tot += amp; amp *= gain
    out /= tot
    lo, hi = np.percentile(out[::7, ::7], (1, 99))
    return np.clip((out - lo) / (hi - lo + 1e-6), 0, 1)


_fcache = {}


def font(name, size, wght=None):
    """font spec: (file, final px size, weight or None)"""
    return (name, float(size), wght)


def load_font(spec, k=1.0):
    name, size, wght = spec
    key = (name, int(round(size * k)), wght)
    if key not in _fcache:
        f = ImageFont.truetype(os.path.join(FONTS, name), key[1])
        if wght is not None:
            f.set_variation_by_axes([wght])
        _fcache[key] = f
    return _fcache[key]


def text_width(txt, spec, features=None, tracking=0.0):
    f = load_font(spec, 4.0)
    return sum(f.getlength(c, features=features) for c in txt) / 4.0 + tracking * (len(txt) - 1) if tracking else f.getlength(txt, features=features) / 4.0


class Canvas:
    def __init__(s, W, H, seed=1):
        s.W, s.H = W, H
        s.w, s.h = W * SS, H * SS
        s.Hm = np.zeros((s.h, s.w), np.float32)      # height, final px units
        s.A = np.zeros((s.h, s.w), np.float32)
        s.Wt = {}                                    # material weights
        s.E = np.zeros((s.h, s.w, 3), np.float32)    # emission (linear, 0..1+)
        s.tint = np.ones((s.h, s.w, 3), np.float32)  # base colour multiplier
        s.frames = {}
        s.seed = seed

    # ------------------------------------------------------------ mask drawing
    def _pil(s):
        im = Image.new('L', (s.w * AA, s.h * AA), 0)
        return im, ImageDraw.Draw(im), SS * AA

    def _fin(s, im):
        a = np.asarray(im, np.float32) / 255
        return cv2.resize(a, (s.w, s.h), interpolation=cv2.INTER_AREA)

    def blank(s):
        return np.zeros((s.h, s.w), np.float32)

    def poly(s, pts):
        im, d, k = s._pil(); d.polygon([(x * k, y * k) for x, y in pts], fill=255); return s._fin(im)

    def polys(s, plist):
        im, d, k = s._pil()
        for pts in plist:
            d.polygon([(x * k, y * k) for x, y in pts], fill=255)
        return s._fin(im)

    def ellipse(s, cx, cy, rx, ry=None):
        ry = rx if ry is None else ry
        im, d, k = s._pil(); d.ellipse([(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k], fill=255); return s._fin(im)

    circle = ellipse

    def ring(s, cx, cy, r, width):
        return s.ellipse(cx, cy, r + width / 2) * (1 - s.ellipse(cx, cy, r - width / 2))

    def rrect(s, x0, y0, x1, y1, r=0):
        im, d, k = s._pil()
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        d.rounded_rectangle([x0 * k, y0 * k, x1 * k, y1 * k], radius=r * k, fill=255); return s._fin(im)

    def chamf(s, x0, y0, x1, y1, c):
        """rectangle with 45-degree chamfered corners (forged plate)"""
        return s.poly([(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)])

    def line(s, pts, width, cap=True):
        im, d, k = s._pil()
        P = [(x * k, y * k) for x, y in pts]
        d.line(P, fill=255, width=int(round(width * k)), joint='curve')
        if cap:
            r = width * k / 2
            for (x, y) in (P[0], P[-1]):
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        return s._fin(im)

    def arc(s, cx, cy, r, a0, a1, width, cap=True, n=72):
        """annular sector; angles in degrees, 0 = +x (right), clockwise on screen (y down)"""
        ro, ri = r + width / 2, r - width / 2
        A = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        pts = [(cx + ro * math.cos(a), cy + ro * math.sin(a)) for a in A] + [(cx + ri * math.cos(a), cy + ri * math.sin(a)) for a in reversed(A)]
        im, d, k = s._pil()
        d.polygon([(x * k, y * k) for x, y in pts], fill=255)
        if cap:
            for a in (A[0], A[-1]):
                x, y = (cx + r * math.cos(a)) * k, (cy + r * math.sin(a)) * k; rr = width * k / 2
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=255)
        return s._fin(im)

    def text(s, txt, f, x, y, anchor='ls', features=None, tracking=0.0, size=None):
        """f: font spec from font(); tracking in final px."""
        im, d, k = s._pil()
        fk = load_font(f, k)
        if tracking:
            # manual layout
            total = sum(fk.getlength(c, features=features) for c in txt) + tracking * k * (len(txt) - 1)
            ha = anchor[0]
            x0 = x * k - (total / 2 if ha == 'm' else total if ha == 'r' else 0)
            for c in txt:
                d.text((x0, y * k), c, font=fk, fill=255, anchor='l' + anchor[1], features=features)
                x0 += fk.getlength(c, features=features) + tracking * k
        else:
            d.text((x * k, y * k), txt, font=fk, fill=255, anchor=anchor, features=features)
        return s._fin(im)

    def texts(s, items, features=None):
        """many strings into one mask: items = [(txt, fontspec, x, y, anchor)]"""
        im, d, k = s._pil()
        for txt, f, x, y, anchor in items:
            d.text((x * k, y * k), txt, font=load_font(f, k), fill=255, anchor=anchor, features=features)
        return s._fin(im)

    def image_mask(s, im, x, y):
        """paste an 'L' PIL image whose pixels are FINAL px at x,y"""
        m = np.zeros((s.H, s.W), np.float32)
        a = np.asarray(im, np.float32) / 255
        m[y:y + a.shape[0], x:x + a.shape[1]] = a[:s.H - y, :s.W - x]
        return cv2.resize(m, (s.w, s.h), interpolation=cv2.INTER_LINEAR)

    # ------------------------------------------------------------ mask ops
    @staticmethod
    def union(*ms):
        out = ms[0]
        for m in ms[1:]:
            out = np.maximum(out, m)
        return out

    @staticmethod
    def sub(a, b):
        return a * (1 - b)

    @staticmethod
    def edt(m):
        """distance (final px) from each inside pixel to the outside"""
        return cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE) / SS

    def offset(s, m, d):
        """grow (d>0) or shrink (d<0) with round corners; d in final px"""
        if d >= 0:
            dist = cv2.distanceTransform((m <= 0.5).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE) / SS
            return np.clip((d - dist) * SS + 0.5, 0, 1)
        dist = s.edt(m)
        return np.clip((dist + d) * SS + 0.5, 0, 1)

    @staticmethod
    def soften(m, r):
        b = cv2.GaussianBlur(m, (0, 0), r * SS)
        return np.clip((b - 0.5) * (r * SS) * 0.9 + 0.5, 0, 1)

    # ------------------------------------------------------------ relief
    @staticmethod
    def profile(t, shape):
        if shape == 'chamfer':
            return t
        if shape == 'round':
            return np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))
        if shape == 'cove':
            return 1 - np.sqrt(np.clip(1 - t ** 2, 0, 1))
        if shape == 'ease':
            return t * t * (3 - 2 * t)
        if shape == 'step':      # chamfer, flat land, second chamfer
            return np.where(t < 0.4, t / 0.4 * 0.6, np.where(t < 0.6, 0.6, 0.6 + (t - 0.6) / 0.4 * 0.4))
        raise ValueError(shape)

    def setmat(s, m, mat):
        for k in s.Wt:
            s.Wt[k] *= (1 - m)
        if mat not in s.Wt:
            s.Wt[mat] = np.zeros((s.h, s.w), np.float32)
        s.Wt[mat] += m

    def add(s, m, h, bevel, mat=None, shape='round', dome=0.0, dome_k=None, alpha=True):
        d = s.edt(m)
        t = np.clip(d / max(bevel, 1e-3), 0, 1)
        hh = h * s.profile(t, shape)
        if dome:
            k = dome_k or max(d.max() * 0.6, 1e-3)
            hh = hh + dome * (1 - np.exp(-d / k)) * (m > 0.5)
        s.Hm += hh
        if mat:
            s.setmat(m, mat)
        if alpha:
            s.A = np.maximum(s.A, m)
        return d

    def cut(s, m, depth, bevel, mat=None, shape='round'):
        d = s.edt(m)
        t = np.clip(d / max(bevel, 1e-3), 0, 1)
        s.Hm -= depth * s.profile(t, shape)
        if mat:
            s.setmat(m, mat)
        return d

    def emit(s, m, color, strength=1.0):
        s.E += m[..., None] * np.asarray(color, np.float32) * strength

    def heat(s, m, lo=0.0, hi=1.0, strength=1.0, seed=3, scale=24):
        """ember emission inside mask: hotter toward the middle of the stroke, noisy"""
        d = s.edt(m); mx = max(d.max(), 1e-3)
        n = fbm(s.h, s.w, scale, 4, seed=seed)
        t = np.clip(lo + (hi - lo) * (0.35 + 0.65 * np.clip(d / (mx * 0.7), 0, 1)) * (0.55 + 0.6 * n), 0, 1)
        s.E += hot_ramp(t) * (m * strength)[..., None]

    def frame(s, name, x, y, w, h, **meta):
        s.frames[name] = dict(x=int(x), y=int(y), w=int(w), h=int(h), **meta)

    # ------------------------------------------------------------ bake PBR maps
    def bake(s, out, emit_strength=6.0, key=None):
        os.makedirs(out, exist_ok=True)
        h, w = s.h, s.w
        Hs = s.Hm
        mx = max(h, w) / SS
        n_lo = fbm(h, w, max(2, mx / 240), 5, seed=s.seed + 1)
        n_mid = fbm(h, w, max(4, mx / 22), 4, seed=s.seed + 2)
        n_hi = fbm(h, w, max(8, mx / 4), 3, seed=s.seed + 3)
        scr = fbm(h, w, max(8, mx / 3), 2, seed=s.seed + 4, aniso=(0.04, 1))     # horizontal-ish scratches
        # cells for hammered dents
        dents = cv2.GaussianBlur((np.random.default_rng(s.seed + 5).random((h, w), dtype=np.float32) > 0.9985).astype(np.float32), (0, 0), 5 * SS)
        dents = dents / (dents.max() + 1e-6)
        curv = Hs - cv2.GaussianBlur(Hs, (0, 0), 1.6 * SS)
        cav = cv2.GaussianBlur(Hs, (0, 0), 5 * SS) - Hs
        edge = sstep(0.12, 0.7, curv) * (0.45 + 0.75 * n_mid)
        pit = sstep(0.25, 1.6, cav) * (0.5 + 0.7 * n_lo)
        base = np.zeros((h, w, 3), np.float32); metal = np.zeros((h, w), np.float32); rough = np.zeros((h, w), np.float32)
        micro = np.zeros((h, w), np.float32)

        def L(a, b, t):
            return np.asarray(a, np.float32) + (np.asarray(b, np.float32) - np.asarray(a, np.float32)) * t[..., None]

        for name, Wm in s.Wt.items():
            if Wm.max() <= 0:
                continue
            fam = name.split('.')[0]
            if fam == 'iron':
                b = L((0.020, 0.019, 0.023), (0.085, 0.066, 0.055), sstep(0.3, 0.75, n_lo) * 0.7 + n_hi * 0.3)
                b = L3(b, (0.50, 0.45, 0.39), np.clip(edge * 0.9, 0, 1))
                b = L3(b, (0.012, 0.01, 0.01), np.clip(pit * 0.7, 0, 1))
                m_ = np.ones((h, w), np.float32)
                r = 0.34 + 0.3 * n_lo + 0.12 * n_hi - 0.16 * edge + 0.2 * pit
                mi = -dents * 1.1 + (n_mid - 0.5) * 0.5 + (n_hi - 0.5) * 0.22
            elif fam == 'steel':
                b = L((0.42, 0.40, 0.37), (0.62, 0.58, 0.52), n_lo * 0.6 + scr * 0.4)
                b = L3(b, (0.85, 0.8, 0.72), np.clip(edge, 0, 1))
                b = L3(b, (0.05, 0.04, 0.035), np.clip(pit * 0.8, 0, 1))
                m_ = np.ones((h, w), np.float32)
                r = 0.26 + 0.2 * n_lo + 0.12 * scr - 0.1 * edge + 0.3 * pit
                mi = (n_mid - 0.5) * 0.3 + (scr - 0.5) * 0.15
            elif fam == 'gold':
                b = L((1.0, 0.60, 0.19), (0.92, 0.44, 0.11), n_lo)
                soot = np.clip(sstep(0.62, 0.9, n_lo * 0.6 + n_mid * 0.4) * 0.6 + pit * 0.9, 0, 1) * (1 - np.clip(edge * 1.5, 0, 1))
                b = L3(b, (0.07, 0.035, 0.018), soot * 0.85)
                b = L3(b, (1.0, 0.84, 0.52), np.clip(edge * 0.8, 0, 1))
                m_ = np.ones((h, w), np.float32)
                r = 0.2 + 0.16 * n_lo + 0.08 * n_hi + 0.35 * soot - 0.08 * edge
                mi = (n_mid - 0.5) * 0.35 + (n_hi - 0.5) * 0.12 - dents * 0.5
            elif fam == 'palegold':       # brighter, cleaner gold for numerals
                b = L((1.0, 0.72, 0.3), (1.0, 0.58, 0.18), n_lo)
                b = L3(b, (0.2, 0.08, 0.02), np.clip(pit * 0.7, 0, 1))
                b = L3(b, (1.0, 0.9, 0.62), np.clip(edge * 0.8, 0, 1))
                m_ = np.ones((h, w), np.float32)
                r = 0.16 + 0.12 * n_lo + 0.05 * n_hi
                mi = (n_mid - 0.5) * 0.2
            elif fam == 'stone':
                b = L((0.009, 0.010, 0.014), (0.028, 0.031, 0.040), n_lo * 0.5 + n_mid * 0.3 + n_hi * 0.2)
                b = L3(b, (0.11, 0.12, 0.14), np.clip(edge * 0.7, 0, 1))
                b = L3(b, (0.012, 0.012, 0.014), np.clip(pit * 0.8, 0, 1))
                m_ = np.zeros((h, w), np.float32)
                r = 0.78 + 0.15 * n_mid
                mi = (n_mid - 0.5) * 1.3 + (n_hi - 0.5) * 0.7 - sstep(0.72, 0.8, n_mid) * 0.9
            elif fam == 'bone':
                b = L((0.60, 0.50, 0.36), (0.47, 0.38, 0.26), n_lo * 0.6 + n_mid * 0.4)
                b = L3(b, (0.85, 0.77, 0.62), np.clip(edge * 0.6, 0, 1))
                b = L3(b, (0.16, 0.09, 0.05), np.clip(pit * 0.9, 0, 1))
                m_ = np.full((h, w), 0.0, np.float32)
                r = 0.42 + 0.2 * n_mid
                mi = (n_mid - 0.5) * 0.3 + (n_hi - 0.5) * 0.15
            elif fam == 'ember':          # scorched bed under emission
                b = L((0.02, 0.004, 0.0), (0.09, 0.012, 0.0), n_mid)
                m_ = np.zeros((h, w), np.float32); r = np.full((h, w), 0.85, np.float32)
                mi = (n_mid - 0.5) * 0.8
            elif fam == 'glass':          # glossy fire-opal cabochon (emission is painted by the caller)
                b = L((0.10, 0.008, 0.0), (0.2, 0.02, 0.0), n_lo)
                m_ = np.zeros((h, w), np.float32); r = np.full((h, w), 0.07, np.float32)
                mi = np.zeros((h, w), np.float32)
            elif fam == 'soot':
                b = L((0.006, 0.006, 0.007), (0.02, 0.018, 0.018), n_mid)
                m_ = np.zeros((h, w), np.float32); r = np.full((h, w), 0.9, np.float32)
                mi = (n_mid - 0.5) * 0.6 + (n_hi - 0.5) * 0.4
            else:
                raise ValueError(name)
            base += b * Wm[..., None]; metal += m_ * Wm; rough += np.clip(r, 0.05, 1) * Wm; micro += mi * Wm
        tot = sum(s.Wt.values()) if s.Wt else np.ones((h, w), np.float32)
        tot = np.maximum(tot, 1e-4)
        base = base / tot[..., None] * s.tint; metal /= tot; rough /= tot
        Hf = Hs + micro * s.micro_scale if hasattr(s, 'micro_scale') else Hs + micro
        # normal map (object space, +Z toward camera, image y down -> world y up)
        gx = cv2.Sobel(Hf, cv2.CV_32F, 1, 0, ksize=3) / 8 * SS
        gy = cv2.Sobel(Hf, cv2.CV_32F, 0, 1, ksize=3) / 8 * SS
        nx, ny, nz = -gx, gy, np.ones_like(gx)
        ln = np.sqrt(nx * nx + ny * ny + 1)
        nrm = np.dstack([nx / ln, ny / ln, nz / ln]) * 0.5 + 0.5
        A = np.clip(s.A, 0, 1)

        def srgb(x):
            x = np.clip(x, 0, 1)
            return np.where(x < 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)
        cv2.imwrite(os.path.join(out, 'base.png'), (np.dstack([srgb(base)[..., ::-1], A]) * 255 + 0.5).astype(np.uint8))
        cv2.imwrite(os.path.join(out, 'mr.png'), (np.dstack([np.zeros_like(metal), rough, metal]) * 255 + 0.5).astype(np.uint8))
        cv2.imwrite(os.path.join(out, 'nrm.png'), (nrm[..., ::-1] * 65535 + 0.5).astype(np.uint16))
        E = s.E
        emax = max(float(E.max()), 1e-6)
        cv2.imwrite(os.path.join(out, 'emit.png'), (srgb(E / emax)[..., ::-1] * 255 + 0.5).astype(np.uint8))
        # geometry height at final res
        Hg = cv2.resize(Hs, (s.W, s.H), interpolation=cv2.INTER_AREA)
        np.save(os.path.join(out, 'height.npy'), Hg.astype(np.float32))
        json.dump(dict(W=s.W, H=s.H, SS=SS, emit=emit_strength * emax, has_emit=bool(E.max() > 0), frames=s.frames), open(os.path.join(out, 'sheet.json'), 'w'), indent=1)
        return out


def L3(b, col, t):
    return b + (np.asarray(col, np.float32) - b) * t[..., None]


def hot_ramp(t):
    """0..1 heat -> linear RGB (deep red -> orange -> yellow-white)"""
    stops = np.array([0.0, 0.25, 0.5, 0.75, 1.0], np.float32)
    cols = np.array([(0.0, 0.0, 0.0), (0.55, 0.02, 0.0), (1.0, 0.16, 0.01), (1.0, 0.5, 0.06), (1.0, 0.85, 0.45)], np.float32)
    out = np.zeros(t.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(t, stops, cols[:, c])
    return out
