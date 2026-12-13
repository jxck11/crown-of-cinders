"""Effect sprites painted with noise and light maths instead of vector shapes: soft fire, a burst sequence,
a shock ring, lens flare, light rays, smoke, gem shards, spinning coins and the win frame.
usage: python fx.py <out png dir>"""
import math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/fx_png"
os.makedirs(OUT, exist_ok=True)
RNG = np.random.default_rng(7)

# fire colour by heat: clear, crimson, pink-red, orange, amber, pale, white
FIRE = np.array([[0, .88, .13, .29], [.18, .88, .13, .29], [.36, 1.0, .30, .22], [.55, 1.0, .48, .16],
                 [.74, 1.0, .72, .14], [.9, 1.0, .93, .62], [1.0, 1.0, .99, .92]], np.float32)


def ramp(t):
    t = np.clip(t, 0, 1)
    return np.dstack([np.interp(t, FIRE[:, 0], FIRE[:, c]) for c in (1, 2, 3)]).astype(np.float32)


def noise(shape, cells, seed=None):
    """Smooth noise that tiles in every direction; cells = number of lumps along each axis."""
    r = np.random.default_rng(seed) if seed is not None else RNG
    g = r.random(cells).astype(np.float32)
    z = [s / c for s, c in zip(shape, cells)]
    return ndi.zoom(g, z, order=3, mode="grid-wrap", grid_mode=True)[tuple(slice(0, s) for s in shape)]


def fbm(shape, base, octaves=4, seed=0):
    out = np.zeros(shape, np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        cells = tuple(min(s, b * 2 ** o) for s, b in zip(shape, base))
        out += amp * noise(shape, cells, seed + o); tot += amp; amp *= .5
    return out / tot


def save(name, rgb, a):
    img = np.dstack([np.clip(rgb, 0, 1), np.clip(a, 0, 1)])
    Image.fromarray((img * 255 + .5).astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".png"))


