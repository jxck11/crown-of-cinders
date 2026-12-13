"""The cinder garden seen from above: the raked ash ground and every loose piece that sits on it.
usage: python3 scene.py <out dir>     Pieces are drawn around 0,0 and exported with their own box."""
import math, os, sys, random
from lib import *
from kingparts import puff, flame


# ---- ground ----------------------------------------------------------------------------------
def groove(d, a0, a3, op=.4, w=4.2):
    """One raked groove: a dark line with a pale lip on the side away from the light."""
    return (f'<path d="{d}" fill="none" stroke="{a0}" stroke-width="{w}" opacity="{op}"/>'
            f'<path d="{d}" fill="none" stroke="{a3}" stroke-width="{w * .45:.1f}" opacity="{op * .5:.2f}" transform="translate(1.5 4)"/>')


def rings(cx, cy, r0, r1, gap, a0, a1, a3, seed=0, op=.42):
    """The rings a rake leaves round a stone. A soft disc of clean ash goes down first so the long
    lines stop where the rings begin."""
    g = uid("rg")
    s = f'<defs>{rad(g, [(0, a1, 1), (.82, a1, 1), (1, a1, 0)])}</defs><circle cx="{cx}" cy="{cy}" r="{r1 + gap}" fill="url(#{g})"/>'
    r = r0
    i = 0
    while r <= r1:
        pts = blob_pts(cx, cy, r, r * .96, 18, .012, seed + i)
        s += groove(smooth(pts), a0, a3, op * (1 - .5 * (r - r0) / max(1, r1 - r0)))
        r += gap
        i += 1
    return s


def ground(night=False, size=2048):
    a0, a1, a2, a3 = (("#100D20", "#191630", "#242042", "#3C3766") if night else (ASH0, ASH1, ASH2, ASH3))
    warm = "#3B66B8" if night else "#E08A4A"
    defs = (rad("gBase", [(0, a2), (.5, a1), (1, a0)], .44, .42, .78)
            + rad("gWarm", [(0, warm, .3 if not night else .22), (.5, warm, .1), (1, warm, 0)], .3, .3, .5)
            + rad("gVig", [(0, DEEP, 0), (.6, DEEP, 0), (1, "#0A0612", .8)], .5, .5, .72)
            + '<filter id="mottle" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".005" numOctaves="3" seed="11"/>'
              '<feColorMatrix type="matrix" values="0 0 0 0 .09  0 0 0 0 .05  0 0 0 0 .13  0 0 0 1.5 -.7"/></filter>'
            + '<filter id="mottleL" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".008" numOctaves="2" seed="29"/>'
              '<feColorMatrix type="matrix" values="0 0 0 0 .66  0 0 0 0 .52  0 0 0 0 .66  0 0 0 1.2 -.74"/></filter>')
    s = f'<rect width="{size}" height="{size}" fill="url(#gBase)"/>'
    s += f'<rect width="{size}" height="{size}" filter="url(#mottle)" opacity=".7"/>'
    s += f'<rect width="{size}" height="{size}" filter="url(#mottleL)" opacity=".3"/>'
    # long sweeping lines: arcs of very large circles, so they bow gently across the whole garden
    ccx, ccy = size * .62, size * 2.9
    r = size * 1.75
    i = 0
    while r < size * 3.1:
        pts = [(ccx + math.cos(a) * r, ccy + math.sin(a) * r + math.sin(a * 40 + i) * 3) for a in [math.radians(t) for t in range(-140, -39, 4)]]
        s += groove(smooth(pts, False), a0, a3, .36 if not night else .46)
        r += 33
        i += 1
    # rings where stones and lanterns will stand, and one wide set off to the right
    for cx, cy, r0, r1, sd in ((330, 1290, 70, 330, 1), (1730, 560, 60, 300, 20), (1560, 1560, 60, 260, 40), (560, 420, 50, 230, 60),
                               (1030, 1840, 60, 250, 80), (1040, 170, 50, 220, 100), (120, 700, 40, 200, 120), (1950, 1100, 40, 220, 140)):
        s += rings(cx, cy, r0, r1, 31, a0, a1, a3, sd, .4 if not night else .5)
    if night:
        # the fire under the ash shows through its grooves
        rnd = random.Random(5)
        for i in range(30):
            rr = size * rnd.uniform(1.75, 3.1)
            t0 = math.radians(rnd.uniform(-135, -55))
            pts = [(ccx + math.cos(t0 + k * .012) * rr, ccy + math.sin(t0 + k * .012) * rr) for k in range(rnd.randint(4, 9))]
            s += f'<path d="{smooth(pts, False)}" fill="none" stroke="{LAVA1}" stroke-width="10" opacity=".25" filter="url(#soft4)" stroke-linecap="round"/>'
            s += f'<path d="{smooth(pts, False)}" fill="none" stroke="{LAVA2}" stroke-width="2.6" opacity=".75" stroke-linecap="round"/>'
    s += f'<rect width="{size}" height="{size}" fill="url(#gWarm)"/>'
    s += f'<rect width="{size}" height="{size}" fill="url(#gVig)"/>'
    return svg(s, size, defs=defs, grain=False)


