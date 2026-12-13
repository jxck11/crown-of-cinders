"""Backgrounds (base and free spins) and the obsidian arch board frame. Writes SVGs to build/scene/."""
import math, os, random, sys
from lib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/scene"
os.makedirs(OUT, exist_ok=True)
S = 2048
CX = S / 2


def jag(R, x0, y0, x1, y1, n=6, amp=14):
    """A jagged crack from one point to another."""
    pts = [(x0, y0)]
    for i in range(1, n):
        t = i / n
        nx, ny = -(y1 - y0), (x1 - x0)
        d = math.hypot(nx, ny) or 1
        o = R.uniform(-amp, amp)
        pts.append((lerp(x0, x1, t) + nx / d * o, lerp(y0, y1, t) + ny / d * o))
    pts.append((x1, y1))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def background(name, hot):
    R = random.Random(21 if hot else 7)
    k = 1.0 if hot else 0.0     # heat
    wall0, wall1 = ("#12060A", "#2A0C12") if hot else ("#09060D", "#190E1B")
    sky = [(0, "#2A0A14"), (.45, "#8A1E22"), (.8, ORANGE), (1, YELLOW)] if hot else [(0, "#120814"), (.5, "#3A1226"), (.85, "#8A2A2A"), (1, "#C2501E")]
    stone_hi = "#5A2A2E" if hot else "#3A2E44"
    stone_mid = "#2E1218" if hot else "#1D1524"
    stone_lo = "#12060A" if hot else "#0A070E"
    glowc = AMBER if hot else ORANGE
    defs = "".join([
        lin("wall", [(0, wall0), (.6, wall1), (1, "#3A1016" if hot else "#231019")]),
        lin("sky", sky),
        lin("pil", [(0, stone_lo), (.3, stone_mid), (.5, stone_hi), (.64, stone_mid), (1, stone_lo)], 0, 0, 1, 0),
        lin("pilWarm", [(0, glowc, 0), (.55, glowc, .0), (1, glowc, .30 + .2 * k)]),
        lin("floor", [(0, "#1A0C14" if not hot else "#3A0E12"), (1, "#06040A" if not hot else "#140508")]),
        lin("banner", [(0, "#4A0C1E"), (.6, "#2E0814"), (1, "#16040A")]),
        lin("throne", [(0, "#1C1524"), (1, "#050308")]),
        rad("win", [(0, YELLOW if hot else ORANGE, .9 if hot else .55), (.5, PINK, .3 if hot else .2), (1, PINK, 0)]),
        rad("pool", [(0, glowc, .85 if hot else .55), (.45, PINK, .28), (1, PINK, 0)]),
        rad("vig", [(.5, "#000", 0), (1, "#000", .9)], .5, .5, .75),
        '<filter id="b3"><feGaussianBlur stdDeviation="3"/></filter><filter id="b8"><feGaussianBlur stdDeviation="8"/></filter>'
        '<filter id="b24"><feGaussianBlur stdDeviation="24"/></filter><filter id="b60"><feGaussianBlur stdDeviation="60"/></filter>',
        f'<filter id="smoke" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".0022 .0045" numOctaves="5" seed="{9 if hot else 4}"/>'
        f'<feColorMatrix values="0 0 0 0 {1 if hot else .75}  0 0 0 0 {.42 if hot else .4}  0 0 0 0 {.2 if hot else .5}  0 0 0 {1.5 if hot else 1.1} -.55"/></filter>',
        f'<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".6" numOctaves="2" seed="2"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .09 0"/></filter>',
        '<filter id="stoneTex" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".011 .026" numOctaves="5" seed="17"/>'
        '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.7 0 0 0 -0.62"/></filter>'
        '<filter id="stoneLt" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".011 .026" numOctaves="5" seed="17"/>'
        '<feColorMatrix values="0 0 0 0 .72  0 0 0 0 .66  0 0 0 0 .82  -1.1 0 0 0 .5"/></filter>',
        '<filter id="stonePit" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="3" seed="5"/>'
        '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  3.2 0 0 0 -1.75"/></filter>',
        lin("shaft", [(0, YELLOW if hot else AMBER, .0), (.12, YELLOW if hot else AMBER, .5), (1, PINK, 0)]),
        '<clipPath id="archClip"><path d="M700,1500 V720 Q700,330 1024,150 Q1348,330 1348,720 V1500 Z"/></clipPath>',
    ])
    d = f'<rect width="{S}" height="{S}" fill="url(#wall)"/>'
    # wall masonry: faint courses
    for y in range(0, 1400, 92):
        d += f'<line x1="0" y1="{y}" x2="{S}" y2="{y}" stroke="#000" stroke-opacity=".35" stroke-width="3"/>'
        off = 0 if (y // 92) % 2 else 80
        for x in range(off, S, 160):
            d += f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + 92}" stroke="#000" stroke-opacity=".25" stroke-width="2"/>'
            d += f'<line x1="{x + 3}" y1="{y + 4}" x2="{x + 3}" y2="{y + 90}" stroke="#fff" stroke-opacity=".035" stroke-width="2"/>'
            if R.random() < .3:   # a few blocks sit darker or lighter than their neighbours
                d += f'<rect x="{x + 2}" y="{y + 2}" width="156" height="88" fill="{R.choice(["#000", "#000", "#8A7FA0"])}" opacity="{R.uniform(.05, .14):.2f}"/>'
        d += f'<line x1="0" y1="{y + 3}" x2="{S}" y2="{y + 3}" stroke="#fff" stroke-opacity=".04" stroke-width="2"/>'
    # ---- great arch window with the burned throne in silhouette ----
    arch = "M700,1500 V720 Q700,330 1024,150 Q1348,330 1348,720 V1500 Z"
    d += f'<path d="{arch}" fill="url(#sky)"/>'
    d += f'<g clip-path="url(#archClip)"><ellipse cx="{CX}" cy="1150" rx="520" ry="620" fill="url(#win)"/>'
    # tracery: mullions and a rose
    for x in (862, 1186):
        d += f'<rect x="{x - 9}" y="150" width="18" height="1400" fill="#06040A"/>'
    d += f'<circle cx="{CX}" cy="470" r="118" fill="none" stroke="#06040A" stroke-width="20"/>'
    for a in range(0, 360, 45):
        d += f'<line x1="{CX}" y1="470" x2="{CX + 118 * math.cos(math.radians(a))}" y2="{470 + 118 * math.sin(math.radians(a))}" stroke="#06040A" stroke-width="9"/>'
    d += f'<path d="M700,760 Q862,560 862,760 M862,760 Q1024,520 1186,760 M1186,760 Q1186,560 1348,760" fill="none" stroke="#06040A" stroke-width="16"/>'
    # throne: a tall back shaped like two folded wings, with spires
    th = ("M1024,560 L1050,700 L1090,640 L1104,780 L1150,740 L1150,900 L1206,870 L1196,1040 L1250,1040 L1250,1500 L798,1500 L798,1040 L852,1040 L842,870 L898,900 L898,740 L944,780 L958,640 L998,700 Z")
    d += f'<path d="{th}" fill="url(#throne)" stroke="#000" stroke-width="6" stroke-linejoin="round"/>'
    d += f'<path d="M1024,620 L1040,740 L1024,1500 L1008,740 Z" fill="{glowc}" opacity="{.35 + .4 * k}" filter="url(#b8)"/>'
    for sx in (-1, 1):
        for i, (dx, y0, y1) in enumerate(((60, 800, 1500), (118, 900, 1500), (176, 1010, 1500))):
            d += f'<line x1="{CX + sx * dx}" y1="{y0}" x2="{CX + sx * dx * 1.06}" y2="{y1}" stroke="{glowc}" stroke-opacity="{.25 + .3 * k}" stroke-width="4" filter="url(#b3)"/>'
    d += '</g>'
    # arch surround in stone, with a gold keystone crown
    d += f'<path d="{arch}" fill="none" stroke="#05030A" stroke-width="64"/>'
    d += f'<path d="{arch}" fill="none" stroke="{stone_hi}" stroke-width="10" opacity=".8" transform="translate(-22,-6)"/>'
    d += f'<path d="{arch}" fill="none" stroke="{glowc}" stroke-width="8" opacity="{.5 + .4 * k}" filter="url(#b8)"/>'
    d += f'<g transform="translate({CX},128)"><path d="M-70,36 L-84,-40 L-44,-8 L-24,-66 L0,-14 L24,-66 L44,-8 L84,-40 L70,36 Z" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="6" stroke-linejoin="round"/><circle cx="0" cy="14" r="12" fill="url(#emberGem)"/></g>'
    d += f'<circle cx="{CX}" cy="128" r="150" fill="url(#pool)" opacity=".5"/>'
    # ---- pillars, three pairs ----
    later = ""
    for kx, (off, pw, op) in enumerate(((452, 124, .92), (690, 176, .97), (952, 250, 1))):
        for sx in (-1, 1):
            x = CX + sx * off - pw / 2
            g = f'<g opacity="{op}">'
            g += f'<rect x="{x}" y="0" width="{pw}" height="{S}" fill="url(#pil)"/>'
            for fx in (.16, .32, .5, .68, .84):
                g += f'<rect x="{x + pw * fx - 2}" y="0" width="4" height="{S}" fill="#000" opacity=".4"/>'
                g += f'<rect x="{x + pw * fx + 3}" y="0" width="2" height="{S}" fill="#fff" opacity=".04"/>'
            g += f'<rect x="{x}" y="900" width="{pw}" height="{S - 900}" fill="url(#pilWarm)"/>'
            # drum joints, and the edge that faces the window catching its light
            for jy in range(120, S, 230):
                g += f'<rect x="{x}" y="{jy}" width="{pw}" height="5" fill="#000" opacity=".5"/><rect x="{x}" y="{jy + 5}" width="{pw}" height="3" fill="#fff" opacity=".05"/>'
            ex = x + pw - pw * .07 if sx < 0 else x
            g += f'<rect x="{ex}" y="0" width="{pw * .07}" height="{S}" fill="{glowc}" opacity="{.16 + .14 * k}" filter="url(#b3)"/>'
            # capital and base blocks
            for y, hgt in ((250 - kx * 30, 60), (1380 + kx * 60, 70)):
                g += f'<rect x="{x - pw * .12}" y="{y}" width="{pw * 1.24}" height="{hgt}" fill="{stone_mid}" stroke="#000" stroke-width="4"/>'
                g += f'<rect x="{x - pw * .12}" y="{y}" width="{pw * 1.24}" height="8" fill="url(#goldH)" opacity="{.55 + .35 * k}"/>'
                g += f'<rect x="{x - pw * .12}" y="{y + hgt - 8}" width="{pw * 1.24}" height="8" fill="url(#goldH)" opacity="{.35 + .3 * k}"/>'
            # glowing cracks
            cr = [jag(R, x + R.uniform(.2, .8) * pw, R.uniform(400, 1300), x + R.uniform(.1, .9) * pw, R.uniform(400, 1300) + R.uniform(120, 260), 5, pw * .12) for _ in range(2 + kx)]
            g += f'<path d="{" ".join(cr)}" fill="none" stroke="{glowc}" stroke-width="12" opacity="{.35 + .4 * k}" filter="url(#b8)"/><path d="{" ".join(cr)}" fill="none" stroke="url(#fireD)" stroke-width="3.5" opacity="{.75 + .25 * k}"/>'
            d += g + '</g>'
            # brazier (drawn after the stone surface so the texture does not dirty the fire)
            g = f'<g opacity="{op}">'
            bx, by, bs = x + pw / 2, 1000 + kx * 40, .8 + kx * .25
            g += f'<circle cx="{bx}" cy="{by - 60 * bs}" r="{230 * bs}" fill="url(#pool)" opacity="{.7 + .3 * k}"/>'
            g += f'<g transform="translate({bx},{by}) scale({bs})"><path d="M-62,0 H62 L44,46 H-44 Z" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round"/><rect x="-70" y="-10" width="140" height="16" rx="6" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="4"/>'
            g += f'<path d="M-10,46 H10 L16,110 H-16 Z" fill="{stone_lo}" stroke="#000" stroke-width="4"/><g filter="url(#b8)" opacity=".7">{flames(0, -4, 40 + 8 * k, 96 + 36 * k, seed=kx * 2 + (sx > 0) + 30, licks=3, glow=False)}</g></g>'  # only a soft glow of fire in the art: the flames themselves are drawn live by the game
            g += '</g>'
            later += g
    # ---- tattered banners on the two outer pillar pairs ----
    for off, bw, top, ln in ((690, 120, 330, 520), (952, 170, 300, 600)):
        for sx in (-1, 1):
            x = CX + sx * off
            pts = [(x - bw / 2, top), (x + bw / 2, top), (x + bw / 2, top + ln * .82), (x + bw * .3, top + ln * .95), (x + bw * .16, top + ln * .8), (x, top + ln), (x - bw * .2, top + ln * .84), (x - bw * .34, top + ln * .93), (x - bw / 2, top + ln * .78)]
            d += f'<polygon points="{P(pts)}" fill="url(#banner)" stroke="#000" stroke-width="4" stroke-linejoin="round"/>'
            d += f'<rect x="{x - bw / 2 - 10}" y="{top - 14}" width="{bw + 20}" height="18" rx="8" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="4"/>'
            d += f'<rect x="{x - bw / 2 + 10}" y="{top + 14}" width="{bw - 20}" height="{ln * .62}" fill="none" stroke="{AMBER}" stroke-opacity=".35" stroke-width="3"/>'
            c = bw * .3
            d += f'<g transform="translate({x},{top + ln * .32}) scale({c / 50})" opacity=".85"><path d="M-46,22 L-56,-28 L-28,-6 L-14,-44 L0,-10 L14,-44 L28,-6 L56,-28 L46,22 Z" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="4" stroke-linejoin="round"/></g>'
            # burn holes with glowing edges
            for _ in range(3):
                hx, hy, hr = x + R.uniform(-.3, .3) * bw, top + R.uniform(.45, .75) * ln, R.uniform(8, 18)
                d += f'<circle cx="{hx}" cy="{hy}" r="{hr + 3}" fill="{ORANGE}" opacity=".7" filter="url(#b3)"/><circle cx="{hx}" cy="{hy}" r="{hr}" fill="#07040A"/>'
    # ---- floor: flagstones in perspective, a burned carpet, ash and embers ----
    hy = 1500
    d += f'<rect x="0" y="{hy}" width="{S}" height="{S - hy}" fill="url(#floor)"/>'
    for i in range(-14, 15):
        d += f'<line x1="{CX + i * 60}" y1="{hy}" x2="{CX + i * 330}" y2="{S}" stroke="#000" stroke-opacity=".5" stroke-width="4"/>'
    yy = hy
    step = 26
    while yy < S:
        d += f'<line x1="0" y1="{yy}" x2="{S}" y2="{yy}" stroke="#000" stroke-opacity=".5" stroke-width="{2 + (yy - hy) / 120}"/>'
        yy += step; step *= 1.42
    d += f'<polygon points="{P([(CX - 150, hy), (CX + 150, hy), (CX + 560, S), (CX - 560, S)])}" fill="#4A0C1E" opacity=".75"/>'
    d += f'<polygon points="{P([(CX - 128, hy), (CX - 116, hy), (CX - 440, S), (CX - 480, S)])}" fill="url(#goldH)" opacity=".5"/><polygon points="{P([(CX + 128, hy), (CX + 116, hy), (CX + 440, S), (CX + 480, S)])}" fill="url(#goldH)" opacity=".5"/>'
    # steps up to the throne
    for i, (yw, yh) in enumerate(((1440, 60), (1470, 40))):
        d += f'<rect x="{CX - 380 - i * 60}" y="{yw}" width="{760 + i * 120}" height="{yh}" fill="{stone_mid}" stroke="#000" stroke-width="4"/><rect x="{CX - 380 - i * 60}" y="{yw}" width="{760 + i * 120}" height="6" fill="{glowc}" opacity="{.25 + .3 * k}"/>'
    fl = []
    for _ in range(12):
        ax, ay = R.uniform(0, S), R.uniform(hy + 60, S - 40)
        sc = (ay - hy) / (S - hy)
        fl.append(jag(R, ax, ay, ax + R.uniform(-420, 420) * (.4 + sc), ay + R.uniform(-30, 60) * (.4 + sc), 6, 26 * (.4 + sc)))
    d += f'<path d="{" ".join(fl)}" fill="none" stroke="{glowc}" stroke-width="16" opacity="{.3 + .4 * k}" filter="url(#b8)"/><path d="{" ".join(fl)}" fill="none" stroke="url(#fireD)" stroke-width="4" opacity="{.7 + .3 * k}"/>'
    d += f'<ellipse cx="{CX}" cy="{S + 60}" rx="{S * .7}" ry="{460 + 160 * k}" fill="url(#pool)" opacity="{.75 + .25 * k}"/>'
    # ash heaps along the bottom
    for i in range(16):
        ax, aw, ah = R.uniform(-100, S + 100), R.uniform(160, 420), R.uniform(40, 120)
        d += f'<path d="M{ax - aw / 2},{S + 10} Q{ax - aw * .2},{S - ah} {ax},{S - ah * .9} Q{ax + aw * .3},{S - ah * .7} {ax + aw / 2},{S + 10} Z" fill="#0A060C" stroke="{glowc}" stroke-opacity="{.35 + .4 * k}" stroke-width="3"/>'
    if hot:  # a wall of fire along the floor in free spins
        for i in range(22):
            fx = R.uniform(0, S)
            if 700 < fx < 1350 and R.random() < .5:
                continue
            d += f'<g opacity="{R.uniform(.55, .9):.2f}" filter="url(#b3)">{flames(fx, S + 20, R.uniform(50, 90), R.uniform(220, 420), seed=i + 60, licks=3, glow=False)}</g>'
    # ---- stone surface: mottling and pitting over the masonry, then light falling from the window ----
    d += f'<rect width="{S}" height="{S}" filter="url(#stoneTex)" opacity=".75"/><rect width="{S}" height="{S}" filter="url(#stoneLt)" opacity=".3"/>'
    d += f'<rect width="{S}" height="{S}" filter="url(#stonePit)" opacity=".16"/>'
    d += later
    for (xa, xb, op) in ((-560, -260, .55), (-200, 40, .4), (120, 400, .5), (470, 700, .35)):
        d += f'<polygon points="{P([(CX - 190, 300), (CX + 190, 300), (CX + xb * 1.6, S), (CX + xa * 1.6, S)])}" fill="url(#shaft)" opacity="{op * (.34 + .2 * k):.2f}" filter="url(#b24)"/>'
    d += f'<ellipse cx="{CX}" cy="1640" rx="520" ry="120" fill="url(#pool)" opacity="{.5 + .3 * k}"/>'
    # ---- atmosphere ----
    d += f'<rect width="{S}" height="{S}" filter="url(#smoke)" opacity="{.55 if hot else .5}"/>'
    for i in range(520 if hot else 320):
        x = R.uniform(0, S); y = S - abs(R.gauss(0, S * .42)); r = R.uniform(1.4, 5.2) * (1 + .2 * k)
        c = R.choice([AMBER, ORANGE, PINK, PALE, YELLOW])
        o = R.uniform(.3, 1)
        if r > 3.6:
            d += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r * 2.4:.1f}" fill="{ORANGE}" opacity="{o * .45:.2f}" filter="url(#b3)"/>'
        d += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{c}" opacity="{o:.2f}"/>'
    d += f'<rect width="{S}" height="{S}" filter="url(#grain)" style="mix-blend-mode:overlay"/>'
    d += f'<rect width="{S}" height="{S}" fill="url(#vig)"/>'
    open(os.path.join(OUT, name + ".svg"), "w").write(svg(d, S, defs))


# =============================================================================================
# Board frame: a cracked obsidian arch with gold inlay. viewBox 708x608, board 600x500 at (54, 54)
# =============================================================================================
FW, FH, BX, BY, BW, BH = 708, 608, 54, 54, 600, 500


def tile(x, y, s):
    """The framed stone tile behind one symbol: bevelled slab, thin gold line, cut corners."""
    c = 9
    o = lambda i: [(x + c + i, y + i), (x + s - c - i, y + i), (x + s - i, y + c + i), (x + s - i, y + s - c - i), (x + s - c - i, y + s - i), (x + c + i, y + s - i), (x + i, y + s - c - i), (x + i, y + c + i)]
    t = f'<polygon points="{P(o(0))}" fill="#050307"/>'
    t += f'<polygon points="{P(o(1.5))}" fill="url(#tile)" stroke="url(#tileHi)" stroke-width="2.2" stroke-linejoin="round"/>'
    t += f'<polygon points="{P(o(7))}" fill="#000" fill-opacity=".22" stroke="url(#goldD)" stroke-opacity=".42" stroke-width="1.1" stroke-linejoin="round"/>'
    t += f'<polygon points="{P([o(7)[7], o(7)[0], o(7)[1], (x + s * .6, y + s * .3), (x + s * .2, y + s * .5)])}" fill="#fff" opacity=".035"/>'
    return t


def frame():
    R = random.Random(5)
    defs = "".join([
        lin("panel", [(0, "#150C18", .94), (1, "#080408", .97)]),
        lin("reel", [(0, ORANGE, 0), (.7, ORANGE, .02), (1, PINK, .10)]),
        lin("obsT", [(0, "#7A6F8C"), (.3, "#3A3046"), (1, "#120D18")]),
        lin("obsB", [(0, "#1A1420"), (1, "#050308")]),
        lin("obsL", [(0, "#4B4259"), (.5, "#221B2B"), (1, "#0D0912")], 0, 0, 1, 0),
        lin("obsR", [(0, "#0D0912"), (.6, "#1D1626"), (1, "#352C42")], 0, 0, 1, 0),
        rad("inner", [(.62, "#000", 0), (1, "#000", .7)], .5, .5, .72),
        '<filter id="fsh" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#000" flood-opacity=".85"/></filter>',
        '<filter id="fb3" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>',
        '<filter id="fb7" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="7"/></filter>',
        lin("tile", [(0, "#241829"), (.5, "#150D19"), (1, "#0A060D")]),
        lin("tileHi", [(0, "#8E82A6", .55), (.5, "#8E82A6", .08), (1, "#000", .6)], 0, 0, 1, 1),
        lin("heatUp", [(0, ORANGE, 0), (.6, ORANGE, .04), (1, AMBER, .2)]),
        '<filter id="obsTex" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".05 .12" numOctaves="4" seed="8"/>'
        '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.8 0 0 0 -0.6"/></filter>'
        '<filter id="obsLt" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".05 .12" numOctaves="4" seed="8"/>'
        '<feColorMatrix values="0 0 0 0 .75  0 0 0 0 .7  0 0 0 0 .9  -1.3 0 0 0 .56"/></filter>',
        '<filter id="tileTex" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".16" numOctaves="3" seed="11"/>'
        '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.5 0 0 0 -0.55"/></filter>',
    ])
    # ---- back panel ----
    bg = f'<rect x="{BX - 8}" y="{BY - 8}" width="{BW + 16}" height="{BH + 16}" rx="10" fill="url(#panel)"/>'
    for c in range(6):
        bg += f'<rect x="{BX + c * 100 + 2}" y="{BY + 2}" width="96" height="{BH - 4}" rx="6" fill="url(#reel)"/>'
        if c:
            bg += f'<line x1="{BX + c * 100}" y1="{BY + 8}" x2="{BX + c * 100}" y2="{BY + BH - 8}" stroke="{AMBER}" stroke-opacity=".10" stroke-width="1.5"/>'
        for r in range(5):
            bg += tile(BX + c * 100 + 4, BY + r * 100 + 4, 92)
    bg += f'<rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" filter="url(#tileTex)" opacity=".6"/>'
    bg += f'<rect x="{BX}" y="{BY + BH * .45}" width="{BW}" height="{BH * .55}" fill="url(#heatUp)"/>'      # heat rising from under the board
    bg += f'<rect x="{BX - 8}" y="{BY - 8}" width="{BW + 16}" height="{BH + 16}" rx="10" fill="url(#inner)"/>'
    open(os.path.join(OUT, "cell_tile.svg"), "w").write(svg(tile(4, 4, 92), w=100, h=100, defs=defs).replace('width="100" height="100"', 'width="128" height="128"', 1))
    open(os.path.join(OUT, "frame_bg.svg"), "w").write(svg(bg, w=FW, h=FH, defs=defs))

    # ---- obsidian edge ----
    o, t = 34, 26      # outer offset from the board, slab thickness
    x0, y0, x1, y1 = BX - o, BY - o, BX + BW + o, BY + BH + o       # outer
    xi0, yi0, xi1, yi1 = x0 + t, y0 + t, x1 - t, y1 - t             # inner
    rise = 16          # the top edge rises to a shallow point: the arch
    top = [(x0, y0), (FW / 2 - 70, y0 - 4), (FW / 2, y0 - rise), (FW / 2 + 70, y0 - 4), (x1, y0), (xi1, yi0), (xi0, yi0)]
    e = '<g filter="url(#fsh)">'
    e += f'<polygon points="{P(top)}" fill="url(#obsT)"/>'
    e += f'<polygon points="{P([(x0, y1), (x1, y1), (xi1, yi1), (xi0, yi1)])}" fill="url(#obsB)"/>'
    e += f'<polygon points="{P([(x0, y0), (xi0, yi0), (xi0, yi1), (x0, y1)])}" fill="url(#obsL)"/>'
    e += f'<polygon points="{P([(x1, y0), (xi1, yi0), (xi1, yi1), (x1, y1)])}" fill="url(#obsR)"/>'
    e += '</g>'
    # chipped facets along the slabs
    for i in range(46):
        side = i % 4
        if side == 0:
            x, y = R.uniform(x0 + 20, x1 - 60), R.uniform(y0, yi0 - 10); w, h = R.uniform(20, 60), R.uniform(6, 14)
        elif side == 1:
            x, y = R.uniform(x0 + 20, x1 - 60), R.uniform(yi1, y1 - 10); w, h = R.uniform(20, 60), R.uniform(6, 14)
        elif side == 2:
            x, y = R.uniform(x0, xi0 - 10), R.uniform(y0 + 20, y1 - 60); w, h = R.uniform(6, 14), R.uniform(20, 60)
        else:
            x, y = R.uniform(xi1, x1 - 10), R.uniform(y0 + 20, y1 - 60); w, h = R.uniform(6, 14), R.uniform(20, 60)
        pts = [(x, y), (x + w, y + R.uniform(-3, 3)), (x + w * R.uniform(.5, .9), y + h), (x + R.uniform(0, 4), y + h * R.uniform(.6, 1))]
        e += f'<polygon points="{P(pts)}" fill="{R.choice(["#fff", "#fff", "#000"])}" opacity="{R.uniform(.03, .09):.3f}"/>'
    # obsidian surface: streaky grain, glassy glints across the top slab, heat from the board on the inner faces
    ring = f'M{x0},{y0} L{FW / 2 - 70},{y0 - 4} L{FW / 2},{y0 - rise} L{FW / 2 + 70},{y0 - 4} L{x1},{y0} L{x1},{y1} L{x0},{y1} Z M{xi0},{yi0} L{xi0},{yi1} L{xi1},{yi1} L{xi1},{yi0} Z'
    e += f'<clipPath id="ringClip"><path d="{ring}" clip-rule="evenodd"/></clipPath><g clip-path="url(#ringClip)">'
    e += f'<rect width="{FW}" height="{FH}" filter="url(#obsTex)" opacity=".7"/><rect width="{FW}" height="{FH}" filter="url(#obsLt)" opacity=".55"/>'
    for gx, gw in ((x0 + 90, 34), (x0 + 150, 12), (FW / 2 + 120, 46), (x1 - 110, 16)):
        e += f'<polygon points="{P([(gx, y0 - 20), (gx + gw, y0 - 20), (gx + gw - 30, yi0), (gx - 30, yi0)])}" fill="#fff" opacity=".10"/>'
        e += f'<polygon points="{P([(FW - gx, y1 + 4), (FW - gx - gw, y1 + 4), (FW - gx - gw + 30, yi1), (FW - gx + 30, yi1)])}" fill="#fff" opacity=".04"/>'
    e += f'<rect x="{xi0 - 14}" y="{yi0 - 14}" width="{xi1 - xi0 + 28}" height="{yi1 - yi0 + 28}" rx="8" fill="none" stroke="{ORANGE}" stroke-width="12" opacity=".30" filter="url(#fb7)"/>'
    e += f'<rect x="{x0}" y="{yi1 - 4}" width="{x1 - x0}" height="14" fill="{AMBER}" opacity=".28" filter="url(#fb7)"/>'
    e += '</g>'
    # bevel lines
    e += f'<polyline points="{P(top[:5])}" fill="none" stroke="#A8A0BC" stroke-opacity=".55" stroke-width="1.6"/>'
    e += f'<polyline points="{P([(x0, y1), (x0, y0)])}" fill="none" stroke="#A8A0BC" stroke-opacity=".35" stroke-width="1.6"/>'
    e += f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="none" stroke="#000" stroke-opacity=".0" stroke-width="2"/>'
    # gold inlay: inner lip and a thin outer line
    e += f'<rect x="{xi0 - 3}" y="{yi0 - 3}" width="{xi1 - xi0 + 6}" height="{yi1 - yi0 + 6}" rx="6" fill="none" stroke="{GOLD_INK}" stroke-width="7"/>'
    e += f'<rect x="{xi0 - 3}" y="{yi0 - 3}" width="{xi1 - xi0 + 6}" height="{yi1 - yi0 + 6}" rx="6" fill="none" stroke="url(#goldD)" stroke-width="4"/>'
    e += f'<polyline points="{P([(xi0 - 2, yi1 + 2), (xi0 - 2, yi0 - 2), (xi1 + 2, yi0 - 2)])}" fill="none" stroke="{PALE}" stroke-opacity=".65" stroke-width="1.1"/>'
    e += f'<polygon points="{P([(x0 + 7, y0 + 7), (FW / 2 - 70, y0 + 3), (FW / 2, y0 - rise + 8), (FW / 2 + 70, y0 + 3), (x1 - 7, y0 + 7), (x1 - 7, y1 - 7), (x0 + 7, y1 - 7)])}" fill="none" stroke="url(#goldD)" stroke-opacity=".55" stroke-width="1.5"/>'
    # cracks (dim here, bright in the glow overlay)
    cr = []
    for i in range(22):
        side = i % 4
        if side == 0:
            xa = R.uniform(x0 + 30, x1 - 30); cr.append(jag(R, xa, y0 + 1, xa + R.uniform(-30, 30), yi0 - 4, 3, 6))
        elif side == 1:
            xa = R.uniform(x0 + 30, x1 - 30); cr.append(jag(R, xa, y1 - 1, xa + R.uniform(-30, 30), yi1 + 4, 3, 6))
        elif side == 2:
            ya = R.uniform(y0 + 30, y1 - 30); cr.append(jag(R, x0 + 1, ya, xi0 - 4, ya + R.uniform(-30, 30), 3, 6))
        else:
            ya = R.uniform(y0 + 30, y1 - 30); cr.append(jag(R, x1 - 1, ya, xi1 + 4, ya + R.uniform(-30, 30), 3, 6))
    # a few long cracks that run along a slab
    for (xa, ya, xb, yb) in ((x0 + 60, y0 + 12, x0 + 220, y0 + 16), (x1 - 250, y1 - 13, x1 - 70, y1 - 9), (x0 + 13, y0 + 300, x0 + 10, y0 + 470), (x1 - 12, y0 + 90, x1 - 15, y0 + 250)):
        cr.append(jag(R, xa, ya, xb, yb, 8, 5))
    crd = " ".join(cr)
    e += f'<path d="{crd}" fill="none" stroke="#000" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" opacity=".8"/>'
    e += f'<path d="{crd}" fill="none" stroke="url(#fireD)" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" opacity=".75"/>'
    # corner caps
    for cx, cy in ((x0 + t / 2, y0 + t / 2), (x1 - t / 2, y0 + t / 2), (x0 + t / 2, y1 - t / 2), (x1 - t / 2, y1 - t / 2)):
        e += (f'<g transform="translate({cx},{cy})" filter="url(#fsh)"><polygon points="0,-22 22,0 0,22 -22,0" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="2.5" stroke-linejoin="round"/>'
              f'<polygon points="0,-22 22,0 0,0" fill="#fff" opacity=".2"/><polygon points="0,22 22,0 0,0" fill="#5A2E04" opacity=".35"/>'
              f'<polygon points="0,-10 10,0 0,10 -10,0" fill="url(#emberGem)" stroke="{GOLD_INK}" stroke-width="1.5"/><circle cx="-3" cy="-3" r="2" fill="#fff" opacity=".9"/></g>')
    # side studs
    for cx, cy in ((x0 + t / 2, FH / 2), (x1 - t / 2, FH / 2), (FW / 2, y1 - t / 2)):
        e += f'<g transform="translate({cx},{cy})"><polygon points="0,-12 12,0 0,12 -12,0" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="2"/><polygon points="0,-5 5,0 0,5 -5,0" fill="url(#emberGem)"/></g>'
    # keystone crown at the top of the arch
    e += (f'<g transform="translate({FW / 2},{y0 + 15}) scale(.86)" filter="url(#fsh)"><path d="M-50,18 L-60,-24 L-33,-6 L-19,-36 L0,-10 L19,-36 L33,-6 L60,-24 L50,18 Z" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="2.5" stroke-linejoin="round"/>'
          f'<path d="M0,-10 L19,-36 L33,-6 L60,-24 L50,18 L0,18 Z" fill="#5A2E04" opacity=".28"/>'
          f'<rect x="-50" y="6" width="100" height="12" rx="4" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="2"/>'
          f'<polygon points="0,2 9,12 0,22 -9,12" fill="url(#emberGem)" stroke="{GOLD_INK}" stroke-width="1.5"/><circle cx="-28" cy="12" r="3.5" fill="{PINK}"/><circle cx="28" cy="12" r="3.5" fill="{PINK}"/></g>')
    open(os.path.join(OUT, "frame_edge.svg"), "w").write(svg(e, w=FW, h=FH, defs=defs))

    # ---- glow overlay (additive): the cracks and inner lip burning ----
    g = f'<path d="{crd}" fill="none" stroke="{ORANGE}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" opacity=".8" filter="url(#fb7)"/>'
    g += f'<path d="{crd}" fill="none" stroke="{AMBER}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" filter="url(#fb3)"/>'
    g += f'<path d="{crd}" fill="none" stroke="{PALE}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>'
    g += f'<rect x="{xi0 - 3}" y="{yi0 - 3}" width="{xi1 - xi0 + 6}" height="{yi1 - yi0 + 6}" rx="6" fill="none" stroke="{ORANGE}" stroke-width="10" opacity=".75" filter="url(#fb7)"/>'
    g += f'<rect x="{x0 - 4}" y="{y0 - 4}" width="{x1 - x0 + 8}" height="{y1 - y0 + 8}" rx="6" fill="none" stroke="{PINK}" stroke-width="10" opacity=".45" filter="url(#fb7)"/>'
    g += f'<circle cx="{FW / 2}" cy="{y0 + 24}" r="26" fill="url(#hot)" opacity=".6"/>'
    open(os.path.join(OUT, "frame_glow.svg"), "w").write(svg(g, w=FW, h=FH, defs=defs))


if __name__ == "__main__":
    which = sys.argv[2] if len(sys.argv) > 2 else "all"
    if which in ("all", "bg"):
        background("bg_base", False)
        background("bg_feature", True)
    if which in ("all", "frame"):
        frame()
    print("scene written")
