"""kit.py: shared builders for the Hearth bet-bar kit (buttons, plates, plaques)."""
import math
import numpy as np
from forge import *
import icons

SPIN_STATES = ['idle', 'hover', 'pressed', 'disabled', 'stop']
PLATE_STATES = ['idle', 'hover', 'pressed', 'disabled', 'active']


def radial(C, cx, cy):
    yy, xx = np.mgrid[0:C.h, 0:C.w].astype(np.float32)
    return np.hypot(xx / SS - cx, yy / SS - cy)


def spin_button(C, cx, cy, R, state='idle', glyph=True, seed=5):
    """big hearth-mouth spin button. R = outer radius of the iron bezel."""
    k = R / 148.0
    U = lambda v: v * k
    heat = dict(idle=0.74, hover=0.95, pressed=0.6, disabled=0.0, stop=0.8)[state]
    press = state == 'pressed'
    # forged outer bezel with 16 crown notches
    bez = C.circle(cx, cy, R)
    notch = C.blank()
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16
        notch = np.maximum(notch, C.circle(cx + (R + U(3)) * math.cos(a), cy + (R + U(3)) * math.sin(a), U(7)))
    bez = C.sub(bez, notch)
    C.add(bez, U(15), U(11), 'iron', 'round')
    # gold ring with engraved ember channel
    ring = C.ring(cx, cy, R - U(24), U(15))
    C.add(ring, U(7), U(6), 'gold' if state != 'disabled' else 'iron', 'round')
    # well + dome
    well = C.circle(cx, cy, R - U(33))
    C.cut(well, U(10), U(7), 'soot', 'round')
    Rd = R - U(38)
    dome = C.circle(cx, cy, Rd)
    C.add(dome, U(7) if press else U(12), U(10), 'glass' if heat > 0 else 'stone', 'round', dome=U(5) if press else U(13), dome_k=Rd * 0.45)
    yy, xx = np.mgrid[0:C.h, 0:C.w].astype(np.float32)
    px, py = (xx / SS - cx) / Rd, (yy / SS - cy) / Rd
    rr = np.hypot(px, py)
    if heat > 0:
        n = fbm(C.h, C.w, max(4, max(C.W, C.H) / 60), 4, seed=seed); n2 = fbm(C.h, C.w, max(8, max(C.W, C.H) / 14), 3, seed=seed + 1)
        # light wells up from below the centre: hot core low, deep red toward the top rim
        core = np.exp(-((px * 0.95) ** 2 + ((py - 0.28) * 1.05) ** 2) / 0.42)
        t = heat * (0.30 + 0.72 * core) * (0.82 + 0.3 * n) + (n2 - 0.5) * 0.07
        # drifting darker coal veins inside the glass
        vein = 1 - sstep(0.0, 0.05, np.abs(fbm(C.h, C.w, max(4, max(C.W, C.H) / 50), 4, seed=seed + 7) - 0.5))
        t = t * (1 - 0.16 * vein)
        if state == 'stop':
            t = t * 0.62
        t = np.clip(t, 0, 1)
        C.E += hot_ramp(t) * (dome * (1.3 if state == 'hover' else 1.0))[..., None]
    # four gold claws gripping the dome
    if state != 'disabled' or True:
        cl = C.blank()
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            ca, sa = math.cos(a), math.sin(a)
            p0 = (cx + (R - U(8)) * ca, cy + (R - U(8)) * sa)
            tip = (cx + (Rd - U(16)) * ca, cy + (Rd - U(16)) * sa)
            wv = U(19)
            cl = np.maximum(cl, C.poly([(p0[0] - sa * wv, p0[1] + ca * wv), (p0[0] + sa * wv, p0[1] - ca * wv), tip]))
        C.add(cl, U(8), U(6), 'gold' if state != 'disabled' else 'iron', 'chamfer')
    if glyph:
        name = 'stop' if state == 'stop' else 'spin'
        gy = cy + (U(2) if press else 0)
        m, _, _ = icons.draw(C, name, cx, gy, Rd * (0.6 if name == 'spin' else 0.62))
        if name == 'spin':   # the brand crown sits inside the chasing arrows
            rc = Rd * 0.6
            cr = C.union(C.poly(icons.P(cx, gy, rc, [(-0.26, 0.12), (-0.33, -0.22), (-0.15, -0.04), (0, -0.3), (0.15, -0.04), (0.33, -0.22), (0.26, 0.12)])),
                         C.rrect(cx - 0.26 * rc, gy + 0.17 * rc, cx + 0.26 * rc, gy + 0.27 * rc, 0.02 * rc))
            m = C.union(m, cr)
        base = C.offset(m, U(5))
        C.add(base, U(5), U(3), 'iron', 'round', alpha=False)
        C.add(m, U(9), U(6), 'iron' if state == 'disabled' else 'bone', 'round', dome=U(3), alpha=False)
    if state == 'disabled':
        C.tint *= (1 - 0.35 * C.circle(cx, cy, R + 2))[..., None]