# ---- pieces, each drawn around 0,0 -----------------------------------------------------------
def rock(r=120, seed=1, moss=True, n=9, flat=.82):
    rnd = random.Random(seed)
    base = blob_pts(0, 0, r, r * flat, n, .16, seed, rnd.uniform(0, 6))
    top = [(x * .74 - r * .09, y * .7 - r * .16) for x, y in base]
    s = shadow(r * .16, r * .34, r * 1.12, r * .72, .6)
    inner = ""
    if moss:
        for i in range(3):
            a = rnd.uniform(2.4, 4.6)
            mx, my = math.cos(a) * r * rnd.uniform(.2, .6), math.sin(a) * r * rnd.uniform(.2, .55)
            for q in range(4):
                qx, qy = mx + rnd.uniform(-.2, .2) * r, my + rnd.uniform(-.16, .16) * r
                inner += f'<path d="{smooth(puff(qx, qy, r * rnd.uniform(.12, .22), 5, seed + i + q, .3))}" fill="{MOSS0 if q < 2 else MOSS1}"/>'
            inner += f'<path d="{smooth(puff(mx - r * .06, my - r * .07, r * rnd.uniform(.08, .13), 5, seed + i + 9, .3))}" fill="{MOSS2}" opacity=".9"/>'
    s += paint(base, STONE1, sw=max(4, r * .055), light=STONE2, dark=STONE0, k=.32, shade=.6)
    s += paint(top, STONE2, sw=0, light=STONE3, dark=STONE1, k=.32, shade=.3, glow=.5, inner=inner)
    s += f'<path d="{smooth(top, True, .32)}" fill="none" stroke="{STONE3}" stroke-width="{max(2, r * .022):.1f}" opacity=".55"/>'
    # a crack or two
    for i in range(2):
        a = rnd.uniform(0, 6.28)
        x0, y0 = math.cos(a) * r * .2, math.sin(a) * r * .2 - r * .1
        s += f'<path d="M{x0:.1f},{y0:.1f} l{r * .16:.1f},{r * .1:.1f} l{-r * .04:.1f},{r * .16:.1f}" fill="none" stroke="{STONE0}" stroke-width="{max(2, r * .025):.1f}" stroke-linecap="round" opacity=".6"/>'
    return s, r * 1.5


def leaf_star(cx, cy, r, rot, col, line=True):
    """A small maple leaf: five points."""
    pts = []
    for i in range(10):
        a = rot + i / 10 * math.tau
        rr = r if i % 2 == 0 else r * .46
        if i == 5:
            rr = r * .3
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d = smooth(pts, True, .1)
    st = f' stroke="{line_of(col, .5)}" stroke-width="{max(1.5, r * .12):.1f}" stroke-linejoin="round"' if line else ""
    return f'<path d="{d}" fill="{col}"{st}/>'


