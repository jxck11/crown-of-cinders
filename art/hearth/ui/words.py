"""words.py: win-tier word art, feature plaques and small label words (sheet 'words')."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *
import logo as LG
import icons

FEAT = LG.FEAT; GF = LG.GF


def fit_size(txt, width, scales, tracking_ratio=0.0, wght=900):
    w1000 = sum(text_width(ch, font(GF, 1000 * s, wght), FEAT) for ch, s in zip(txt, scales)) + tracking_ratio * 1000 * (len(txt) - 1)
    return 1000 * width / w1000


def blade(cx, cy, ang, r0, r1, half):
    a = math.radians(ang); d = (math.cos(a), math.sin(a)); n = (-d[1], d[0])
    return [(cx + d[0] * r0 + n[0] * half, cy + d[1] * r0 + n[1] * half), (cx + d[0] * r1, cy + d[1] * r1), (cx + d[0] * r0 - n[0] * half, cy + d[1] * r0 - n[1] * half)]


def feather(cx, cy, ang, length, width):
    a = math.radians(ang); d = (math.cos(a), math.sin(a)); n = (-d[1], d[0])
    pts = []
    for t, wv in ((0, 0.35), (0.25, 0.9), (0.6, 1.0), (0.85, 0.7), (1.0, 0.0)):
        pts.append((cx + d[0] * length * t + n[0] * width * wv * 0.5, cy + d[1] * length * t + n[1] * width * wv * 0.5))
    for t, wv in ((0.85, 0.45), (0.6, 0.6), (0.25, 0.55), (0, 0.35)):
        pts.append((cx + d[0] * length * t - n[0] * width * wv * 0.5, cy + d[1] * length * t - n[1] * width * wv * 0.5))
    return pts


def word_art(C, txt, style):
    """one word-art on its own canvas"""
    x, y, w, h = 0, 0, C.W, C.H
    Y = (np.mgrid[0:C.h, 0:C.w][0] / SS).astype(np.float32)
    cx = x + w / 2
    s = style
    words = txt.split(' ')
    gap_ratio = s.get('gap', 0.24)
    chars = ''.join(words)
    scales = [1.0] * len(chars)
    dy = [0.0] * len(chars)
    if s.get('bookend', True):
        scales[0] = scales[-1] = 1.18
    size = fit_size(chars, w - 2 * s.get('mx', 60), scales)
    size = min(size * (1 - gap_ratio * (len(words) - 1) * 0.12), s.get('maxsize', 1e9))
    base = y + h - s.get('mb', 44) - size * 0.06
    for i in (0, len(chars) - 1):
        if scales[i] > 1:
            dy[i] = size * 0.06
    # lay out word by word
    widths = [sum(text_width(ch, font(GF, size * scales[i0 + j], 900), FEAT) for j, ch in enumerate(wd)) - size * 0.012 * (len(wd) - 1)
              for i0, wd in zip([sum(len(q) for q in words[:n]) for n in range(len(words))], words)]
    gap = size * gap_ratio
    total = sum(widths) + gap * (len(words) - 1)
    cur = cx - total / 2
    masks = []; gaps = []
    i0 = 0
    for wi, wd in enumerate(words):
        run, endx = LG.glyph_run(C, wd, size, cur, base, tracking=-size * 0.012, scales=scales[i0:i0 + len(wd)], dy=dy[i0:i0 + len(wd)], thorns=s.get('thorns', ''))
        masks += [m for _, m, _, _ in run]
        if wi < len(words) - 1:
            gaps.append(cur + widths[wi] + gap / 2)
        cur += widths[wi] + gap; i0 += len(wd)
    word = C.union(*masks)
    arch = s.get('arch', 0.0) * size
    if arch:
        hw = w * 0.5
        word = LG.warp(C, word, lambda X, Y_: (X, Y_ - arch * ((X - cx) / hw) ** 2 * np.clip((base + size * 0.15 - Y_) / (size * 0.75), 0, 1.2)))
    U = size / 300.0
    orn = C.blank(); orn_hot = C.blank()
    topy = base - size * 0.62
    if s.get('bar'):
        by = base + 34 * U
        orn = C.union(orn, C.poly([(cx - total * 0.56, by), (cx, by - 10 * U), (cx + total * 0.56, by), (cx, by + 10 * U)]))
    if s.get('burst'):
        n = s['burst']
        pl = []
        for i in range(n):
            a = -180 + 180 * i / (n - 1)
            long = i % 2 == 0
            pl.append(blade(cx, base - size * 0.2, a, size * 0.3, (0.16 * w + (w * 0.5 - 12 - 0.16 * w) * abs(math.cos(math.radians(a))) ** 2.2) * (1.0 if long else 0.8) + (h * 0.0), size * 0.07 * (1.0 if long else 0.7)))
        orn = C.union(orn, C.polys(pl))
    if s.get('wings'):
        pl = []
        for side in (-1, 1):
            rx, ry = cx + side * (total / 2 - size * 0.12), base - size * 0.16
            for j in range(5):
                ang = 8 - j * 15
                L_ = min(size * (1.25 - 0.13 * j), (w / 2 - total / 2 + size * 0.05) / max(0.3, math.cos(math.radians(ang))))
                a = ang if side == 1 else 180 - ang
                pl.append(feather(rx, ry - j * size * 0.05, a, L_, size * 0.15))
        orn = C.union(orn, C.polys(pl))
    crown = None
    if s.get('crown'):
        crown = LG.crown_shape(C, gaps[0] if gaps else cx, base - size * 0.06, size * 0.62, size * 0.66)
    dev = C.union(crown['body'], crown['band'], crown['balls']) if crown else C.blank()
    # relief
    bo = s.get('back', 15) * U
    wb = C.offset(C.union(word, dev), bo)
    if orn.max() > 0:
        orn = orn * (1 - C.offset(wb, 3 * U))        # ornaments stay behind the lettering
    backing = C.union(wb, C.offset(orn, 5 * U) if orn.max() > 0 else C.blank())
    C.add(backing, 9 * U, 6 * U, 'iron', 'chamfer')
    if s.get('rim'):
        rim = C.sub(C.offset(backing, -3 * U), C.offset(backing, -7.5 * U)); C.add(rim, 3 * U, 2.2 * U, s['rim'], 'round', alpha=False)
    if orn.max() > 0:
        C.add(orn, 8 * U, 7 * U, s.get('orn_mat', 'gold'), 'chamfer')
        if s.get('orn_heat'):
            core = C.sub(C.offset(orn, -5 * U), C.offset(orn, -8.5 * U)); C.cut(core, 3 * U, 1.5 * U, 'ember'); C.heat(core, 0.5, 0.9, s['orn_heat'], seed=5)
    C.add(C.offset(word, 7 * U), 8 * U, 5 * U, 'iron', 'chamfer')
    C.add(word, 20 * U, 12 * U, s['face'], 'round', dome=7 * U)
    lo, hi, st = s['inl']
    inl = C.offset(word, -s.get('inlw', 22.5) * U)
    C.cut(inl, 8 * U, 4 * U, 'soot', 'round')
    core = C.offset(word, -(s.get('inlw', 22.5) + 2.2) * U)
    C.setmat(core, 'ember'); C.heat(core, lo, hi, st, seed=4, scale=30)
    g = np.clip((Y - (base - size * 0.34)) / (size * 0.36), 0, 1) ** 1.5
    if s.get('heat'):
        C.E += hot_ramp(np.clip(g * s['heat'], 0, 1)) * (word * g * 0.6)[..., None]
    C.tint *= (1 - word[..., None] * (g * 0.4)[..., None] * np.array([0.5, 1.0, 1.3], np.float32))
    if s.get('cracks'):
        v1 = fbm(C.h, C.w, max(C.W, C.H) / 60, 4, seed=31)
        vein = (1 - sstep(0.0, 0.04, np.abs(v1 - 0.5))) * word * sstep(0.2, 0.7, g + 0.3)
        C.cut((vein > 0.35).astype(np.float32), 5 * U, 2 * U, None)
        C.setmat(np.clip(vein * 2.5, 0, 1), 'soot'); v2 = sstep(0.45, 0.9, vein); C.E += hot_ramp(np.clip(v2 * 0.95, 0, 1)) * (v2 * 1.2)[..., None]
    if crown:
        C.add(crown['body'], 14 * U, 8 * U, 'palegold', 'chamfer', dome=4 * U)
        C.add(crown['balls'], 8 * U, 7 * U, 'palegold', 'round')
        C.add(crown['band'], 9 * U, 5 * U, 'palegold', 'round')
        C.cut(C.offset(crown['band'], -6 * U), 4 * U, 3 * U, 'iron')
        for gx, gy, gr in crown['gems']:
            gm = C.poly([(gx, gy - gr * 1.15), (gx + gr, gy), (gx, gy + gr * 1.15), (gx - gr, gy)])
            C.add(gm, 8 * U, gr, 'glass', 'round'); C.heat(gm, 0.75, 1.0, 1.3, seed=8)


TW, TH = 1200, 300
ITEMS = [
    # frame, text, (w, h), style
    ('type_tier_smoulder', 'SMOULDER', (TW, TH), dict(face='steel', inl=(0.4, 0.75, 0.9), heat=0.0, mx=70, mb=52, maxsize=215)),
    ('type_tier_blaze', 'BLAZE', (TW, TH), dict(face='gold', inl=(0.5, 0.9, 1.0), heat=0.5, rim='gold', bar=True, orn_mat='gold', orn_heat=0.8, mb=70, maxsize=250, thorns='BLAZE')),
    ('type_tier_inferno', 'INFERNO', (TW, TH), dict(face='gold', inl=(0.6, 1.0, 1.2), heat=0.95, rim='gold', burst=13, orn_mat='iron', orn_heat=1.1, cracks=True, mx=150, mb=50, maxsize=255, thorns='INFERNO')),
    ('type_tier_rebirth', 'REBIRTH', (TW, TH), dict(face='palegold', inl=(0.65, 1.0, 1.25), heat=0.6, rim='gold', wings=True, orn_mat='gold', orn_heat=0.9, mx=270, mb=50, maxsize=250, thorns='REBIRTH')),
    ('type_tier_max', 'MAX WIN', (TW, TH), dict(face='palegold', inl=(0.7, 1.0, 1.35), heat=0.75, rim='palegold', burst=17, orn_mat='gold', orn_heat=1.0, crown=True, gap=0.86, mb=50, mx=60, back=17, maxsize=285, thorns='MAXWIN')),
    ('type_free_spins', 'FREE SPINS', (TW, TH), dict(face='palegold', inl=(0.55, 1.0, 1.1), heat=0.5, mx=90, mb=62, back=12, bookend=False, maxsize=200)),
    ('type_total_win', 'TOTAL WIN', (TW, TH), dict(face='palegold', inl=(0.55, 1.0, 1.1), heat=0.5, mx=90, mb=62, back=12, bookend=False, maxsize=200)),
    ('type_feature_rebirth', 'REBIRTH SPINS', (TW, TH), dict(face='gold', inl=(0.55, 1.0, 1.1), heat=0.6, rim='gold', mx=40, mb=62, back=13, maxsize=185, thorns='REBIRTHSPINS')),
    ('type_feature_inferno', 'INFERNO SPINS', (TW, TH), dict(face='gold', inl=(0.6, 1.0, 1.2), heat=0.9, rim='gold', cracks=True, mx=40, mb=62, back=13, maxsize=185, thorns='INFERNOSPINS')),
    ('type_feature_phoenix', 'PHOENIX RISING', (TW, TH), dict(face='palegold', inl=(0.65, 1.0, 1.25), heat=0.6, rim='gold', mx=40, mb=62, back=13, maxsize=185, thorns='PHOENIXRISING')),
    ('type_word_bonus', 'BONUS', (520, 170), dict(face='gold', inl=(0.5, 0.9, 1.0), heat=0.6, mx=30, mb=34, back=12, bookend=False)),
    ('type_word_retrigger', 'RETRIGGER', (800, 170), dict(face='gold', inl=(0.5, 0.9, 1.0), heat=0.6, mx=30, mb=34, back=12, bookend=False)),
]
SMALL = [('type_word_press', 'PRESS TO CONTINUE', (760, 96)), ('type_word_tap', 'TAP TO CONTINUE', (700, 96)), ('type_word_start', 'PRESS TO START', (640, 96))]
LABELS = ['BALANCE', 'WIN', 'BET', 'PLAY', 'TOTAL BET', 'TOTAL PLAY', 'BUY BONUS', 'GET BONUS', 'AUTO', 'TURBO', 'EMBER SPINS', 'FREE SPINS LEFT', 'STOP', 'MAX', 'START', 'COLLECT']


def build(root, only=None):
    done = []
    for name, txt, (w, h), style in ITEMS:
        if only and only not in name:
            continue
        C = Canvas(w, h, seed=13)
        word_art(C, txt, style)
        C.micro_scale = 0.8
        C.frame(name, 0, 0, w, h, glow=True, glow_amount=1.0, shadow=False)
        C.bake(os.path.join(root, 'w_' + name), emit_strength=1.0); done.append(name)
    if not only or 'small' in only:
        # press-to-continue lines (bone) and the small gold label words, one sheet
        C = Canvas(1560, 420, seed=17)
        y = 0
        for name, txt, (w, h) in SMALL:
            size = 62
            m = C.text(txt, font(GF, size, 900), w / 2 + (780 if name.endswith('start') else 0), y + 68, 'ms', features=FEAT, tracking=3)
            C.add(C.offset(m, 4), 4, 3, 'iron', 'chamfer'); C.add(m, 7, 5, 'bone', 'round', dome=1.5)
            C.frame(name, 780 if name.endswith('start') else 0, y, w, h, shadow=True)
            if not name.endswith('tap'):
                y += 96 if name.endswith('press') else 0
        x, y = 0, 196
        spec = font(GF, 52, 800)
        for txt in LABELS:
            cw = int(text_width(txt, spec, FEAT, 1.5) + 20)
            if x + cw > C.W:
                x = 0; y += 56
            m = C.text(txt, spec, x + 10, y + 43, 'ls', features=FEAT, tracking=1.5)
            C.add(C.offset(m, 2.5), 3, 2, 'iron', 'chamfer'); C.add(m, 4.5, 3, 'gold', 'round', dome=1)
            C.frame('type_label_' + txt.lower().replace(' ', '_'), x, y, cw, 56)
            x += cw + 4
        C.bake(os.path.join(root, 'w_small'), emit_strength=1.0); done.append('small')
    print('baked', done)


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
