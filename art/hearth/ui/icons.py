"""icons.py: the original Hearth icon set, drawn as masks on a Canvas (normalised -1..1 box, y down).
Each icon is a list of mask layers: ('main', mask) plus optional ('hot', mask) parts that glow in the lit state."""
import math
import numpy as np
from forge import *

ST = 0.2   # stroke width in normalised units (box is 2 wide)  -> 2.4 px at 24 px


def P(cx, cy, r, pts):
    return [(cx + x * r, cy + y * r) for x, y in pts]


def arrow_head(C, cx, cy, r, x, y, ang, size):
    """triangle arrow head at (x,y) pointing along ang (degrees, screen)"""
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a)); n = (-d[1], d[0])
    pts = [(x + d[0] * size, y + d[1] * size), (x - d[0] * size * 0.55 + n[0] * size * 0.95, y - d[1] * size * 0.55 + n[1] * size * 0.95),
           (x - d[0] * size * 0.55 - n[0] * size * 0.95, y - d[1] * size * 0.55 - n[1] * size * 0.95)]
    return C.poly(P(cx, cy, r, pts))


def arc(C, cx, cy, r, R, a0, a1, w=ST, cap=True):
    return C.arc(cx, cy, R * r, a0, a1, w * r, cap)


def ln(C, cx, cy, r, pts, w=ST, cap=True):
    return C.line(P(cx, cy, r, pts), w * r, cap)