def canopy(R=230, seed=1, cols=(LEAF0, LEAF1, LEAF2, LEAF3)):
    """An ember maple from above: a loose crowd of leaf clumps, dark underneath and bright where
    the light lands, with dark gaps where you look down through the branches."""
    rnd = random.Random(seed)
    s = shadow(R * .16, R * .22, R * 1.12, R * 1.0, .6)
    layers = ((13, .96, (.2, .3), 0), (11, .74, (.2, .28), 1), (8, .5, (.18, .26), 2), (4, .26, (.16, .22), 2))
    for count, reach, (r0, r1), lvl in layers:
        ox, oy = -R * .05 * lvl, -R * .06 * lvl
        for i in range(count):
            a = i / count * math.tau + rnd.uniform(-.25, .25)
            d = R * reach * rnd.uniform(.62, 1) * (.78 if lvl else .8)
            cx, cy = math.cos(a) * d + ox, math.sin(a) * d * .94 + oy
            r = R * rnd.uniform(r0, r1)
            col = cols[lvl]
            s += paint(puff(cx, cy, r, rnd.choice((5, 6, 7)), rnd.randint(0, 99), .3, 1, .92, rnd.uniform(0, 3)), col,
                       sw=max(2.5, R * .016), light=cols[min(3, lvl + 1)], dark=mix(cols[max(0, lvl - 1)], DEEP, .35), shade=.55, glow=.4)
    # small leaves on top; the ones facing the light are the palest
    for i in range(110):
        a = rnd.uniform(0, math.tau)
        d = R * math.sqrt(rnd.uniform(0, 1)) * .95
        x, y = math.cos(a) * d - R * .06, math.sin(a) * d * .94 - R * .07
        lit = (-x - y) / R + rnd.uniform(-.25, .25)
        col = cols[3] if lit > .45 else cols[2] if lit > -.1 else cols[1]
        s += leaf_star(x, y, R * rnd.uniform(.028, .046), rnd.uniform(0, 6), col, line=False)
    return s, R * 1.5


def pine(R=200, seed=2):
    return canopy(R, seed, ("#1E4A52", MOSS0, MOSS1, MOSS2))


def lava_pool(R=170, seed=4, n=11):
    rnd = random.Random(seed)
    rim = blob_pts(0, 0, R, R * .8, n, .14, seed)
    inner_pts = [(x * .84, y * .82) for x, y in rim]
    s = glow(0, 0, R * 1.7, LAVA1, .55)
    s += paint(rim, STONE0, sw=max(4, R * .04), light=STONE1, dark=DEEP, k=.5, shade=.3)
    g = uid("lv")
    s += f'<defs>{rad(g, [(0, LAVA3), (.45, LAVA2), (.85, LAVA1), (1, LAVA0)], .42, .4, .62)}</defs>'
    c = uid("c")
    s += f'<defs><clipPath id="{c}"><path d="{smooth(inner_pts)}"/></clipPath></defs>'
    s += f'<path d="{smooth(inner_pts)}" fill="url(#{g})"/>'
    s += f'<g clip-path="url(#{c})">'
    for i in range(7):   # cooled crust drifting on top
        a = rnd.uniform(0, math.tau)
        d = R * rnd.uniform(.25, .7)
        s += f'<path d="{blob(math.cos(a) * d, math.sin(a) * d * .8, R * rnd.uniform(.07, .16), R * rnd.uniform(.04, .09), 7, .25, seed + i, a)}" fill="{LAVA0}" opacity=".75"/>'
    for i in range(4):
        a = rnd.uniform(0, math.tau)
        d = R * rnd.uniform(.1, .55)
        s += f'<circle cx="{math.cos(a) * d:.1f}" cy="{math.sin(a) * d * .8:.1f}" r="{R * rnd.uniform(.025, .05):.1f}" fill="{CREAM}" opacity=".85"/>'
    s += '</g>'
    s += f'<path d="{smooth(inner_pts)}" fill="none" stroke="{LAVA3}" stroke-width="{max(2, R * .02):.1f}" opacity=".7"/>'
    return s, R * 1.8


