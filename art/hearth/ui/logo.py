"""logo.py: CROWN OF CINDERS lockups (stacked + wide).  usage: logo.py <stacked|wide> <scale> <outdir> [flat.png]"""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from forge import *
import forge

FEAT = ['ss01', 'lnum', 'tnum']
INL = 27
GOTH = ['lnum', 'tnum']
GF = 'GrenzeGotisch.ttf'


def glyph_run(C, txt, size, x, base, wght=900, tracking=0, feats=FEAT, scales=None, dy=None, anchor='l', gothic=(), thorns=''):
    """returns list of (char, mask, x0, x1); per-letter scale (about the baseline) and y offset"""
    out = []; cur = x
    widths = []
    for i, ch in enumerate(txt):
        sc = scales[i] if scales else 1.0
        widths.append(text_width(ch, font(GF, size * sc, wght), GOTH if i in gothic else feats))
    total = sum(widths) + tracking * (len(txt) - 1)
    if anchor == 'm':
        cur = x - total / 2
    for i, ch in enumerate(txt):
        sc = scales[i] if scales else 1.0
        f = font(GF, size * sc, wght)
        m = C.text(ch, f, cur, base + (dy[i] if dy else 0), 'ls', features=GOTH if i in gothic else feats)
        if ch in thorns:
            # forged thorn on the left of the first stem at mid cap-height
            yy = base - size * sc * 0.33
            row = m[int(yy * SS)]
            xs_ = np.nonzero(row > 0.5)[0]
            if len(xs_):
                xl = xs_[0] / SS; t = size * 0.035
                m = np.maximum(m, C.poly([(xl + t * 0.6, yy - t * 1.5), (xl - t * 1.25, yy), (xl + t * 0.6, yy + t * 1.5)]))
        out.append((ch, m, cur, cur + widths[i]))
        cur += widths[i] + tracking
    return out, cur


def warp(C, m, fn):
    """fn(X, Y) -> (srcX, srcY) in final px"""
    yy, xx = np.mgrid[0:C.h, 0:C.w].astype(np.float32)
    sx, sy = fn(xx / SS, yy / SS)
    return cv2.remap(m, (sx * SS).astype(np.float32), (sy * SS).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)


def crown_shape(C, cx, cy, w, h):
    """5-point crown, blade spikes with diamond finials; cx,cy = centre of the band's bottom edge"""
    bw, bh = w, h * 0.24
    tips = [(-0.58, 0.70), (-0.28, 0.84), (0, 1.0), (0.28, 0.84), (0.58, 0.70)]
    P = [(cx - bw / 2, cy), (cx - bw / 2, cy - bh)]
    n = 10
    for i, (tx, th) in enumerate(tips):
        P.append((cx + tx * w, cy - th * h))
        if i < 4:
            x0, y0 = tips[i]; x1, y1 = tips[i + 1]
            vx = (x0 + x1) / 2; vy = 0.34
            for j in range(1, n):          # concave valley between spikes
                t = j / n
                xx = x0 + (x1 - x0) * t
                yy = (y0 if t < 0.5 else y1) + (vy - (y0 if t < 0.5 else y1)) * (1 - abs(2 * t - 1) ** 1.9)
                P.append((cx + xx * w, cy - yy * h))
    P += [(cx + bw / 2, cy - bh), (cx + bw / 2, cy)]
    body = C.poly(P)
    band = C.chamf(cx - bw / 2 - w * 0.03, cy - bh, cx + bw / 2 + w * 0.03, cy + h * 0.02, h * 0.04)
    balls = C.blank()
    for tx, th in tips:
        r = h * (0.075 if tx else 0.095)
        x, y = cx + tx * w, cy - th * h - r * 0.4
        balls = np.maximum(balls, C.poly([(x, y - r * 1.35), (x + r, y), (x, y + r * 1.1), (x - r, y)]))
    gems = [(cx + gx * w, cy - bh * 0.5, h * (0.07 if gx else 0.085)) for gx in (-0.34, -0.17, 0, 0.17, 0.34)]
    return dict(body=body, band=band, balls=balls, gems=gems, bh=bh)