def round_plate(C, cx, cy, R, state='idle', seed=2):
    k = R / 66.0
    U = lambda v: v * k
    press = state == 'pressed'
    bez = C.circle(cx, cy, R)
    C.add(bez, U(9), U(7), 'iron', 'round')
    ring = C.ring(cx, cy, R - U(11), U(6))
    if state != 'disabled':
        C.add(ring, U(3.5), U(3), 'gold', 'round')
    well = C.circle(cx, cy, R - U(15)); C.cut(well, U(5), U(4), 'soot', 'round')
    dome = C.circle(cx, cy, R - U(17))
    C.add(dome, U(3) if press else U(6), U(5), 'stone' if state != 'active' else 'iron', 'round', dome=U(1) if press else U(4), dome_k=R * 0.5)
    if state in ('hover', 'active'):
        gr = C.ring(cx, cy, R - U(16), U(3.2))
        C.setmat(gr, 'ember'); C.heat(gr, 0.5 if state == 'hover' else 0.8, 0.8 if state == 'hover' else 1.0, 0.8 if state == 'hover' else 1.3, seed=seed)
    if state == 'active':
        rr = radial(C, cx, cy) / (R - U(17))
        C.E += hot_ramp(np.clip(0.3 * (1 - rr ** 2), 0, 1)) * (dome * 0.5)[..., None]
    if state == 'hover':
        C.tint *= (1 + 0.5 * dome)[..., None]
    if state == 'disabled':
        C.tint *= (1 - 0.4 * bez)[..., None]


def oct_plate(C, cx, cy, R, state='idle'):
    """octagonal stepper plate for bet minus / plus"""
    k = R / 60.0
    U = lambda v: v * k
    press = state == 'pressed'
    c = R * 0.42
    o = C.chamf(cx - R, cy - R, cx + R, cy + R, c)
    C.add(o, U(9), U(7), 'iron', 'chamfer')
    i1 = C.chamf(cx - R + U(9), cy - R + U(9), cx + R - U(9), cy + R - U(9), c - U(4))
    if state != 'disabled':
        ring = C.sub(i1, C.offset(i1, -U(5)))
        C.add(ring, U(3), U(2.5), 'gold', 'round')
    i2 = C.offset(i1, -U(5)); C.cut(i2, U(5), U(4), 'soot', 'chamfer')
    i3 = C.offset(i2, -U(2))
    C.add(i3, U(3) if press else U(6), U(5), 'stone', 'chamfer', dome=U(1) if press else U(3), dome_k=R * 0.5)
    if state == 'hover':
        gr = C.sub(i2, C.offset(i2, -U(3)))
        C.setmat(gr, 'ember'); C.heat(gr, 0.5, 0.8, 0.8)
        C.tint *= (1 + 0.5 * i3)[..., None]
    if state == 'disabled':
        C.tint *= (1 - 0.4 * o)[..., None]


def icon(C, name, cx, cy, r, mat='bone', h=None, lit=False):
    m, hot, mode = icons.draw(C, name, cx, cy, r)
    h = h or r * 0.16
    C.add(C.offset(m, r * 0.07), h * 0.35, r * 0.05, 'iron', 'round')
    if mode == 'engrave':
        C.add(m, h, r * 0.12, mat, 'round', dome=h * 0.2)
        C.cut(hot, h * 0.9, r * 0.06, 'ember' if lit else 'soot', 'round')
        if lit:
            C.heat(hot, 0.6, 1.0, 1.2)
    else:
        C.add(m, h, r * 0.12, mat, 'round', dome=h * 0.2)
        if lit and hot is not None:
            inl = C.offset(hot, -r * 0.09)
            C.cut(inl, h * 0.6, r * 0.04, 'ember'); C.heat(inl, 0.7, 1.0, 1.3)
    return m