def lava_rill(length=900, width=70, seed=6):
    """A stream of lava that wanders across the ash. Drawn along x, centred on 0,0."""
    rnd = random.Random(seed)
    mid = [(-length / 2 + i * length / 8, math.sin(i * 1.1 + seed) * width * .9 + rnd.uniform(-10, 10)) for i in range(9)]
    def band(w):
        up = [(x, y - w * (.8 + .3 * math.sin(i * 2.1))) for i, (x, y) in enumerate(mid)]
        dn = [(x, y + w * (.8 + .3 * math.cos(i * 1.7))) for i, (x, y) in enumerate(mid)]
        return smooth(up, False)+ " L" + smooth(dn[::-1], False)[1:] + "Z"
    g = uid("lr")
    s = f'<path d="{band(width * 1.2)}" fill="{LAVA1}" opacity=".35" filter="url(#soft20)"/>'
    s += f'<path d="{band(width * .62)}" fill="{STONE0}" stroke="{DEEP}" stroke-width="5" stroke-linejoin="round"/>'
    s += f'<defs>{lin(g, [(0, LAVA2), (.5, LAVA3), (1, LAVA1)], 0, 0, 1, 1)}</defs>'
    s += f'<path d="{band(width * .44)}" fill="url(#{g})"/>'
    s += f'<path d="{smooth(mid, False)}" fill="none" stroke="{CREAM}" stroke-width="{width * .1:.1f}" opacity=".55" stroke-linecap="round" stroke-dasharray="60 90"/>'
    for i in range(8):
        x, y = mid[rnd.randint(1, 7)]
        s += f'<path d="{blob(x + rnd.uniform(-40, 40), y + rnd.uniform(-10, 10), width * .2, width * .09, 6, .25, seed + i)}" fill="{LAVA0}" opacity=".7"/>'
    return s, length * .6


def stepping_stone(r=70, seed=8):
    pts = blob_pts(0, 0, r, r * .78, 9, .1, seed)
    s = shadow(r * .08, r * .2, r * 1.08, r * .8, .5)
    s += paint(pts, STONE2, sw=max(3, r * .07), light=STONE3, dark=STONE0, k=.4)
    s += f'<path d="{blob(-r * .1, -r * .12, r * .62, r * .46, 8, .1, seed + 1)}" fill="{STONE3}" opacity=".35"/>'
    return s, r * 1.3


def lantern(h=220):
    """A stone lantern, seen a little from above, with a live coal inside."""
    s = shadow(h * .1, h * .08, h * .5, h * .2, .6)
    w = h * .34
    s += paint([(-w * .7, 0), (w * .7, 0), (w * .56, -h * .1), (-w * .56, -h * .1)], STONE1, sw=5, light=STONE2, dark=STONE0, k=.15)
    s += paint([(-w * .26, -h * .1), (w * .26, -h * .1), (w * .22, -h * .42), (-w * .22, -h * .42)], STONE1, sw=5, light=STONE3, dark=STONE0, k=.1)
    s += paint([(-w * .62, -h * .42), (w * .62, -h * .42), (w * .5, -h * .5), (-w * .5, -h * .5)], STONE2, sw=5, light=STONE3, dark=STONE0, k=.12)
    s += glow(0, -h * .62, h * .5, LAVA2, .75)
    s += paint([(-w * .44, -h * .5), (w * .44, -h * .5), (w * .44, -h * .74), (-w * .44, -h * .74)], STONE0, sw=5, light=STONE1, dark=DEEP, k=.08)
    s += f'<rect x="{-w * .28:.1f}" y="{-h * .71:.1f}" width="{w * .56:.1f}" height="{h * .18:.1f}" rx="6" fill="{LAVA3}"/>'
    s += f'<rect x="{-w * .28:.1f}" y="{-h * .71:.1f}" width="{w * .56:.1f}" height="{h * .18:.1f}" rx="6" fill="none" stroke="{LAVA1}" stroke-width="4"/>'
    s += f'<path d="M0,{-h * .71:.1f} V{-h * .53:.1f}" stroke="{STONE0}" stroke-width="5"/>'
    roof = [(-w * .92, -h * .72), (0, -h * .8), (w * .92, -h * .72), (w * .5, -h * .92), (0, -h * 1.0), (-w * .5, -h * .92)]
    s += paint(roof, STONE2, sw=6, light=STONE3, dark=STONE0, k=.3)
    s += paint(blob_pts(0, -h * 1.0, w * .16, w * .14, 8, .03, 2), STONE2, sw=5, light=STONE3, dark=STONE0)
    s += f'<path d="{smooth(puff(-w * .4, -h * .88, w * .26, 5, 3, .25, 1.3, .7))}" fill="{MOSS1}"/>'
    return s, h * 1.1


