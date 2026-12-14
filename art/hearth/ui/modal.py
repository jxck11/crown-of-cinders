"""modal.py: HTML modal kit pieces, buy-bonus cards, favicon, multiplier font re-cut.  usage: modal.py <kit|cards|icon|mult> <outroot>"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *
import kit, icons
from sheets import hexplate, gem, frame_plate, GF, FEAT, FONTSETS, style_mult
from words import feather


def button(C, x0, y0, w, h, st, primary):
    press = st == 'pressed'; dis = st == 'disabled'
    o = hexplate(C, x0 + 6, y0 + 8, x0 + w - 6, y0 + h - 8, 32)
    C.add(o, 11, 7, 'iron', 'chamfer')
    i1 = hexplate(C, x0 + 20, y0 + 20, x0 + w - 20, y0 + h - 20, 25)
    if not dis:
        C.add(C.sub(C.offset(i1, 4.5), i1), 3.5, 2.6, 'gold', 'round')
    C.cut(i1, 6, 4, 'soot', 'chamfer')
    i2 = C.offset(i1, -3)
    lit = primary and not dis
    C.add(i2, 3 if press else 7, 6, 'glass' if lit else 'stone', 'round', dome=0 if press else 3, dome_k=26)
    if lit:
        n = fbm(C.h, C.w, 30, 4, seed=int(x0 + y0))
        yy = np.mgrid[0:C.h, 0:C.w][0].astype(np.float32)
        v = np.clip((yy / SS - (y0 + 20)) / (h - 40), 0, 1)
        t = (0.4 + 0.36 * v ** 1.5) * (0.8 + 0.35 * n) * dict(idle=1.0, hover=1.28, pressed=0.78)[st]
        C.E += hot_ramp(np.clip(t, 0, 1)) * i2[..., None]
    elif not dis and st == 'hover':
        gl = C.sub(i1, C.offset(i1, -3)); C.setmat(gl, 'ember'); C.heat(gl, 0.5, 0.9, 1.0)
        C.tint *= (1 + 0.5 * i2)[..., None]
    if dis:
        C.tint *= (1 - 0.4 * o)[..., None]


def sheet_kit(out):
    C = Canvas(1500, 800, seed=31)
    # panel
    x0, y0, w = 0, 0, 480
    o = C.chamf(x0 + 8, y0 + 8, x0 + w - 8, y0 + w - 8, 40)
    inner = C.chamf(x0 + 28, y0 + 28, x0 + w - 28, y0 + w - 28, 30)
    frame_plate(C, o, inner, depth=7)
    for sx in (0, 1):
        for sy in (0, 1):
            gem(C, x0 + (52 if sx == 0 else w - 52), y0 + (52 if sy == 0 else w - 52), 8)
    C.frame('panel', x0, y0, w, w, slice=[120, 120, 120, 120], shadow=True, glow=True)
    # header band
    x0, y0, w, h = 490, 0, 640, 112
    o = hexplate(C, x0 + 6, y0 + 8, x0 + w - 6, y0 + h - 8, 44)
    i1 = hexplate(C, x0 + 24, y0 + 22, x0 + w - 24, y0 + h - 22, 34)
    frame_plate(C, o, i1, lit=True, field='soot')
    gem(C, x0 + 46, y0 + h / 2, 8); gem(C, x0 + w - 46, y0 + h / 2, 8)
    C.frame('header', x0, y0, w, h, slice=[120, 0, 120, 0], shadow=True, glow=True)
    # divider
    x0, y0, w = 490, 118, 640
    C.add(C.poly([(x0 + 10, y0 + 13), (x0 + w / 2, y0 + 9.5), (x0 + w - 10, y0 + 13), (x0 + w / 2, y0 + 16.5)]), 2.5, 2, 'gold', 'round')
    d_ = C.poly([(x0 + w / 2, y0 + 3), (x0 + w / 2 + 10, y0 + 13), (x0 + w / 2, y0 + 23), (x0 + w / 2 - 10, y0 + 13)])
    C.add(C.offset(d_, 2.5), 2, 2, 'iron', 'round'); C.add(d_, 4, 5, 'glass', 'round'); C.heat(d_, 0.7, 1.0, 1.2)
    C.frame('divider', x0, y0, w, 26, slice=[200, 0, 200, 0], glow=True)
    # list rows
    for i, act in enumerate([False, True]):
        x0, y0, w, h = 490 + i * 410, 150, 400, 96
        o = C.chamf(x0 + 4, y0 + 4, x0 + w - 4, y0 + h - 4, 14)
        C.add(o, 6, 4, 'iron', 'chamfer')
        i1 = C.chamf(x0 + 12, y0 + 12, x0 + w - 12, y0 + h - 12, 9)
        if act:
            C.add(C.sub(C.offset(i1, 3), i1), 2.5, 2, 'gold', 'round')
        C.cut(i1, 5, 3.5, 'stone' if not act else 'soot', 'chamfer')
        if act:
            gl = C.sub(i1, C.offset(i1, -3)); C.setmat(gl, 'ember'); C.heat(gl, 0.5, 0.95, 1.1)
        C.frame('row' + ('_active' if act else ''), x0, y0, w, h, slice=[28, 28, 28, 28], glow=act)
    # buttons
    for i, st in enumerate(['idle', 'hover', 'pressed', 'disabled']):
        bx, by = 490 + (i % 2) * 370, 260 + (i // 2) * 116
        button(C, bx, by, 360, 112, st, True)
        C.frame('btn_primary_' + st, bx, by, 360, 112, slice=[64, 0, 64, 0], shadow=True, glow=st != 'disabled')
        bx, by = i * 370, 494
        button(C, bx, by, 360, 112, st, False)
        C.frame('btn_secondary_' + st, bx, by, 360, 112, slice=[64, 0, 64, 0], shadow=True, glow=st == 'hover')
    # close button
    for i, st in enumerate(['idle', 'hover', 'pressed']):
        cx, cy = 1188 + i * 100, 48
        kit.oct_plate(C, cx, cy, 40, st)
        kit.icon(C, 'close', cx, cy + (1.5 if st == 'pressed' else 0), 17)
        C.frame('close_' + st, cx - 48, 0, 96, 96, shadow=True, glow=st == 'hover')
    # slider
    x0, y0, w, h = 0, 612, 400, 36
    o = C.rrect(x0 + 2, y0 + 4, x0 + w - 2, y0 + h - 4, 14); C.add(o, 6, 5, 'iron', 'round')
    ch = C.rrect(x0 + 10, y0 + 11, x0 + w - 10, y0 + h - 11, 7); C.cut(ch, 5, 3, 'soot', 'round')
    C.frame('slider_track', x0, y0, w, h, slice=[20, 0, 20, 0])
    y1 = 652
    f = C.rrect(x0 + 11, y1 + 12, x0 + w - 11, y1 + h - 12, 6); C.add(f, 3, 3, 'ember', 'round')
    n = fbm(C.h, C.w, 60, 4, seed=3); C.E += hot_ramp(np.clip(0.6 + 0.4 * n, 0, 1)) * (f * 1.2)[..., None]
    C.frame('slider_fill', x0, y1, w, h, slice=[20, 0, 20, 0], glow=True)
    cx, cy = 442, 644
    C.add(C.circle(cx, cy, 27), 9, 7, 'iron', 'round'); C.add(C.ring(cx, cy, 19, 5), 3, 2.5, 'gold', 'round')
    dm = C.circle(cx, cy, 14); C.add(dm, 5, 6, 'glass', 'round', dome=3, dome_k=8); C.E += hot_ramp(np.clip(0.9 - 0.4 * (kit.radial(C, cx, cy + 4) / 14) ** 2, 0, 1)) * dm[..., None]
    C.frame('slider_thumb', 410, 612, 64, 64, shadow=True, glow=True)
    # checkbox
    for i, on in enumerate([False, True]):
        cx, cy = 526 + i * 80, 648
        kit.oct_plate(C, cx, cy, 30, 'hover' if on else 'idle')
        if on:
            kit.icon(C, 'check', cx, cy, 15, mat='palegold')
        C.frame('checkbox_' + ('on' if on else 'off'), cx - 36, cy - 36, 72, 72, glow=on)
    # toggle
    for i, on in enumerate([False, True]):
        x0, y0, w, h = 650 + i * 142, 612, 136, 72
        cy = y0 + h / 2
        C.add(C.rrect(x0 + 4, y0 + 8, x0 + w - 4, y0 + h - 8, 30), 7, 5, 'iron', 'round')
        ch = C.rrect(x0 + 13, y0 + 17, x0 + w - 13, y0 + h - 17, 20)
        C.add(C.sub(C.offset(ch, 3), ch), 2.2, 2, 'gold', 'round')
        C.cut(ch, 6, 4, 'ember' if on else 'soot', 'round')
        if on:
            n = fbm(C.h, C.w, 40, 4, seed=5); C.E += hot_ramp(np.clip(0.5 + 0.4 * n, 0, 1)) * (C.offset(ch, -2) * 0.9)[..., None]
        kx = x0 + (w - 38 if on else 38)
        C.add(C.circle(kx, cy, 25), 9, 7, 'iron', 'round'); C.add(C.ring(kx, cy, 18, 4), 2.5, 2, 'gold', 'round')
        dm = C.circle(kx, cy, 14); C.add(dm, 4, 5, 'glass' if on else 'stone', 'round', dome=3, dome_k=8)
        if on:
            C.E += hot_ramp(np.clip(0.95 - 0.4 * (kit.radial(C, kx, cy + 4) / 14) ** 2, 0, 1)) * dm[..., None]
        C.frame('toggle_' + ('on' if on else 'off'), x0, y0, w, h, glow=on)
    # chips (bet amounts, autoplay counts)
    for i, st in enumerate(['idle', 'hover', 'selected']):
        x0, y0, w, h = 940 + i * 186, 612, 180, 84
        o = hexplate(C, x0 + 4, y0 + 6, x0 + w - 4, y0 + h - 6, 22)
        C.add(o, 8, 5, 'iron', 'chamfer')
        i1 = hexplate(C, x0 + 15, y0 + 16, x0 + w - 15, y0 + h - 16, 16)
        if st != 'idle':
            C.add(C.sub(C.offset(i1, 3.5), i1), 2.8, 2.2, 'gold', 'round')
        C.cut(i1, 5, 3.5, 'glass' if st == 'selected' else 'stone', 'chamfer')
        if st == 'selected':
            n = fbm(C.h, C.w, 30, 4, seed=9); C.E += hot_ramp(np.clip(0.42 + 0.25 * n, 0, 1)) * C.offset(i1, -2)[..., None]
        C.frame('chip_' + st, x0, y0, w, h, slice=[44, 0, 44, 0], glow=st == 'selected')
    C.bake(out, emit_strength=1.0)


def slab(C, cx, cy, s, label=None, heat=0.8, seed=1):
    m = C.rrect(cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2, s * 0.12)
    C.add(C.offset(m, s * 0.05), s * 0.06, s * 0.04, 'iron', 'chamfer')
    C.add(m, s * 0.1, s * 0.08, 'stone', 'round', dome=s * 0.02)
    v = fbm(C.h, C.w, max(C.W, C.H) / (s * 0.5), 4, seed=seed)
    vein = (1 - sstep(0.0, 0.05, np.abs(v - 0.5))) * C.offset(m, -s * 0.06)
    C.cut((vein > 0.4).astype(np.float32), s * 0.03, s * 0.015, None)
    C.setmat(np.clip(vein * 2, 0, 1), 'soot'); v2 = sstep(0.45, 0.9, vein); C.E += hot_ramp(np.clip(v2 * heat, 0, 1)) * (v2 * 1.1)[..., None]
    if label:
        t = C.text(label, font(GF, s * 0.62, 900), cx, cy + s * 0.2, 'ms', features=FEAT)
        C.cut(C.offset(t, s * 0.02), s * 0.04, s * 0.03, 'soot', 'round')
        C.add(t, s * 0.07, s * 0.05, 'ember', 'round'); C.E += hot_ramp(np.clip(np.full(t.shape, 0.62 + 0.38 * heat, np.float32), 0, 1)) * (t * 1.5)[..., None]


def flame(C, cx, cy, r, heat=1.0):
    outer = [(0.0, -0.95), (0.2, -0.55), (0.52, -0.2), (0.62, 0.22), (0.46, 0.66), (0.0, 0.9), (-0.46, 0.66), (-0.62, 0.22), (-0.5, -0.12), (-0.3, -0.4), (-0.2, -0.1), (-0.06, -0.5)]
    m = C.soften(C.poly(icons.P(cx, cy, r, outer)), 0.05 * r)
    C.add(C.offset(m, r * 0.05), r * 0.05, r * 0.04, 'gold', 'round')
    C.add(m, r * 0.12, r * 0.25, 'glass', 'round')
    d = C.edt(m); yy = np.mgrid[0:C.h, 0:C.w][0].astype(np.float32) / SS
    t = np.clip((0.35 + 0.5 * np.clip(d / (r * 0.3), 0, 1) + 0.3 * np.clip((yy - cy) / r, -1, 1)) * heat, 0, 1)
    C.E += hot_ramp(t) * (m * 1.2)[..., None]


def card_frame(C, x0):
    w, h = 420, 560
    o = C.chamf(x0 + 8, 8, x0 + w - 8, h - 8, 36)
    inner = C.chamf(x0 + 26, 26, x0 + w - 26, h - 26, 26)
    frame_plate(C, o, inner, lit=True, depth=8)
    for sx in (0, 1):
        gem(C, x0 + (46 if sx == 0 else w - 46), 46, 7); gem(C, x0 + (46 if sx == 0 else w - 46), h - 46, 7)
    # niche for the emblem
    niche = C.chamf(x0 + 50, 60, x0 + w - 50, 400, 30)
    C.cut(niche, 7, 6, 'soot', 'round')
    rule = C.poly([(x0 + 70, 426), (x0 + w / 2, 423), (x0 + w - 70, 426), (x0 + w / 2, 429)]); C.add(rule, 2.2, 1.8, 'gold', 'round')
    return x0 + w / 2


def sheet_cards(out):
    C = Canvas(1680, 560, seed=41)
    # EMBER: three slabs lit at x2
    cx = card_frame(C, 0)
    for i, (dx, dy) in enumerate(((-78, 60), (78, 60), (0, -70))):
        slab(C, cx + dx, 232 + dy, 132, 'x2', 0.75, seed=50 + i)
    C.frame('buy_ember', 0, 0, 420, 560, glow=True)
    # REBIRTH (free spins): brazier with three flames
    cx = card_frame(C, 420)
    bowl = C.poly([(cx - 120, 268), (cx + 120, 268), (cx + 84, 334), (cx - 84, 334)])
    stem = C.poly([(cx - 26, 330), (cx + 26, 330), (cx + 44, 380), (cx - 44, 380)])
    foot = C.rrect(cx - 84, 372, cx + 84, 392, 6)
    for fx, fy, fr in ((-62, 196, 62), (62, 196, 62), (0, 164, 100)):
        flame(C, cx + fx, fy + 8, fr)
    C.add(C.union(stem, foot), 10, 8, 'iron', 'chamfer')
    C.add(bowl, 14, 10, 'iron', 'round')
    rim = C.rrect(cx - 132, 256, cx + 132, 280, 10); C.add(rim, 9, 7, 'gold', 'round')
    for i in range(5):
        gem(C, cx - 72 + i * 36, 304, 7)
    C.frame('buy_freespins', 420, 0, 420, 560, glow=True)
    # INFERNO: six lit slabs, rising multipliers
    cx = card_frame(C, 840)
    labels = ['x2', 'x3', 'x5', 'x2', 'x4', 'x3']
    for i in range(6):
        slab(C, cx - 102 + (i % 3) * 102, 180 + (i // 3) * 104, 92, labels[i], 0.7 + 0.3 * (int(labels[i][1]) / 5), seed=60 + i)
    for fx, fr in ((-96, 34), (0, 44), (96, 34)):
        flame(C, cx + fx, 356, fr)
    C.frame('buy_inferno', 840, 0, 420, 560, glow=True)
    # PHOENIX: forged emblem, wings spread, white-hot heart
    cx = card_frame(C, 1260)
    cy = 250
    pl = []
    for side in (-1, 1):
        for j in range(7):
            ang = -4 - j * 15.5
            L_ = 150 - 9 * j
            a = ang if side == 1 else 180 - ang
            pl.append(feather(cx + side * 16, cy - 8 - j * 3, a, L_, 34))
    wings = C.polys(pl)
    tail = C.polys([feather(cx, cy + 30, 90 + d_, 130 - abs(d_) * 0.9, 30) for d_ in (-26, 0, 26)])
    body = C.poly([(cx, cy - 58), (cx + 34, cy + 6), (cx, cy + 70), (cx - 34, cy + 6)])
    head = C.union(C.circle(cx, cy - 76, 19), C.poly([(cx + 10, cy - 86), (cx + 44, cy - 74), (cx + 10, cy - 64)]),
                   C.polys([[(cx - 8, cy - 90), (cx - 30 - k * 8, cy - 128 + k * 10), (cx + 2, cy - 94)] for k in range(3)]))
    C.add(C.offset(C.union(wings, tail, body, head), 5), 6, 4, 'iron', 'chamfer')
    C.add(tail, 8, 7, 'gold', 'chamfer'); C.add(wings, 10, 8, 'palegold', 'chamfer', dome=2)
    core_w = C.offset(wings, -7); C.cut(core_w, 3, 2, 'ember'); C.heat(core_w, 0.5, 0.95, 1.0, seed=3)
    core_t = C.offset(tail, -7); C.cut(core_t, 3, 2, 'ember'); C.heat(core_t, 0.4, 0.8, 0.9, seed=4)
    C.add(C.union(body, head), 12, 10, 'palegold', 'round', dome=3)
    heart = C.poly([(cx, cy - 26), (cx + 17, cy + 6), (cx, cy + 38), (cx - 17, cy + 6)])
    C.add(heart, 6, 9, 'glass', 'round'); C.E += hot_ramp(np.full(heart.shape, 1.0, np.float32)) * (heart * 1.8)[..., None]
    C.frame('buy_phoenix', 1260, 0, 420, 560, glow=True)
    C.bake(out, emit_strength=1.0)


def sheet_icon(out):
    """app icon / favicon 512: the crown on a hearth-glass roundel"""
    C = Canvas(512, 512, seed=51)
    cx = cy = 256
    C.add(C.circle(cx, cy, 246), 22, 16, 'iron', 'round')
    C.add(C.ring(cx, cy, 214, 20), 10, 8, 'gold', 'round')
    C.cut(C.circle(cx, cy, 200), 12, 9, 'soot', 'round')
    dm = C.circle(cx, cy, 194)
    C.add(dm, 16, 14, 'glass', 'round', dome=18, dome_k=90)
    rr = kit.radial(C, cx, cy + 60) / 194; n = fbm(C.h, C.w, 9, 4, seed=5)
    C.E += hot_ramp(np.clip((1.0 - 0.5 * rr ** 1.6) * (0.8 + 0.3 * n) * 0.9, 0, 1)) * dm[..., None]
    import logo as LG
    cr = LG.crown_shape(C, cx, cy + 96, 230, 220)
    dev = C.union(cr['body'], cr['band'], cr['balls'])
    C.add(C.offset(dev, 10), 8, 6, 'iron', 'chamfer', alpha=False)
    C.add(cr['body'], 20, 12, 'palegold', 'chamfer', dome=5, alpha=False); C.add(cr['balls'], 12, 10, 'palegold', 'round', alpha=False)
    C.add(cr['band'], 13, 7, 'palegold', 'round', alpha=False); C.cut(C.offset(cr['band'], -9), 6, 4, 'iron')
    for gx, gy, gr in cr['gems']:
        g_ = C.poly([(gx, gy - gr * 1.15), (gx + gr, gy), (gx, gy + gr * 1.15), (gx - gr, gy)])
        C.add(g_, 8, gr, 'glass', 'round'); C.heat(g_, 0.8, 1.0, 1.4)
    C.frame('app_icon', 0, 0, 512, 512, glow=True)
    C.bake(out, emit_strength=1.0)


def style_mult2(C, m, ctx):
    """white-hot ember multipliers: white core, orange body, red rim"""
    C.add(C.offset(m, 7), 7, 5, 'iron', 'chamfer')
    rim = C.sub(C.offset(m, 3.5), m); C.setmat(rim, 'ember'); C.E += hot_ramp(np.full(m.shape, 0.36, np.float32)) * (rim * 0.8)[..., None]
    C.add(m, 9, 8, 'ember', 'round', dome=2)
    d = C.edt(m)
    n = fbm(C.h, C.w, max(C.W, C.H) / 26, 4, seed=8)
    t = np.clip(0.46 + 0.6 * np.clip(d / 13.0, 0, 1) ** 0.8 + (n - 0.5) * 0.12, 0, 1)
    C.E += hot_ramp(t) * (m * 1.25)[..., None]


def sheet_mult(out):
    name, chars, size, wght, style, pad, track = FONTSETS[2]
    spec = font(GF, size, wght)
    asc, desc = size * 0.69, size * 0.19
    cellh = int(math.ceil(asc + desc + 2 * pad))
    C = Canvas(2040, cellh, seed=9)
    x = 0; items = []
    for ch in chars:
        adv = text_width(ch, spec, FEAT); cw = int(math.ceil(adv + 2 * pad))
        items.append((ch, spec, x + pad, pad + asc, 'ls'))
        C.frame('type_%s_%04x' % (name, ord(ch)), x, 0, cw, cellh, glow=True)
        x += cw
    style_mult2(C, C.texts(items, FEAT), None)
    C.bake(out, emit_strength=1.0)


if __name__ == '__main__':
    which, root = sys.argv[1], sys.argv[2]
    dict(kit=sheet_kit, cards=sheet_cards, icon=sheet_icon, mult=sheet_mult)[which](os.path.join(root, 'sheet_' + which)); print('baked', which)