def draw(C, name, cx, cy, r):
    """returns (main_mask, hot_mask or None)"""
    U = C.union
    hot = None
    if name == 'menu':
        m = U(*[ln(C, cx, cy, r, [(-0.72, y), (0.72, y)], 0.24) for y in (-0.52, 0, 0.52)])
    elif name == 'close':
        m = U(ln(C, cx, cy, r, [(-0.6, -0.6), (0.6, 0.6)], 0.26), ln(C, cx, cy, r, [(-0.6, 0.6), (0.6, -0.6)], 0.26))
    elif name in ('spin', 'spin_small'):
        # two chasing arcs with bold heads
        w = 0.25
        m = U(arc(C, cx, cy, r, 0.66, 200, 338, w, False), arc(C, cx, cy, r, 0.66, 20, 158, w, False))
        for a in (338, 158):
            x, y = 0.66 * math.cos(math.radians(a)), 0.66 * math.sin(math.radians(a))
            m = U(m, arrow_head(C, cx, cy, r, x, y, a + 90 + 8, 0.36))
        for a in (200, 20):
            x, y = 0.66 * math.cos(math.radians(a)), 0.66 * math.sin(math.radians(a))
            m = U(m, C.circle(cx + x * r, cy + y * r, w * r / 2))
    elif name == 'stop':
        m = C.rrect(cx - 0.52 * r, cy - 0.52 * r, cx + 0.52 * r, cy + 0.52 * r, 0.12 * r)
    elif name in ('autoplay', 'autoplay_stop'):
        m = arc(C, cx, cy, r, 0.72, -50, 250, 0.2, False)
        x, y = 0.72 * math.cos(math.radians(-50)), 0.72 * math.sin(math.radians(-50))
        m = U(m, arrow_head(C, cx, cy, r, x, y, -50 + 90 + 10, 0.3), C.circle(cx + 0.72 * math.cos(math.radians(250)) * r, cy + 0.72 * math.sin(math.radians(250)) * r, 0.1 * r))
        if name == 'autoplay':
            hot = C.poly(P(cx, cy, r, [(-0.2, -0.36), (0.42, 0), (-0.2, 0.36)]))
        else:
            hot = C.rrect(cx - 0.28 * r, cy - 0.28 * r, cx + 0.28 * r, cy + 0.28 * r, 0.05 * r)
        m = U(m, hot)
    elif name in ('turbo', 'turbo_on'):
        m = C.poly(P(cx, cy, r, [(0.22, -0.92), (-0.52, 0.12), (-0.04, 0.12), (-0.24, 0.92), (0.54, -0.2), (0.04, -0.2)]))
        hot = m
    elif name == 'minus':
        m = ln(C, cx, cy, r, [(-0.62, 0), (0.62, 0)], 0.28)
    elif name == 'plus':
        m = U(ln(C, cx, cy, r, [(-0.62, 0), (0.62, 0)], 0.28), ln(C, cx, cy, r, [(0, -0.62), (0, 0.62)], 0.28))
    elif name in ('sound_on', 'sound_off'):
        sp = C.poly(P(cx, cy, r, [(-0.82, -0.26), (-0.5, -0.26), (-0.06, -0.66), (-0.06, 0.66), (-0.5, 0.26), (-0.82, 0.26)]))
        sp = C.soften(sp, 0.03 * r)
        if name == 'sound_on':
            m = U(sp, arc(C, cx - 0.06 * r, cy, r, 0.36, -48, 48, 0.17), arc(C, cx - 0.06 * r, cy, r, 0.74, -48, 48, 0.17))
        else:
            m = U(sp, ln(C, cx, cy, r, [(0.26, -0.3), (0.82, 0.3)], 0.19), ln(C, cx, cy, r, [(0.26, 0.3), (0.82, -0.3)], 0.19))
    elif name in ('music_on', 'music_off'):
        m = U(C.ellipse(cx - 0.42 * r, cy + 0.52 * r, 0.3 * r, 0.24 * r), C.ellipse(cx + 0.44 * r, cy + 0.36 * r, 0.3 * r, 0.24 * r),
              ln(C, cx, cy, r, [(-0.2, 0.5), (-0.2, -0.56)], 0.17, False), ln(C, cx, cy, r, [(0.66, 0.34), (0.66, -0.74)], 0.17, False),
              C.poly(P(cx, cy, r, [(-0.285, -0.66), (0.745, -0.86), (0.745, -0.5), (-0.285, -0.3)])))
        if name == 'music_off':
            sl = ln(C, cx, cy, r, [(-0.8, -0.8), (0.8, 0.8)], 0.2)
            gap = ln(C, cx, cy, r, [(-0.8 + 0.14, -0.8 - 0.14), (0.8 + 0.14, 0.8 - 0.14)], 0.2)
            m = U(C.sub(m, gap), sl)
    elif name == 'info':
        m = U(C.ring(cx, cy, 0.78 * r, 0.18 * r), C.circle(cx, cy - 0.38 * r, 0.14 * r), ln(C, cx, cy, r, [(0, -0.08), (0, 0.42)], 0.22))
    elif name == 'paytable':
        # trophy-like table: three rows with a gem bullet
        m = C.blank()
        for i, y in enumerate((-0.56, 0, 0.56)):
            m = U(m, C.poly(P(cx, cy, r, [(-0.62, y - 0.2), (-0.42, y), (-0.62, y + 0.2), (-0.82, y)])), ln(C, cx, cy, r, [(-0.14, y), (0.74, y)], 0.2))
    elif name == 'rules':
        # open book
        m = U(C.poly(P(cx, cy, r, [(-0.86, -0.56), (-0.1, -0.4), (-0.1, 0.7), (-0.86, 0.5)])), C.poly(P(cx, cy, r, [(0.86, -0.56), (0.1, -0.4), (0.1, 0.7), (0.86, 0.5)])))
        cutm = U(ln(C, cx, cy, r, [(-0.66, -0.22), (-0.3, -0.14)], 0.1), ln(C, cx, cy, r, [(-0.66, 0.12), (-0.3, 0.2)], 0.1), ln(C, cx, cy, r, [(0.66, -0.22), (0.3, -0.14)], 0.1), ln(C, cx, cy, r, [(0.66, 0.12), (0.3, 0.2)], 0.1))
        m = C.sub(m, cutm)
    elif name == 'settings':
        n = 8
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            for da, rr in ((-0.2, 0.62), (-0.13, 0.9), (0.13, 0.9), (0.2, 0.62)):
                pts.append((rr * math.cos(a + da), rr * math.sin(a + da)))
        m = U(C.poly(P(cx, cy, r, pts)), C.circle(cx, cy, 0.64 * r))
        m = C.sub(m, C.circle(cx, cy, 0.27 * r))
    elif name == 'history':
        m = arc(C, cx, cy, r, 0.74, -150, 130, 0.19, False)
        x, y = 0.74 * math.cos(math.radians(-150)), 0.74 * math.sin(math.radians(-150))
        m = U(m, arrow_head(C, cx, cy, r, x, y, -150 - 90 - 14, 0.3), ln(C, cx, cy, r, [(0.02, -0.38), (0.02, 0.04), (0.32, 0.22)], 0.17),
              C.circle(cx + 0.74 * math.cos(math.radians(130)) * r, cy + 0.74 * math.sin(math.radians(130)) * r, 0.095 * r))
    elif name == 'fullscreen':
        m = C.blank()
        for sx in (-1, 1):
            for sy in (-1, 1):
                m = U(m, ln(C, cx, cy, r, [(sx * 0.3, sy * 0.72), (sx * 0.72, sy * 0.72), (sx * 0.72, sy * 0.3)], 0.2))
    elif name == 'home':
        roof = C.poly(P(cx, cy, r, [(0, -0.86), (0.9, -0.04), (0.62, -0.04), (0.62, 0.78), (-0.62, 0.78), (-0.62, -0.04), (-0.9, -0.04)]))
        door = C.rrect(cx - 0.17 * r, cy + 0.2 * r, cx + 0.17 * r, cy + 0.9 * r, 0.04 * r)
        m = C.sub(roof, door)
    elif name == 'maxbet':
        # stacked coins with a rising chevron
        m = U(C.ellipse(cx - 0.2 * r, cy + 0.56 * r, 0.6 * r, 0.2 * r), C.ellipse(cx - 0.2 * r, cy + 0.14 * r, 0.6 * r, 0.2 * r), C.ellipse(cx - 0.2 * r, cy - 0.28 * r, 0.6 * r, 0.2 * r))
        ch = U(ln(C, cx, cy, r, [(0.38, -0.5), (0.66, -0.84), (0.94, -0.5)], 0.17))
        m = U(m, ch)
    elif name == 'check':
        m = ln(C, cx, cy, r, [(-0.7, 0.04), (-0.22, 0.52), (0.72, -0.5)], 0.27)
    elif name == 'arrow_left':
        m = ln(C, cx, cy, r, [(0.34, -0.66), (-0.36, 0), (0.34, 0.66)], 0.27)
    elif name == 'arrow_right':
        m = ln(C, cx, cy, r, [(-0.34, -0.66), (0.36, 0), (-0.34, 0.66)], 0.27)
    elif name == 'arrow_up':
        m = ln(C, cx, cy, r, [(-0.66, 0.34), (0, -0.36), (0.66, 0.34)], 0.27)
    elif name == 'arrow_down':
        m = ln(C, cx, cy, r, [(-0.66, -0.34), (0, 0.36), (0.66, -0.34)], 0.27)
    elif name == 'skip':
        m = U(ln(C, cx, cy, r, [(-0.62, -0.56), (-0.06, 0), (-0.62, 0.56)], 0.24), ln(C, cx, cy, r, [(0.06, -0.56), (0.62, 0), (0.06, 0.56)], 0.24))
    elif name == 'play':
        m = C.soften(C.poly(P(cx, cy, r, [(-0.46, -0.72), (0.74, 0), (-0.46, 0.72)])), 0.04 * r)
    elif name == 'coin':
        m = C.circle(cx, cy, 0.84 * r)
        inner = C.ring(cx, cy, 0.6 * r, 0.1 * r)
        crown = C.poly(P(cx, cy, r, [(-0.36, 0.3), (-0.44, -0.24), (-0.2, 0.0), (0, -0.36), (0.2, 0.0), (0.44, -0.24), (0.36, 0.3)]))
        hot = U(inner, crown)       # engraved parts
        return m, hot, 'engrave'
    elif name == 'flame':
        pts = []
        for i in range(41):
            t = i / 40
            # outer flame outline param
            a = math.pi * 2 * t
            pts.append((0, 0))
        outer = [(0.0, -0.95), (0.2, -0.55), (0.52, -0.2), (0.62, 0.22), (0.46, 0.66), (0.0, 0.9), (-0.46, 0.66), (-0.62, 0.22), (-0.5, -0.12), (-0.3, -0.4), (-0.2, -0.1), (-0.06, -0.5)]
        m = C.soften(C.poly(P(cx, cy, r, outer)), 0.05 * r)
        innerp = [(0.04, -0.1), (0.3, 0.3), (0.22, 0.62), (0.0, 0.72), (-0.22, 0.62), (-0.28, 0.32), (-0.1, 0.12)]
        hot = C.soften(C.poly(P(cx, cy, r, innerp)), 0.04 * r)
        return m, hot, 'engrave'
    elif name == 'crown':
        m = U(C.poly(P(cx, cy, r, [(-0.74, 0.34), (-0.9, -0.5), (-0.42, -0.06), (0, -0.74), (0.42, -0.06), (0.9, -0.5), (0.74, 0.34)])), C.rrect(cx - 0.74 * r, cy + 0.46 * r, cx + 0.74 * r, cy + 0.74 * r, 0.05 * r))
    elif name == 'ember':
        # ember stone: hexagonal coal with a lit crack
        pts = [(0.86 * math.cos(math.radians(a)), 0.86 * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
        m = C.soften(C.poly(P(cx, cy, r, pts)), 0.05 * r)
        hot = ln(C, cx, cy, r, [(-0.1, -0.5), (0.12, -0.1), (-0.14, 0.14), (0.1, 0.52)], 0.16)
        return m, hot, 'engrave'
    elif name == 'gift':   # social-mode "get bonus" alt (unused by default)
        m = C.rrect(cx - 0.7 * r, cy - 0.2 * r, cx + 0.7 * r, cy + 0.8 * r, 0.06 * r)
    else:
        raise KeyError(name)
    return m, hot, 'raise'


ALL = ['menu', 'close', 'autoplay', 'autoplay_stop', 'turbo', 'turbo_on', 'minus', 'plus', 'sound_on', 'sound_off', 'music_on', 'music_off',
       'info', 'paytable', 'rules', 'settings', 'history', 'fullscreen', 'home', 'maxbet', 'check', 'arrow_left', 'arrow_right', 'arrow_up', 'arrow_down',
       'skip', 'play', 'coin', 'flame', 'crown', 'ember', 'spin', 'stop']