def mushrooms(seed=1, n=3, r=26):
    rnd = random.Random(seed)
    s = ""
    for i in range(n):
        x, y = (i - n / 2) * r * 1.5 + rnd.uniform(-6, 6), rnd.uniform(-10, 10)
        rr = r * rnd.uniform(.7, 1.1)
        s += glow(x, y - rr * .6, rr * 2.2, LAVA2, .4)
        s += f'<path d="M{x - rr * .18:.1f},{y:.1f} L{x - rr * .14:.1f},{y - rr * .7:.1f} L{x + rr * .14:.1f},{y - rr * .7:.1f} L{x + rr * .18:.1f},{y:.1f}Z" fill="{CREAM_D}" stroke="{line_of(CREAM_D)}" stroke-width="3"/>'
        cap = [(x - rr, y - rr * .62), (x - rr * .7, y - rr * 1.2), (x, y - rr * 1.45), (x + rr * .7, y - rr * 1.2), (x + rr, y - rr * .62), (x, y - rr * .5)]
        s += paint(cap, LAVA1, sw=4, light=LAVA3, dark=LAVA0, k=.6)
        for dx, dy in ((-.35, -1.0), (.3, -1.1), (0, -.8)):
            s += f'<circle cx="{x + dx * rr:.1f}" cy="{y + dy * rr:.1f}" r="{rr * .12:.1f}" fill="{CREAM}"/>'
    return s, r * 3


def sprout(r=30, seed=1):
    s = ""
    for a in (-2.4, -1.57, -.75):
        pts = [(0, 0), (math.cos(a - .35) * r * .6, math.sin(a - .35) * r * .6), (math.cos(a) * r, math.sin(a) * r), (math.cos(a + .35) * r * .6, math.sin(a + .35) * r * .6)]
        s += paint(pts, MOSS1, sw=3, light=MOSS2, dark=MOSS0, k=.7)
    return s, r * 1.2


def pebbles(seed=1, n=6, spread=60):
    rnd = random.Random(seed)
    s = ""
    for i in range(n):
        x, y = rnd.uniform(-spread, spread), rnd.uniform(-spread * .5, spread * .5)
        rr = rnd.uniform(7, 15)
        s += paint(blob_pts(x, y, rr, rr * .75, 7, .12, seed + i), rnd.choice((STONE1, STONE2, STONE3)), sw=2.5, shade=.4)
    return s, spread * 1.2


def fallen_leaves(seed=1, n=7, spread=90):
    rnd = random.Random(seed)
    s = ""
    for i in range(n):
        x, y = rnd.uniform(-spread, spread), rnd.uniform(-spread * .6, spread * .6)
        s += shadow(x + 3, y + 5, 14, 8, .4)
        s += leaf_star(x, y, rnd.uniform(11, 17), rnd.uniform(0, 6), rnd.choice((LEAF1, LEAF2, LEAF3, LEAF2)))
    return s, spread * 1.2


# ---- the bed the symbols rest on --------------------------------------------------------------
def board_bed(cols=6, rows=5, cell=200, margin=108, night=False):
    """No frame and no panel: a soft patch of darker, finer ash, and in each cell the shallow dish
    and ring a rake leaves round a stone. The dishes are the only thing marking the grid."""
    W, H = cols * cell + margin * 2, rows * cell + margin * 2
    a0, a1, a3 = (("#0A0918", "#15132A", "#4A4680") if night else ("#120F22", "#232040", "#6A6498"))
    s = f'<rect x="{margin - 20}" y="{margin - 20}" width="{cols * cell + 40}" height="{rows * cell + 40}" rx="120" fill="{a0}" opacity=".5" filter="url(#soft40)"/>'
    rnd = random.Random(9)
    for r_ in range(rows):
        for c_ in range(cols):
            cx, cy = margin + c_ * cell + cell / 2, margin + r_ * cell + cell / 2
            g = uid("d")
            s += f'<defs>{rad(g, [(0, a0, .78), (.7, a0, .55), (1, a0, 0)])}</defs><circle cx="{cx}" cy="{cy}" r="{cell * .5}" fill="url(#{g})"/>'
            pts = blob_pts(cx, cy, cell * .455, cell * .44, 16, .014, rnd.randint(0, 999))
            d = smooth(pts)
            s += f'<path d="{d}" fill="none" stroke="{DEEP}" stroke-width="6" opacity=".5"/>'
            # the lip catches the light on the lower right
            s += f'<path d="{d}" fill="none" stroke="{a3}" stroke-width="3" opacity=".5" transform="translate(2.5 4.5)" stroke-dasharray="{cell * 1.1:.0f} {cell * 1.76:.0f}" stroke-dashoffset="{-cell * .1:.0f}"/>'
    return svg(s, W, H, grain=False)