def cracks_mask(C, seed, density, width, amp=1.0):
    """voronoi-edge crack network mask (authored res)"""
    r = np.random.default_rng(seed)
    n = int(density)
    pts = np.column_stack([r.uniform(0, C.w, n), r.uniform(0, C.h, n)]).astype(np.float32)
    sub = cv2.Subdiv2D((0, 0, C.w, C.h))
    for p in pts:
        sub.insert((float(p[0]), float(p[1])))
    facets, _ = sub.getVoronoiFacetList([])
    im = np.zeros((C.h, C.w), np.uint8)
    for f in facets:
        f = np.round(f).astype(np.int32)
        # jitter edges a bit for a natural crack
        cv2.polylines(im, [f], True, 255, max(1, int(round(width * SS))), cv2.LINE_AA)
    m = im.astype(np.float32) / 255
    # wobble
    nx = (fbm(C.h, C.w, 30, 3, seed=seed + 1) - 0.5) * 14 * SS * amp; ny = (fbm(C.h, C.w, 30, 3, seed=seed + 2) - 0.5) * 14 * SS * amp
    yy, xx = np.mgrid[0:C.h, 0:C.w].astype(np.float32)
    return cv2.remap(m, (xx + nx).astype(np.float32), (yy + ny).astype(np.float32), cv2.INTER_LINEAR)


GI = (0,)