def grid(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return (x + .5) / w, (y + .5) / h


# ---- flame_0..7: a looping fire, 128x192, base at the bottom centre --------------------------------
def flames(frames=8, w=128, h=192, ss=2):
    W, H = w * ss, h * ss
    x, y = grid(W, H)
    period = H                                    # the noise scrolls one full tile over the loop
    n1 = fbm((period, W), (6, 4), 4, 11)
    n2 = fbm((period, W), (10, 7), 3, 23)
    warp = fbm((period, W), (4, 3), 3, 31)
    for f in range(frames):
        s = int(period * f / frames)
        a = np.roll(n1, -s, 0)[:H]; b = np.roll(n2, -2 * s, 0)[:H]; wv = np.roll(warp, -s, 0)[:H]
        up = 1 - y                                 # 0 at the base, 1 at the tip
        cx = .5 + (wv - .5) * .3 * up             # the tongue sways more towards the tip
        width = .44 * (1 - up) ** .8 * (.35 + 1.5 * up) ** .35 + .02
        width = np.where(up < .12, width * (up / .12) ** .5 + .02, width)
        d = np.abs(x - cx) / np.maximum(width, 1e-3)
        body = np.clip(1 - d, 0, 1)
        heat = body ** .9 * (1 - up ** 1.7) * (.55 + .9 * a) - up * .55 * b
        heat = np.clip(heat * 1.55, 0, 1)
        heat *= np.clip(up / .05, 0, 1) ** .4 * np.clip((1 - up) / .06, 0, 1)
        heat = ndi.gaussian_filter(heat, ss * .8)
        rgb = ramp(heat); al = np.clip(heat * 2.4, 0, 1) ** 1.1
        im = Image.fromarray((np.dstack([rgb, al]) * 255).astype(np.uint8), "RGBA").resize((w, h), Image.LANCZOS)
        im.save(os.path.join(OUT, f"flame_{f}.png"))


# ---- burst_0..11: a fireball that blooms, breaks up and leaves smoke, 192x192 ---------------------
def burst(frames=12, n=192, ss=2):
    N = n * ss
    x, y = grid(N, N)
    dx, dy = x - .5, y - .5
    r = np.hypot(dx, dy) * 2
    ang = np.arctan2(dy, dx)
    lump = fbm((N, N), (5, 5), 4, 41)
    fine = fbm((N, N), (12, 12), 3, 47)
    spokes = np.interp((ang + math.pi) / (2 * math.pi) * 64 % 64, np.arange(65), np.r_[RNG.random(64), 0]).astype(np.float32)
    spokes = ndi.gaussian_filter(spokes, ss * 2)
    for f in range(frames):
        t = f / (frames - 1)
        rad = .22 + .72 * (1 - (1 - t) ** 2.6)                     # fast bloom, slow finish
        edge = rad * (.82 + .3 * lump + .12 * spokes)
        core = np.clip((edge - r) / (.16 + .1 * t), 0, 1)
        hole = np.clip((r - (rad - .1) * (t - .4) * 1.5) / .35 + (fine - .5) * 1.6 * t, 0, 1) if t > .4 else 1.0
        heat = core * hole * (1.25 - 1.05 * t) * (.7 + .6 * fine)
        heat = np.clip(heat, 0, 1)
        # a few bright streaks thrown outward
        streak = np.clip(spokes - .72, 0, 1) * 3.2 * np.clip(1 - np.abs(r - rad * .95) / .22, 0, 1) * (1 - t) ** .6
        heat = np.clip(heat + streak, 0, 1)
        rgb = ramp(heat ** .85)
        # smoke takes over as the fire cools
        smoke_a = core * np.clip(t * 1.6 - .5, 0, 1) * (.35 + .5 * lump) * (1 - t) * 1.6
        al = np.clip(heat * 2.6, 0, 1)
        dark = np.array([.16, .11, .14], np.float32)
        rgb = rgb * al[..., None] + dark * (1 - al[..., None])
        al = np.clip(al + smoke_a * (1 - al), 0, 1) * np.clip((1 - r) / .08, 0, 1)
        im = Image.fromarray((np.dstack([np.clip(rgb, 0, 1), al]) * 255).astype(np.uint8), "RGBA").resize((n, n), Image.LANCZOS)
        im.save(os.path.join(OUT, f"burst_{f}.png"))


# ---- single sprites -------------------------------------------------------------------------------
def shock(n=256):
    x, y = grid(n, n); r = np.hypot(x - .5, y - .5) * 2
    ring = np.exp(-((r - .86) / .035) ** 2) + .45 * np.exp(-((r - .8) / .11) ** 2) * (r < .86)
    ring *= np.clip((1 - r) / .04, 0, 1)
    save("shock", ramp(.55 + .45 * np.clip(ring, 0, 1)), np.clip(ring, 0, 1))


def flare(n=256):
    x, y = grid(n, n); dx, dy = (x - .5) * 2, (y - .5) * 2
    r = np.hypot(dx, dy)
    core = np.exp(-(r / .11) ** 2) + .35 * np.exp(-(r / .34) ** 2)
    arm = lambda u, v, l, w: np.exp(-(np.abs(v) / w) ** 1.2) * np.clip(1 - np.abs(u) / l, 0, 1) ** 2.2
    d1, d2 = (dx + dy) / math.sqrt(2), (dx - dy) / math.sqrt(2)
    a = core + arm(dx, dy, .98, .022) + arm(dy, dx, .98, .022) + .5 * (arm(d1, d2, .5, .018) + arm(d2, d1, .5, .018))
    a = np.clip(a, 0, 1) * np.clip((1 - r) / .05, 0, 1)
    rgb = np.dstack([np.ones_like(a), .96 - .1 * (1 - a), .82 - .3 * (1 - a)])
    save("flare", rgb, a)


def rays(n=512):
    x, y = grid(n, n); dx, dy = x - .5, y - .5
    r = np.hypot(dx, dy) * 2; ang = (np.arctan2(dy, dx) + math.pi) / (2 * math.pi)
    k = 720
    prof = ndi.gaussian_filter1d(RNG.random(k).astype(np.float32) ** 2.2, 3, mode="wrap")
    prof += .6 * ndi.gaussian_filter1d((RNG.random(k) > .93).astype(np.float32), 5, mode="wrap") * 6
    prof = prof / prof.max()
    v = np.interp(ang * k, np.arange(k + 1), np.r_[prof, prof[0]]).astype(np.float32)
    a = v * np.clip(1 - r, 0, 1) ** 1.25 * np.clip(r / .12, 0, 1) + .5 * np.exp(-(r / .2) ** 2)
    a = np.clip(a * 1.25, 0, 1)
    save("rays", ramp(.62 + .38 * a), a)


def puff(n=128):
    x, y = grid(n, n); r = np.hypot(x - .5, y - .5) * 2
    lump = fbm((n, n), (4, 4), 4, 61)
    a = np.clip((.82 + .5 * (lump - .5) - r) / .5, 0, 1) ** 1.3 * (.55 + .45 * fbm((n, n), (8, 8), 3, 67))
    shade = .8 + .2 * np.clip(.5 - (y - .5) * 1.2, 0, 1)
    save("puff", np.dstack([shade] * 3), a * .9)


def shard(n=48, ss=4):
    from PIL import ImageDraw
    N = n * ss
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    p = [(N * .5, N * .04), (N * .92, N * .62), (N * .38, N * .96), (N * .08, N * .48)]
    m = (N * .46, N * .5)
    for (a, b), c in zip(zip(p, p[1:] + p[:1]), (255, 178, 120, 222)):
        d.polygon([a, b, m], fill=(c, c, c, 255))
    d.line(p + p[:1], fill=(255, 255, 255, 255), width=ss)
    im.resize((n, n), Image.LANCZOS).save(os.path.join(OUT, "shard.png"))


def win_frame(n=192):
    x, y = grid(n, n); px, py = np.abs(x - .5) * 2, np.abs(y - .5) * 2
    half, rad = .74, .2
    qx, qy = np.maximum(px - (half - rad), 0), np.maximum(py - (half - rad), 0)
    sd = np.hypot(qx, qy) - rad + np.minimum(np.maximum(px - (half - rad), py - (half - rad)), 0)   # distance to the rounded square
    line = np.exp(-(sd / .028) ** 2)
    glow = np.exp(-(np.abs(sd) / .12) ** 1.4) * .7
    inner = np.clip(1 + sd / .5, 0, 1) ** 3 * (sd < 0) * .28
    heat = np.clip(line + glow * .8, 0, 1)
    a = np.clip(line + glow + inner, 0, 1) * np.clip((1 - np.maximum(px, py)) / .04, 0, 1)
    save("win_frame", ramp(.5 + .5 * heat), a)


def coins(frames=8, n=96, ss=4):
    """A gold coin turning about its upright axis. Lit as a bevelled disc, then squeezed sideways."""
    N = n * ss
    x, y = grid(N, N); dx, dy = (x - .5) * 2, (y - .5) * 2
    r = np.hypot(dx, dy)
    R = .9
    disc = r < R
    h = np.where(r > R - .16, np.sqrt(np.clip(1 - ((r - (R - .16)) / .16) ** 2, 0, 1)) * .16, .16)
    h = np.where(r < R - .2, .11 + .0 * r, h)
    # a crown stamped on the face
    cx = np.abs(dx)
    crown = (dy < .3) & (dy > -.34 + cx * .0) & (cx < .44) & ((dy > .12) | (dy > -.34 + np.abs((cx % .22) - .11) * 3.2))
    h = h + ndi.gaussian_filter(crown.astype(np.float32), ss * 1.5) * .05 * (r < R - .22)
    h = ndi.gaussian_filter(h, ss * .8) * N * .5
    gy, gx = np.gradient(h)
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1); nx, ny = -gx * nz, -gy * nz
    for f in range(frames):
        t = f / frames * math.pi                       # half a turn, the two faces look the same
        c = abs(math.cos(t)); c = max(c, .12)
        lx = -.45 + .9 * (f / frames)                  # the light slides across as it turns
        l = np.array([lx, -.6, .65]); l /= np.linalg.norm(l)
        diff = np.clip(nx * l[0] + ny * l[1] + nz * l[2], 0, 1)
        hv = l + np.array([0, 0, 1]); hv /= np.linalg.norm(hv)
        sp = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0, 1) ** 40
        base = np.array([1.0, .74, .16], np.float32) * (.38 + .82 * diff[..., None]) + sp[..., None] * np.array([1, .95, .75], np.float32) * .9
        base = np.where((r > R - .05)[..., None], base * .55, base)
        al = ndi.gaussian_filter(disc.astype(np.float32), ss * .5)
        img = Image.fromarray((np.dstack([np.clip(base, 0, 1), al]) * 255).astype(np.uint8), "RGBA")
        wpx = max(2, int(n * c))
        face = img.resize((wpx, n), Image.LANCZOS)
        out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        if c < .98:                                    # the coin's edge shows as it turns away
            edge_w = int(n * .1 * (1 - c)) + 1
            edge = Image.new("RGBA", (wpx, n), (0, 0, 0, 0))
            edge.paste((150, 86, 14, 255), (0, 0, wpx, n), face.split()[3])
            out.paste(edge, ((n - wpx) // 2 + edge_w, 0), edge)
        out.paste(face, ((n - wpx) // 2, 0), face)
        out.save(os.path.join(OUT, f"coin_{f}.png"))


def fog(n=512):
    """Drifting smoke for the hall: tiles in both directions, white with soft alpha so it can be tinted."""
    a = fbm((n, n), (3, 3), 5, 71)
    b = fbm((n, n), (6, 6), 4, 79)
    v = np.clip((a * .75 + b * .25 - .36) / .42, 0, 1) ** 1.5
    save("fog", np.ones((n, n, 3), np.float32), v * .85)


fog(); flames(); burst(); shock(); flare(); rays(); puff(); shard(); win_frame(); coins()
print("fx written to", OUT)