def logo(small=False):
    """The game's name in fat storybook letters with a little crown fire on the C."""
    from lettering import title, width
    from kingparts import flame
    s = glow(0, 10, 330, LAVA1, .35)
    s += title("CROWN", 0, -8, 150, bounce=.08, tilt=5, spacing=2)
    wo, wc = width("OF", 58), width("CINDERS", 104, spacing=2)
    left = -(wo + 22 + wc) / 2
    s += title("CINDERS", left + wo + 22 + wc / 2, 112, 104, top=LAVA3, mid=LAVA2, bot=LAVA0, edge="#6E1530", bounce=.07, tilt=4, spacing=2)
    s += title("OF", left + wo / 2, 100, 58, top="#FFFFFF", mid=TEAL2, bot=TEAL1, edge=TEAL0, bounce=.04, tilt=4)
    # a small crown with a flame, tipped on the first letter
    c = f'<g transform="translate(-268 -128) rotate(-18) scale(.52)">'
    c += flame(0, -20, 90, 150, 6, 31)
    c += paint([(-70, 40), (-82, -50), (-40, -8), (0, -70), (40, -8), (82, -50), (70, 40), (0, 52)], GOLD2, sw=10, light=GOLD3, dark=GOLD0, k=.2)
    c += paint(blob_pts(0, 22, 14, 13, 8, .03, 4), RED1, sw=6, light=RED2, dark=RED0)
    c += '</g>'
    return s + c, 380


PIECES = {
    "rock_a": lambda: rock(150, 1), "rock_b": lambda: rock(104, 5, n=8), "rock_c": lambda: rock(70, 9, moss=False, n=7),
    "canopy_a": lambda: canopy(250, 1), "canopy_b": lambda: canopy(190, 7), "pine_a": lambda: pine(200, 3),
    "lava_pool": lambda: lava_pool(170, 4), "lava_rill": lambda: lava_rill(900, 64, 6),
    "stone_a": lambda: stepping_stone(74, 8), "stone_b": lambda: stepping_stone(56, 12), "stone_c": lambda: stepping_stone(44, 15),
    "lantern": lambda: lantern(230), "mushrooms": lambda: mushrooms(1, 3), "sprout": lambda: sprout(34),
    "pebbles": lambda: pebbles(2), "leaves": lambda: fallen_leaves(3), "logo": logo,
}


def piece_svg(name):
    body, half = PIECES[name]()
    body = body.replace("<!--S-->", "").replace("<!--/S-->", "")
    half = math.ceil(half)
    return svg(f'<g transform="translate({half} {half})">{body}</g>', half * 2, half * 2)


def place(name, x, y, scale=1.0, rot=0.0, flip=False):
    body, _ = PIECES[name]()
    body = body.replace("<!--S-->", "").replace("<!--/S-->", "")
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({-scale if flip else scale} {scale})">{body}</g>'


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "bg_base.svg"), "w").write(ground(False))
    open(os.path.join(out, "bg_feature.svg"), "w").write(ground(True))
    open(os.path.join(out, "board_bed.svg"), "w").write(board_bed())
    open(os.path.join(out, "board_bed_night.svg"), "w").write(board_bed(night=True))
    for n in PIECES:
        open(os.path.join(out, n + ".svg"), "w").write(piece_svg(n))
    print("scene", len(PIECES) + 4)
