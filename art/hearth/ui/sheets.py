"""sheets.py: author every UI sheet.  usage: sheets.py <name|all> <outroot>"""
import sys, math, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *
import kit, icons

GF = 'GrenzeGotisch.ttf'
FEAT = ['ss01', 'lnum', 'tnum']
LIT = ['turbo_on', 'autoplay', 'autoplay_stop', 'ember', 'flame', 'crown', 'coin', 'check', 'sound_on', 'music_on', 'spin', 'stop', 'play']


def sheet_a(out):
    """spin button states, round plates, icon set"""
    C = Canvas(2040, 1040, seed=3)
    for i, st in enumerate(kit.SPIN_STATES):
        kit.spin_button(C, 170 + i * 340, 170, 148, st)
        C.frame('ui_spin_' + st, i * 340, 0, 340, 340, glow=st != 'disabled', shadow=True)
    for i, st in enumerate(kit.PLATE_STATES):
        kit.round_plate(C, 80 + i * 160, 420, 66, st)
        C.frame('ui_plate_' + st, i * 160, 340, 160, 160, glow=st in ('hover', 'active'), shadow=True)
    # a smaller square-ish plate for - / + (octagonal, reads different from the round toggles)
    for i, st in enumerate(['idle', 'hover', 'pressed', 'disabled']):
        kit.oct_plate(C, 880 + i * 150, 420, 60, st)
        C.frame('ui_step_' + st, 805 + i * 150, 345, 150, 150, glow=st == 'hover', shadow=True)
    names = icons.ALL
    for i, n in enumerate(names):
        cx, cy = 48 + (i % 21) * 96, 548 + (i // 21) * 96
        kit.icon(C, n, cx, cy, 34)
        C.frame('ui_icon_' + n, cx - 48, cy - 48, 96, 96)
    for i, n in enumerate(LIT):
        cx, cy = 48 + i * 96, 548 + 2 * 96
        kit.icon(C, n, cx, cy, 34, mat='palegold', lit=True)
        C.frame('ui_icon_' + n + '_lit', cx - 48, cy - 48, 96, 96, glow=True)
    C.bake(out, emit_strength=1.0)


# ---------------------------------------------------------------- bitmap fonts
def style_big(C, m, ctx):
    """molten gold numerals"""
    C.add(C.offset(m, 8), 9, 6, 'iron', 'chamfer')
    C.add(m, 15, 9, 'palegold', 'round', dome=5)
    C.cut(C.offset(m, -13), 6, 3, 'soot', 'round')
    core = C.offset(m, -15); C.setmat(core, 'ember'); C.heat(core, 0.55, 1.0, 1.15, seed=6, scale=40)
    g = np.clip((ctx['Y'] - (ctx['base'] - ctx['cap'] * 0.5)) / (ctx['cap'] * 0.6), 0, 1) ** 1.5
    C.E += hot_ramp(np.clip(g * 0.5, 0, 1)) * (m * g * 0.4)[..., None]
    C.tint *= (1 - m[..., None] * (g * 0.35)[..., None] * np.array([0.3, 1.0, 1.3], np.float32))


def style_med(C, m, ctx):
    """warm bone on iron: balance / bet / win readouts"""
    C.add(C.offset(m, 3.5), 4, 3, 'iron', 'chamfer')
    C.add(m, 6, 4, 'bone', 'round', dome=1.5)


def style_mult(C, m, ctx):
    """white-hot ember multipliers"""
    C.add(C.offset(m, 7), 7, 5, 'iron', 'chamfer')
    rim = C.sub(C.offset(m, 3.5), m); C.setmat(rim, 'ember'); C.E += hot_ramp(np.full(m.shape, 0.42, np.float32)) * (rim * 0.8)[..., None]
    C.add(m, 9, 8, 'ember', 'round', dome=2)
    d = C.edt(m)
    t = np.clip(0.62 + 0.5 * np.clip(d / 9.0, 0, 1), 0, 1)
    C.E += hot_ramp(t) * (m * 1.7)[..., None]


FONTSETS = [
    # name, chars, font size (px), weight, style, pad, tracking
    ('big', '0123456789.,x$€£¥₹₩₽₺₱KMB+', 271, 900, style_big, 14, 4),
    ('med', '0123456789.,x:/+-%$€£¥₹₩₽₺₱₫₦ABCDEFGHIJKLMNOPQRSTUVWXYZ!?&()', 106, 800, style_med, 7, 2),
    ('mult', '0123456789x', 186, 900, style_mult, 16, 2),
]


def sheet_type(out):
    C = Canvas(2040, 1330, seed=9)
    Y = (np.mgrid[0:C.h, 0:C.w][0] / SS).astype(np.float32)
    fonts = {}
    y = 0
    for name, chars, size, wght, style, pad, track in FONTSETS:
        spec = font(GF, size, wght)
        asc, desc = size * 0.69, size * 0.19
        cellh = int(math.ceil(asc + desc + 2 * pad))
        x = 0
        info = dict(size=size, lineHeight=cellh - 2 * pad, base=int(round(asc)), pad=pad, chars={})
        items = []; B = np.zeros((C.h, C.w), np.float32)
        for ch in chars:
            adv = text_width(ch, spec, FEAT)
            cw = int(math.ceil(adv + 2 * pad))
            if x + cw > C.W:
                x = 0; y += cellh
            base = y + pad + asc
            items.append((ch, spec, x + pad, base, 'ls'))
            B[int(y * SS):int((y + cellh) * SS)] = base
            fname = 'type_%s_%04x' % (name, ord(ch))
            C.frame(fname, x, y, cw, cellh, glow=name != 'med', font=name, char=ch)
            info['chars'][ch] = dict(frame=fname, xoffset=-pad, yoffset=-pad, xadvance=round(adv + track, 2), w=cw, h=cellh)
            x += cw
        m = C.texts(items, FEAT)
        style(C, m, dict(Y=Y, base=B, cap=size * 0.6))
        info['space'] = round(size * 0.22, 2)
        fonts[name] = info
        y += cellh
    print('type sheet used height', y)
    C.frames['_fonts'] = fonts
    C.bake(out, emit_strength=1.0)


# ---------------------------------------------------------------- bar, plaques, toggles
def hexplate(C, x0, y0, x1, y1, nose):
    """plate with pointed ends"""
    ym = (y0 + y1) / 2
    return C.poly([(x0 + nose, y0), (x1 - nose, y0), (x1, ym), (x1 - nose, y1), (x0 + nose, y1), (x0, ym)])


def rivets(C, pts, r=5, mat='iron'):
    m = C.blank()
    for x, y in pts:
        m = np.maximum(m, C.circle(x, y, r))
    C.add(m, r * 0.9, r, mat, 'round')


def sheet_b(out):
    C = Canvas(2040, 800, seed=5)
    # ---- bar tile (512 + 64 overlap for the seamless blend), full-bleed stone under a forged rail
    x0, y0, w, h = 0, 0, 576, 176
    body = C.rrect(x0 - 40, y0 + 6, x0 + w + 40, y0 + h + 40, 0)
    C.add(body, 6, 4, 'stone', 'chamfer')
    joints = C.blank()
    for i in range(-1, 5):
        xj = x0 + 85.33 + i * 170.67
        joints = np.maximum(joints, C.line([(xj, y0 + 40), (xj, y0 + 104)], 3, False))
        joints = np.maximum(joints, C.line([(xj + 85.33, y0 + 104), (xj + 85.33, y0 + h + 20)], 3, False))
    joints = np.maximum(joints, C.line([(x0 - 20, y0 + 104), (x0 + w + 20, y0 + 104)], 3, False))
    C.cut(joints, 3.5, 2.5, 'soot', 'round')
    rail = C.rrect(x0 - 40, y0, x0 + w + 40, y0 + 30, 0)
    C.add(rail, 9, 6, 'iron', 'chamfer')
    bead = C.rrect(x0 - 40, y0 + 31, x0 + w + 40, y0 + 37, 0); C.add(bead, 3.5, 3, 'gold', 'round')
    gro = C.rrect(x0 - 40, y0 + 12, x0 + w + 40, y0 + 17, 0); C.cut(gro, 4, 2, 'ember', 'round')
    C.heat(gro, 0.45, 0.9, 1.0, seed=3, scale=60)
    rivets(C, [(x0 + 64 + i * 128, y0 + 24) for i in range(-1, 6)], 0, 'iron') if False else None
    C.frame('ui_bar_tile', x0, y0, w, h, seamless=64, glow=True)
    # ---- spin seat
    cx, cy, R = 800, 200, 186
    C.add(C.circle(cx, cy, R), 12, 9, 'iron', 'round')
    C.add(C.ring(cx, cy, R - 16, 7), 4, 3, 'gold', 'round')
    C.cut(C.circle(cx, cy, R - 24), 8, 6, 'stone', 'round')
    st = C.blank()
    for i in range(24):
        a = 2 * math.pi * i / 24
        st = np.maximum(st, C.circle(cx + (R - 7) * math.cos(a), cy + (R - 7) * math.sin(a), 2.6))
    C.add(st, 2.5, 2.5, 'iron', 'round')
    C.frame('ui_spin_seat', 600, 0, 400, 400, shadow=True)
    # ---- 9-slice stone panel (dock / generic)
    x0, y0, w = 1020, 0, 240
    o = C.chamf(x0 + 6, y0 + 6, x0 + w - 6, y0 + w - 6, 22)
    C.add(o, 10, 7, 'iron', 'chamfer')
    i1 = C.chamf(x0 + 20, y0 + 20, x0 + w - 20, y0 + w - 20, 16)
    C.add(C.sub(C.offset(i1, 5), i1), 3.5, 2.5, 'gold', 'round')
    C.cut(i1, 6, 4, 'stone', 'chamfer')
    rivets(C, [(x0 + 30, y0 + 30), (x0 + w - 30, y0 + 30), (x0 + 30, y0 + w - 30), (x0 + w - 30, y0 + w - 30)], 0.1)
    C.frame('ui_panel9', x0, y0, w, w, slice=[72, 72, 72, 72], shadow=True)
    # ---- readout plaque (3-slice)
    x0, y0, w, h = 1280, 0, 440, 128
    o = hexplate(C, x0 + 6, y0 + 8, x0 + w - 6, y0 + h - 8, 30)
    C.add(o, 9, 6, 'iron', 'chamfer')
    well = hexplate(C, x0 + 22, y0 + 20, x0 + w - 22, y0 + h - 20, 22)
    C.add(C.sub(C.offset(well, 4), well), 3, 2.2, 'gold', 'round')
    C.cut(well, 7, 5, 'soot', 'chamfer')
    rule = C.line([(x0 + 64, y0 + 50), (x0 + w - 64, y0 + 50)], 2.2, False); C.add(rule, 1.6, 1.2, 'gold', 'round')
    C.frame('ui_readout', x0, y0, w, h, slice=[72, 0, 72, 0], shadow=True, label_y=35, value_y=82)
    # ---- tooltip 9-slice + tip, divider
    x0, y0, w, h = 1780, 0, 120, 88
    o = C.chamf(x0 + 5, y0 + 5, x0 + w - 5, y0 + h - 5, 10)
    C.add(o, 6, 4, 'iron', 'chamfer')
    i1 = C.chamf(x0 + 12, y0 + 12, x0 + w - 12, y0 + h - 12, 6)
    C.add(C.sub(C.offset(i1, 2.6), i1), 2, 1.6, 'gold', 'round')
    C.cut(i1, 3, 2.5, 'soot', 'chamfer')
    C.frame('ui_tooltip9', x0, y0, w, h, slice=[30, 30, 30, 30], shadow=True)
    tip = C.poly([(1912, 4), (1948, 4), (1930, 22)]); C.add(tip, 5, 4, 'iron', 'chamfer')
    C.frame('ui_tooltip_tip', 1908, 0, 44, 28)
    dv = C.line([(1975, 20), (1975, 120)], 5, True); C.add(dv, 4, 2.5, 'iron', 'round')
    for yy_ in (14, 70, 126):
        g = C.poly([(1975, yy_ - 9), (1982, yy_), (1975, yy_ + 9), (1968, yy_)]); C.add(g, 4, 3.5, 'gold', 'chamfer')
    C.frame('ui_divider_v', 1960, 0, 30, 140)
    # ---- buy / feature button, 4 states (label is live text or the type_word_* sprites)
    for i, st in enumerate(['idle', 'hover', 'pressed', 'disabled']):
        x0, y0, w, h = i * 430, 420, 420, 140
        press = st == 'pressed'; dis = st == 'disabled'
        o = hexplate(C, x0 + 8, y0 + 10, x0 + w - 8, y0 + h - 10, 38)
        C.add(o, 12, 8, 'iron', 'chamfer')
        i1 = hexplate(C, x0 + 24, y0 + 24, x0 + w - 24, y0 + h - 24, 30)
        if not dis:
            C.add(C.sub(C.offset(i1, 5), i1), 4, 3, 'gold', 'round')
        C.cut(i1, 6, 4, 'soot', 'chamfer')
        i2 = C.offset(i1, -3)
        C.add(i2, 3 if press else 7, 6, 'glass' if not dis else 'stone', 'round', dome=0 if press else 3, dome_k=30)
        if not dis:
            n = fbm(C.h, C.w, 30, 4, seed=40 + i)
            yy, xx = np.mgrid[0:C.h, 0:C.w].astype(np.float32)
            v = np.clip((yy / SS - (y0 + 24)) / (h - 48), 0, 1)
            t = (0.34 + 0.34 * v ** 1.5) * (0.8 + 0.35 * n) * dict(idle=1.0, hover=1.3, pressed=0.8)[st]
            C.E += hot_ramp(np.clip(t, 0, 1)) * (i2 * (0.9 if st != 'hover' else 1.1))[..., None]
        # flame roundel at the left
        rx, ry = x0 + 84, y0 + h / 2 + (2 if press else 0)
        C.add(C.circle(rx, ry, 38), 6, 5, 'iron', 'round', alpha=False)
        if not dis:
            C.add(C.ring(rx, ry, 31, 5), 3, 2.5, 'gold', 'round', alpha=False)
        m, hot, _ = icons.draw(C, 'flame', rx, ry - 1, 24)
        C.add(m, 5, 4, 'palegold' if not dis else 'iron', 'round', alpha=False)
        C.cut(hot, 4, 2.5, 'ember' if not dis else 'soot', 'round')
        if not dis:
            C.heat(hot, 0.7, 1.0, 1.3)
        else:
            C.tint *= (1 - 0.35 * o)[..., None]
        C.frame('ui_buy_' + st, x0, y0, w, h, shadow=True, glow=not dis, label_x=250, label_w=250)
    # ---- Ember Spins toggle
    for i, on in enumerate([False, True]):
        x0, y0, w, h = i * 330, 580, 320, 130
        cy = y0 + h / 2
        o = C.rrect(x0 + 8, y0 + 14, x0 + w - 8, y0 + h - 14, 60)
        C.add(o, 11, 8, 'iron', 'round')
        ch = C.rrect(x0 + 24, y0 + 30, x0 + w - 24, y0 + h - 30, 40)
        C.add(C.sub(C.offset(ch, 5), ch), 3.5, 3, 'gold', 'round')
        C.cut(ch, 9, 6, 'soot' if not on else 'ember', 'round')
        if on:
            n = fbm(C.h, C.w, 40, 4, seed=77)
            C.E += hot_ramp(np.clip(0.5 + 0.4 * n, 0, 1)) * (C.offset(ch, -3) * 0.95)[..., None]
        kx = x0 + (w - 66 if on else 66)
        C.add(C.circle(kx, cy, 47), 13, 9, 'iron', 'round')
        C.add(C.ring(kx, cy, 36, 5), 3, 2.5, 'gold', 'round')
        dome = C.circle(kx, cy, 31)
        C.add(dome, 6, 6, 'glass' if on else 'stone', 'round', dome=5, dome_k=16)
        if on:
            rr = kit.radial(C, kx, cy + 8) / 31
            C.E += hot_ramp(np.clip(0.95 - 0.5 * rr ** 2, 0, 1)) * (dome * 1.15)[..., None]
        m, hot, _ = icons.draw(C, 'flame', kx, cy, 17)
        C.add(m, 3.5, 3, 'bone' if on else 'iron', 'round', alpha=False)
        C.frame('ui_ember_' + ('on' if on else 'off'), x0, y0, w, h, shadow=True, glow=on)
    C.bake(out, emit_strength=1.0)


def gem(C, x, y, r, lit=True):
    g = C.poly([(x, y - r * 1.2), (x + r, y), (x, y + r * 1.2), (x - r, y)])
    C.add(C.offset(g, r * 0.35), r * 0.3, r * 0.3, 'gold', 'round')
    C.add(g, r * 0.5, r * 0.8, 'glass' if lit else 'stone', 'round')
    if lit:
        C.heat(g, 0.7, 1.0, 1.2)


def frame_plate(C, o, inner, lit=False, field='stone', depth=6):
    C.add(o, 11, 7, 'iron', 'chamfer')
    C.add(C.sub(C.offset(inner, 5), inner), 4, 3, 'gold', 'round')
    C.cut(inner, depth, 4, field, 'chamfer')
    if lit:
        gl = C.sub(inner, C.offset(inner, -3.5)); C.setmat(gl, 'ember'); C.heat(gl, 0.5, 0.95, 1.1, seed=4)


def sheet_c(out):
    """frames named in src/themes/hearth/ASSETS.md (sizes fixed by the code)"""
    C = Canvas(2040, 1130, seed=21)
    # ---- ui_panel 512x256: title zone above, value well below
    x0, y0, w, h = 0, 0, 512, 256
    o = hexplate(C, x0 + 6, y0 + 22, x0 + w - 6, y0 + h - 8, 54)
    crest = C.poly([(x0 + w / 2 - 150, y0 + 26), (x0 + w / 2 - 120, y0 + 6), (x0 + w / 2 + 120, y0 + 6), (x0 + w / 2 + 150, y0 + 26)])
    o = C.union(o, crest)
    C.add(o, 12, 8, 'iron', 'chamfer')
    band = hexplate(C, x0 + 70, y0 + 24, x0 + w - 70, y0 + 100, 24)
    C.cut(band, 4, 3, 'stone', 'chamfer')
    well = hexplate(C, x0 + 34, y0 + 108, x0 + w - 34, y0 + h - 26, 40)
    C.add(C.sub(C.offset(well, 5), well), 4, 3, 'gold', 'round')
    C.cut(well, 9, 5, 'soot', 'chamfer')
    gl = C.sub(well, C.offset(well, -3)); C.setmat(gl, 'ember'); C.heat(gl, 0.4, 0.8, 0.9, seed=4)
    gem(C, x0 + 44, y0 + 64, 8); gem(C, x0 + w - 44, y0 + 64, 8)
    C.frame('ui_panel', x0, y0, w, h, shadow=True, glow=True, title_y=62, value_y=164)
    # ---- Ember Spins switch, full: 552x392
    for i, on in enumerate([False, True]):
        x0, y0, w, h = 520 + i * 560, 0, 552, 392
        cx = x0 + w / 2
        o = C.chamf(x0 + 8, y0 + 8, x0 + w - 8, y0 + h - 8, 34)
        inner = C.chamf(x0 + 26, y0 + 26, x0 + w - 26, y0 + h - 26, 24)
        frame_plate(C, o, inner, lit=on)
        for yy_ in (112, 246):
            rule = C.poly([(x0 + 70, y0 + yy_), (cx, y0 + yy_ - 2.5), (x0 + w - 70, y0 + yy_), (cx, y0 + yy_ + 2.5)]); C.add(rule, 2, 1.5, 'gold', 'round')
        sock = hexplate(C, cx - 104, y0 + 314, cx + 104, y0 + 374, 26)
        C.add(C.offset(sock, 6), 6, 4, 'iron', 'chamfer'); C.add(C.sub(C.offset(sock, 3), sock), 2.5, 2, 'gold', 'round')
        C.cut(sock, 7, 4, 'glass' if on else 'soot', 'round')
        if on:
            n = fbm(C.h, C.w, 40, 4, seed=77); C.E += hot_ramp(np.clip(0.34 + 0.2 * n, 0, 1)) * (C.offset(sock, -2) * 0.8)[..., None]
        gem(C, cx - 140, y0 + 344, 11, on); gem(C, cx + 140, y0 + 344, 11, on)
        gem(C, x0 + 44, y0 + 44, 7, on); gem(C, x0 + w - 44, y0 + 44, 7, on)
        C.frame('ui_toggle_' + ('on' if on else 'off'), x0, y0, w, h, shadow=True, glow=on)
    # ---- Ember Spins switch, compact: 460x140
    for i, on in enumerate([False, True]):
        x0, y0, w, h = 0, 262 + i * 146, 460, 140
        o = hexplate(C, x0 + 6, y0 + 8, x0 + w - 6, y0 + h - 8, 30)
        inner = hexplate(C, x0 + 20, y0 + 20, x0 + w - 20, y0 + h - 20, 24)
        frame_plate(C, o, inner, lit=on)
        sock = hexplate(C, x0 + 318, y0 + 40, x0 + 440, y0 + 100, 22)
        C.add(C.sub(C.offset(sock, 3), sock), 2.5, 2, 'gold', 'round')
        C.cut(sock, 6, 4, 'glass' if on else 'soot', 'round')
        if on:
            n = fbm(C.h, C.w, 40, 4, seed=78); C.E += hot_ramp(np.clip(0.34 + 0.2 * n, 0, 1)) * (C.offset(sock, -2) * 0.8)[..., None]
        gem(C, x0 + 300, y0 + 70, 8, on)
        C.frame('ui_toggle_small_' + ('on' if on else 'off'), x0, y0, w, h, shadow=True, glow=on)
    # ---- loading bar 900x64: track, and the full fill in the same frame (revealed by a mask)
    x0, y0, w, h = 520, 400, 900, 64
    o = hexplate(C, x0 + 4, y0 + 4, x0 + w - 4, y0 + h - 4, 26)
    C.add(o, 9, 6, 'iron', 'chamfer')
    ch = hexplate(C, x0 + 30, y0 + 19, x0 + w - 30, y0 + h - 19, 13)
    C.add(C.sub(C.offset(ch, 4), ch), 3, 2.2, 'gold', 'round')
    C.cut(ch, 7, 4, 'soot', 'round')
    C.frame('ui_load_track', x0, y0, w, h, shadow=True)
    y1 = 470
    f = hexplate(C, x0 + 33, y1 + 22, x0 + w - 33, y1 + h - 22, 10)
    C.add(f, 4, 4, 'ember', 'round')
    n = fbm(C.h, C.w, 70, 5, seed=12); yy = (np.mgrid[0:C.h, 0:C.w][0] / SS - (y1 + 22)) / 20
    C.E += hot_ramp(np.clip((0.6 + 0.5 * n) * (1 - 0.45 * np.abs(yy - 0.5) * 2), 0, 1)) * (f * 1.25)[..., None]
    C.frame('ui_load_fill', x0, y1, w, h, glow=True, glow_amount=1.2)
    # ---- ui_panel_wide, authored 896x560 (drawn 1024x640): slab for the feature intro / outro pages
    x0, y0, w, h = 0, 560, 896, 560
    cx = x0 + w / 2
    o = C.chamf(x0 + 8, y0 + 8, x0 + w - 8, y0 + h - 8, 46)
    inner = C.chamf(x0 + 30, y0 + 30, x0 + w - 30, y0 + h - 30, 34)
    frame_plate(C, o, inner, lit=True, depth=8)
    in2 = C.chamf(x0 + 48, y0 + 48, x0 + w - 48, y0 + h - 48, 24)
    C.add(C.sub(in2, C.offset(in2, -2.5)), 1.6, 1.2, 'iron', 'round')
    rule = C.poly([(x0 + 120, y0 + 440), (cx, y0 + 436), (x0 + w - 120, y0 + 440), (cx, y0 + 444)]); C.add(rule, 2.5, 2, 'gold', 'round')
    for sx in (-1, 1):
        for sy in (0, 1):
            gem(C, cx + sx * (w / 2 - 62), y0 + (62 if sy == 0 else h - 62), 10)
    gem(C, cx, y0 + 440, 9)
    C.frame('ui_panel_wide', x0, y0, w, h, shadow=True, glow=True)
    C.bake(out, emit_strength=1.0)


SHEETS = dict(a=sheet_a, type=sheet_type, b=sheet_b, c=sheet_c)


if __name__ == '__main__':
    which, root = sys.argv[1], sys.argv[2]
    for k, fn in SHEETS.items():
        if which in (k, 'all'):
            fn(os.path.join(root, 'sheet_' + k)); print('baked', k)