def build(kind, k, out, flat=None):
    if kind == 'stacked':
        W, H = int(1600 * k), int(1040 * k)
    else:
        W, H = int(3120 * k), int(560 * k)
    C = Canvas(W, H, seed=7)
    U = lambda v: v * k
    cx = W / 2
    if kind == 'stacked':
        # ---------------- CROWN (arched, big initial)
        size1 = U(400)
        base1 = U(520)
        run, _ = glyph_run(C, 'CROWN', size1, cx, base1, tracking=U(-6), scales=[1.32, 1, 1, 1, 1], dy=[U(46), 0, 0, 0, 0], anchor='m', gothic=GI, thorns='RN')
        crown_word = C.union(*[m for _, m, _, _ in run])
        ox = (run[2][2] + run[2][3]) / 2          # centre of the O
        size2 = U(330)
        base2 = U(900)
        run2, _ = glyph_run(C, 'CINDERS', size2, cx, base2, tracking=U(-4), scales=[1.3, 1, 1, 1, 1, 1, 1.0], dy=[U(40), 0, 0, 0, 0, 0, 0], anchor='m', gothic=GI, thorns='INDER')
        cinders = C.union(*[m for _, m, _, _ in run2])
        arch = U(46)
        hw = W * 0.45
        crown_word = warp(C, crown_word, lambda X, Y: (X, Y - arch * ((X - cx) / hw) ** 2 * np.clip((base1 + U(60) - Y) / U(300), 0, 1.2)))
        cinders = warp(C, cinders, lambda X, Y: (X, Y + arch * 0.8 * ((X - cx) / hw) ** 2 * np.clip((Y - (base2 - U(260))) / U(260), 0, 1.2)))
        # ---------------- OF banner
        by = (base1 + (base2 - U(330 * 0.64))) / 2 + U(6)
        bh_ = U(34)
        ofm = C.text('OF', font(GF, U(84), 900), cx + U(60), by + U(27), 'ms', features=FEAT, tracking=U(8))
        ofc = cx + U(60)
        bar_l = C.poly([(ofc - U(520), by), (ofc - U(120), by - bh_ * 0.4), (ofc - U(96), by), (ofc - U(120), by + bh_ * 0.4)])
        bar_r = C.poly([(ofc + U(520), by), (ofc + U(120), by - bh_ * 0.4), (ofc + U(96), by), (ofc + U(120), by + bh_ * 0.4)])
        ofplate = C.poly([(ofc - U(100), by), (ofc - U(72), by - U(46)), (ofc + U(72), by - U(46)), (ofc + U(100), by), (ofc + U(72), by + U(46)), (ofc + U(72), by + U(46)), (ofc - U(72), by + U(46))])
        # ---------------- crown device on the O
        cr = crown_shape(C, ox, base1 - U(400 * 0.66) - U(4), U(215), U(190))
    else:
        size1 = U(330); base = U(425)
        run, endx = glyph_run(C, 'CROWN', size1, U(70), base, tracking=U(-4), scales=[1.3, 1, 1, 1, 1], dy=[U(40), 0, 0, 0, 0])
        crown_word = C.union(*[m for _, m, _, _ in run])
        ox = (run[2][2] + run[2][3]) / 2
        ofx = endx + U(95)
        by = base - U(105)
        ofm = C.text('OF', font(GF, U(96), 900), ofx, by + U(32), 'ms', features=FEAT, tracking=U(8))
        run2, _ = glyph_run(C, 'CINDERS', size1, ofx + U(95), base, tracking=U(-4), scales=[1.3, 1, 1, 1, 1, 1, 1], dy=[U(40), 0, 0, 0, 0, 0, 0])
        cinders = C.union(*[m for _, m, _, _ in run2])
        bar_l = C.blank(); bar_r = C.blank(); ofc = ofx
        ofplate = C.poly([(ofc - U(100), by), (ofc - U(72), by - U(46)), (ofc + U(72), by - U(46)), (ofc + U(100), by), (ofc + U(72), by + U(46)), (ofc - U(72), by + U(46))])
        cr = crown_shape(C, ox, base - U(330 * 0.66) - U(18), U(140), U(120))

    letters = C.union(crown_word, cinders)
    device = C.union(cr['body'], cr['band'], cr['balls'])
    # ---------------- cinders burning away: crack network + break-up toward the right
    X = (np.mgrid[0:C.h, 0:C.w][1] / SS).astype(np.float32)
    Yc = (np.mgrid[0:C.h, 0:C.w][0] / SS).astype(np.float32)
    x0c, x1c = run2[0][2], run2[-1][3]
    burn = np.clip((X - (x0c + (x1c - x0c) * 0.30)) / ((x1c - x0c) * 0.70), 0, 1)       # 0 left .. 1 right end
    n1 = fbm(C.h, C.w, 14, 4, seed=21)
    v1 = fbm(C.h, C.w, 9, 4, seed=31); v2 = fbm(C.h, C.w, 16, 4, seed=32)
    vein = np.maximum(1 - sstep(0.0, 0.045, np.abs(v1 - 0.5)), (1 - sstep(0.0, 0.03, np.abs(v2 - 0.5))) * 0.8)
    amount = sstep(0.1, 0.7, burn + (n1 - 0.5) * 0.35)
    crack_w = np.clip(vein * amount * 1.3, 0, 1) * cinders
    bite = np.zeros_like(crack_w)
    cinders_solid = cinders
    letters = C.union(crown_word, cinders_solid)

    # ---------------- build relief
    body = C.union(letters, device, cinders)
    backing = C.union(C.offset(body, U(19)), C.offset(ofplate, U(8)), C.offset(bar_l, U(7)), C.offset(bar_r, U(7)))
    C.add(backing, U(10), U(6), 'iron', 'chamfer')
    rim = C.sub(C.offset(backing, -U(3.5)), C.offset(backing, -U(8.5))); C.add(rim, U(3.5), U(2.5), 'gold', 'round', alpha=False)
    C.add(C.union(C.offset(body, U(9)), ofplate), U(9), U(6), 'iron', 'chamfer')
    for bar in (bar_l, bar_r):
        if bar.max() > 0:
            C.add(bar, U(7), U(6), 'gold', 'chamfer')
            gr = C.offset(bar, -U(5)); C.cut(gr, U(4), U(2), 'ember'); C.heat(gr, 0.35, 0.8, 0.8, seed=2)
    C.cut(C.offset(ofplate, -U(8)), U(5), U(4), 'soot', 'chamfer')
    # faces
    C.add(crown_word, U(24), U(14), 'gold', 'round', dome=U(8))
    C.add(cinders_solid, U(24), U(14), 'gold.c', 'round', dome=U(8))
    C.add(ofm, U(9), U(5), 'gold', 'round', dome=U(2))
    # ember-lit engraved inline: sooty groove with a hot core
    for word, lo in ((crown_word, 0.45), (cinders_solid, 0.55)):
        inl = C.offset(word, -U(INL))
        C.cut(inl, U(9), U(4), 'soot', 'round')
        core = C.offset(word, -U(INL + 2.5))
        C.setmat(core, 'ember'); C.heat(core, lo, 0.85, 1.0, seed=4, scale=30)
    # cracks through CINDERS
    C.cut((crack_w > 0.35).astype(np.float32), U(6), U(2.5), None, 'round')
    C.setmat(np.clip(crack_w * 2.5, 0, 1), 'soot')
    cw2 = sstep(0.45, 0.9, crack_w); C.E += hot_ramp(np.clip(cw2 * (0.6 + 0.4 * burn), 0, 1)) * (cw2 * 1.2)[..., None]
    # heated base of CINDERS: dull red heat rising from the baseline
    b2 = base2 if kind == 'stacked' else base
    hg = np.clip((Yc - (b2 - U(120))) / U(130), 0, 1) ** 1.6 * cinders * (0.6 + 0.6 * n1)
    C.E += hot_ramp(np.clip(hg * 0.6, 0, 1)) * (hg * 0.55)[..., None]
    # scorch: darken the gold of CINDERS toward the right/bottom
    sc_ = np.clip(burn * 0.75 + (n1 - 0.5) * 0.5, 0, 1) * cinders
    C.tint *= (1 - 0.6 * sc_)[..., None]
    # bitten area: glowing coal bed on the backing
    C.setmat(bite * 0.9, 'ember'); C.E += hot_ramp(np.clip(bite * (0.35 + 0.5 * n1), 0, 1)) * (bite * 0.6)[..., None]
    for word, yb, sz in ((crown_word, base1 if kind == 'stacked' else base, size1), (cinders, base2 if kind == 'stacked' else base, size2 if kind == 'stacked' else size1)):
        g_ = np.clip((yb - Yc) / (sz * 0.66), 0, 1)
        C.tint *= (1 - word[..., None] * (1 - (0.62 + 0.5 * g_))[..., None] * np.array([0.6, 1.0, 1.3], np.float32))
    # ---------------- crown device
    C.add(cr['body'], U(16), U(9), 'gold', 'chamfer', dome=U(4))
    C.add(cr['balls'], U(9), U(8), 'gold', 'round')
    C.add(cr['band'], U(10), U(5), 'gold', 'round')
    bandin = C.offset(cr['band'], -U(7)); C.cut(bandin, U(5), U(3), 'iron')
    for gx, gy, gr in cr['gems']:
        g = C.poly([(gx, gy - gr * 1.15), (gx + gr, gy), (gx, gy + gr * 1.15), (gx - gr, gy)])
        C.add(g, U(9), gr, 'ember', 'round'); C.heat(g, 0.75, 1.0, 1.3, seed=8)
    # loose cinders flying off the right end
    r = np.random.default_rng(3)
    for i in range(int(26)):
        t = r.random()
        px = x1c - U(60) + t * U(150) + r.normal(0, U(14)); py = (base2 if kind == 'stacked' else base) - U(40) - t * U(330) * r.random() - r.random() * U(200)
        rad = U(r.uniform(5, 15)) * (1 - 0.6 * t)
        if not (0 < px < W - U(16) and U(12) < py < H):
            continue
        ang = r.uniform(0, 6.28); n = r.integers(4, 7)
        pts = [(px + rad * r.uniform(0.6, 1.2) * math.cos(ang + j * 6.28 / n), py + rad * r.uniform(0.6, 1.2) * math.sin(ang + j * 6.28 / n)) for j in range(n)]
        pm = C.poly(pts)
        C.add(pm, rad * 0.9, rad * 0.7, 'iron' if r.random() < 0.45 else 'ember', 'round')
        if r.random() < 0.75:
            C.heat(pm, 0.5, 1.0, 1.0, seed=i)
    C.micro_scale = max(k, 0.5)
    C.frame('logo', 0, 0, W, H)
    if flat:
        vis = np.dstack([backing * 0.35 + letters * 0.5, backing * 0.3 + letters * 0.4 + device * 0.3, backing * 0.3 + crack_w])
        Image.fromarray((np.clip(vis, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS).save(flat)
    C.bake(out, emit_strength=1.0)


if __name__ == '__main__':
    build(sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
