"""Backgrounds and the board frame of the lantern festival theme.
Writes bg_base, bg_feature, frame_bg, frame_edge, frame_glow and cell_tile to build/scene/, and the points the game animates to build/scene.json."""
import json, math, os, random, sys
from lib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/scene"
os.makedirs(OUT, exist_ok=True)
S = 2048
CX = S / 2
POINTS = {"lanterns": [], "moon": {}, "wisps": []}


def hills(y, amp, seed, fill, n=9, sw=6):
    R = random.Random(seed)
    pts = [(-40, y + R.uniform(-amp, amp) * .4)]
    for i in range(1, n):
        pts.append((S * i / (n - 1), y + R.uniform(-amp, amp)))
    d = smooth(pts, closed=False, k=.9)
    return f'<path d="{d} L{S + 40},{S} L-40,{S} Z" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round"/>'


def pagoda(x, base, s, tiers=5, wall=RED, roof=NIGHT1, lit=GOLD_L):
    out = ""
    y = base
    w = 150 * s
    for t in range(tiers):
        h = 64 * s
        ww = w * (1 - t * .13)
        out += ol(f"M{x - ww * .56:.1f},{y:.1f} h{ww * 1.12:.1f} v{-h:.1f} h{-ww * 1.12:.1f} Z", wall, 6)
        for k in (-1, 0, 1):
            out += f'<rect x="{x + k * ww * .32 - ww * .09:.1f}" y="{y - h * .78:.1f}" width="{ww * .18:.1f}" height="{h * .5:.1f}" fill="{lit}" stroke="{INK}" stroke-width="3"/>'
        y -= h
        rw = ww * 1.05
        out += ol(f"M{x - rw:.1f},{y:.1f} Q{x - rw * .9:.1f},{y - 4 * s:.1f} {x - rw * 1.12:.1f},{y - 30 * s:.1f} Q{x - rw * .5:.1f},{y - 22 * s:.1f} {x - ww * .44:.1f},{y - 46 * s:.1f} "
                  f"H{x + ww * .44:.1f} Q{x + rw * .5:.1f},{y - 22 * s:.1f} {x + rw * 1.12:.1f},{y - 30 * s:.1f} Q{x + rw * .9:.1f},{y - 4 * s:.1f} {x + rw:.1f},{y:.1f} Z", roof, 6)
        out += f'<path d="M{x - rw * .92:.1f},{y - 5 * s:.1f} H{x + rw * .92:.1f}" stroke="{GOLD}" stroke-width="{5 * s:.1f}"/>'
        y -= 46 * s
    out += ol(f"M{x - 5 * s:.1f},{y:.1f} h{10 * s:.1f} v{-90 * s:.1f} h{-10 * s:.1f} Z", GOLD, 4)
    for k in range(3):
        out += f'<ellipse cx="{x:.1f}" cy="{y - (22 + k * 20) * s:.1f}" rx="{(16 - k * 3) * s:.1f}" ry="{5 * s:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>'
    return out


def torii(x, base, s, col=RED):
    out = ""
    for sx in (-1, 1):
        out += ol(f"M{x + sx * 150 * s - 18 * s:.1f},{base:.1f} L{x + sx * 140 * s - 14 * s:.1f},{base - 330 * s:.1f} h{28 * s:.1f} L{x + sx * 150 * s + 18 * s:.1f},{base:.1f} Z", col, 6)
        out += ol(f"M{x + sx * 150 * s - 26 * s:.1f},{base:.1f} h{52 * s:.1f} v{-26 * s:.1f} h{-52 * s:.1f} Z", INK, 3)
    out += ol(f"M{x - 190 * s:.1f},{base - 270 * s:.1f} h{380 * s:.1f} v{28 * s:.1f} h{-380 * s:.1f} Z", col, 6)
    out += ol(f"M{x - 240 * s:.1f},{base - 372 * s:.1f} Q{x:.1f},{base - 340 * s:.1f} {x + 240 * s:.1f},{base - 372 * s:.1f} L{x + 226 * s:.1f},{base - 326 * s:.1f} Q{x:.1f},{base - 304 * s:.1f} {x - 226 * s:.1f},{base - 326 * s:.1f} Z", col, 6)
    out += ol(f"M{x - 252 * s:.1f},{base - 392 * s:.1f} Q{x:.1f},{base - 358 * s:.1f} {x + 252 * s:.1f},{base - 392 * s:.1f} L{x + 244 * s:.1f},{base - 370 * s:.1f} Q{x:.1f},{base - 338 * s:.1f} {x - 244 * s:.1f},{base - 370 * s:.1f} Z", NIGHT0, 6)
    out += ol(f"M{x - 20 * s:.1f},{base - 326 * s:.1f} h{40 * s:.1f} v{56 * s:.1f} h{-40 * s:.1f} Z", GOLD, 5)
    return out


def lantern(x, y, s, col=RED, glow=True):
    """A small round paper lantern hanging from (x, y)."""
    out = ""
    if glow:
        out += f'<circle cx="{x:.1f}" cy="{y + 34 * s:.1f}" r="{74 * s:.1f}" fill="url(#haloGold)" opacity=".8"/>'
    out += line(f"M{x:.1f},{y:.1f} v{8 * s:.1f}", 4)
    out += f'<ellipse cx="{x:.1f}" cy="{y + 36 * s:.1f}" rx="{27 * s:.1f}" ry="{30 * s:.1f}" fill="{col}" stroke="{INK}" stroke-width="5"/>'
    out += f'<ellipse cx="{x:.1f}" cy="{y + 36 * s:.1f}" rx="{13 * s:.1f}" ry="{24 * s:.1f}" fill="{GOLD_L}" opacity=".75"/>'
    for k in (-1, 0, 1):
        out += f'<path d="M{x - 26 * s:.1f},{y + (36 + k * 13) * s:.1f} q{26 * s:.1f},{6 * s:.1f} {52 * s:.1f},0" fill="none" stroke="{INK}" stroke-width="2" opacity=".5"/>'
    out += f'<rect x="{x - 12 * s:.1f}" y="{y + 4 * s:.1f}" width="{24 * s:.1f}" height="{7 * s:.1f}" fill="{INK}"/><rect x="{x - 12 * s:.1f}" y="{y + 62 * s:.1f}" width="{24 * s:.1f}" height="{7 * s:.1f}" fill="{INK}"/>'
    out += line(f"M{x:.1f},{y + 69 * s:.1f} v{14 * s:.1f}", 3, GOLD)
    return out


def string(x0, y0, x1, y1, sag, n, s, cols=(RED, GOLD, RED, PINK), record=True):
    """A cord of lanterns from one point to another."""
    out = line(f"M{x0},{y0} Q{(x0 + x1) / 2},{(y0 + y1) / 2 + sag * 2} {x1},{y1}", 5)
    for i in range(n):
        t = (i + .5) / n
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + x1) / 2 + t * t * x1
        y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * ((y0 + y1) / 2 + sag * 2) + t * t * y1
        out += lantern(x, y, s, cols[i % len(cols)], glow=False)
        if record:
            POINTS["lanterns"].append({"x": round(x / S, 4), "y": round((y + 36 * s) / S, 4), "size": round(60 * s / S, 4)})
    return out


def branch(x, y, sx, seed):
    """A cherry bough reaching in from a top corner."""
    R = random.Random(seed)
    out = ""
    limbs = [[(x, y), (x + sx * 150, y + 70), (x + sx * 320, y + 96), (x + sx * 470, y + 170)],
             [(x + sx * 150, y + 70), (x + sx * 230, y + 180), (x + sx * 250, y + 300)],
             [(x + sx * 320, y + 96), (x + sx * 420, y + 60), (x + sx * 540, y + 76)]]
    for i, l in enumerate(limbs):
        out += line(smooth(l, closed=False), 30 - i * 8) + line(smooth(l, closed=False), 18 - i * 6, "#3A2430")
    for l in limbs:
        for k in range(9):
            t = R.random()
            i = min(len(l) - 2, int(t * (len(l) - 1)))
            f = t * (len(l) - 1) - i
            bx, by = lerp(l[i][0], l[i + 1][0], f) + R.uniform(-60, 60), lerp(l[i][1], l[i + 1][1], f) + R.uniform(-50, 60)
            out += sakura(bx, by, R.uniform(24, 40), R.choice([PINK, PINK_L, WHITE]), RED, 4, R.uniform(0, 72))
    return out


def stall(x, base, w, h, col, flip=1):
    """A festival stall: striped awning, counter, a lit window."""
    out = ol(f"M{x},{base} h{w} v{-h * .62} h{-w} Z", "#3A2430", 6)
    out += f'<rect x="{x + w * .1}" y="{base - h * .56}" width="{w * .8}" height="{h * .34}" fill="{GOLD_L}" stroke="{INK}" stroke-width="5"/>'
    out += ol(f"M{x},{base - h * .18} h{w} v{h * .18} h{-w} Z", PAPER_DD, 6)
    n = 6
    for i in range(n):
        x0 = x - w * .06 + i * w * 1.12 / n
        out += ol(f"M{x0},{base - h * .62} h{w * 1.12 / n} l{-w * .02},{-h * .3} h{-w * 1.12 / n + w * .04} Z", col if i % 2 == 0 else PAPER, 5)
        out += ol(f"M{x0},{base - h * .62} h{w * 1.12 / n} a{w * .56 / n},{h * .07} 0 0 1 {-w * 1.12 / n},0 Z", col if i % 2 == 0 else PAPER, 5)
    return out


def background(name, feature):
    R = random.Random(11)
    sky = [(0, "#070A1E"), (.3, NIGHT1), (.52, "#2B3F8A"), (.66, "#4D73B8")] if not feature else [(0, "#12061F"), (.3, "#3A1450"), (.52, "#8A2B5E"), (.66, "#E0633F")]
    defs = "".join([
        lin("sky", sky + [(1, sky[-1][1])]),
        rad("moonGlow", [(0, PAPER, .5), (.5, GOLD_L if not feature else RED_L, .16), (1, PAPER, 0)]),
        lin("ground", [(0, "#1B2046" if not feature else "#2C1238"), (1, "#080A1C")]),
        lin("fade", [(0, "#060818", 0), (1, "#060818", .75)]),
    ])
    d = f'<rect width="{S}" height="{S}" fill="url(#sky)"/>'
    # stars: a scatter of small squares, as flecks of bare paper
    for _ in range(170):
        x, y, r = R.uniform(0, S), R.uniform(0, 980), R.choice([2, 2, 3, 4])
        d += f'<rect x="{x:.0f}" y="{y:.0f}" width="{r}" height="{r}" fill="{PAPER}" opacity="{R.uniform(.35, .9):.2f}" transform="rotate(45 {x:.0f} {y:.0f})"/>'
    # moon
    mx, my, mr = CX, 520, 250
    POINTS["moon"] = {"x": mx / S, "y": my / S, "size": round(mr * 2 / S, 4)}
    d += f'<circle cx="{mx}" cy="{my}" r="{mr * 2.2}" fill="url(#moonGlow)"/>'
    d += f'<circle cx="{mx}" cy="{my}" r="{mr}" fill="{PAPER if not feature else "#FFD9A0"}" stroke="{INK}" stroke-width="7"/>'
    d += f'<circle cx="{mx - 70}" cy="{my - 50}" r="52" fill="{PAPER_D}" opacity=".5"/><circle cx="{mx + 90}" cy="{my + 60}" r="34" fill="{PAPER_D}" opacity=".5"/><circle cx="{mx + 30}" cy="{my - 120}" r="22" fill="{PAPER_D}" opacity=".5"/>'
    # cloud bands
    cc = PAPER if not feature else PINK_L
    for x, y, w, h, op in ((150, 330, 520, 60, .9), (1420, 250, 470, 54, .9), (700, 640, 380, 44, 1), (1180, 420, 300, 40, 1), (-60, 600, 430, 50, .85), (1650, 560, 460, 52, .85),
                           (380, 150, 330, 40, .7), (1060, 120, 280, 36, .7)):
        d += cloud(x, y, w, h, cc, 6, op)
    # the mountain and far hills
    d += ol(f"M{CX - 760},1140 L{CX - 150},640 Q{CX - 100},610 {CX - 60},640 L{CX},622 L{CX + 60},644 Q{CX + 110},612 {CX + 160},650 L{CX + 760},1140 Z", NIGHT2 if not feature else "#5A2A6A", 7)
    d += ol(f"M{CX - 150},640 Q{CX - 100},610 {CX - 60},640 L{CX},622 L{CX + 60},644 Q{CX + 110},612 {CX + 160},650 L{CX + 250},724 L{CX + 170},700 L{CX + 110},760 L{CX + 40},706 L{CX - 30},770 L{CX - 100},704 L{CX - 170},748 L{CX - 240},714 Z", PAPER, 6)
    d += hills(1010, 50, 3, NIGHT1 if not feature else "#3E1C52")
    d += hills(1090, 40, 5, "#101638" if not feature else "#2B1240")
    # pagodas, the gate and the lantern cords
    d += pagoda(290, 1220, 1.5) + pagoda(S - 290, 1220, 1.5)
    d += pagoda(620, 1160, .8, 3, RED_D) + pagoda(S - 620, 1160, .8, 3, RED_D)
    d += torii(CX, 1330, 1.25)
    d += f'<rect y="1200" width="{S}" height="{S - 1200}" fill="url(#ground)"/>'
    d += line(f"M0,1200 H{S}", 7)
    # the paved way to the gate, in the wave pattern
    way = f"M{CX - 190},1210 L{CX + 190},1210 L{CX + 760},{S} L{CX - 760},{S} Z"
    d += f'<clipPath id="way"><path d="{way}"/></clipPath><g clip-path="url(#way)">' + seigaiha(CX - 800, 1210, 1600, 840, 46, NIGHT2 if not feature else "#5A2A6A", NIGHT1 if not feature else "#3A1450") + '</g>'
    d += f'<path d="{way}" fill="none" stroke="{INK}" stroke-width="7"/>'
    d += torii(CX, 1330, 1.25)
    # stalls along both sides
    for sx in (-1, 1):
        for k, (ox, w, h, col) in enumerate(((930, 330, 300, RED), (560, 290, 270, TEAL_D), (240, 260, 250, GOLD_D))):
            x = CX + sx * ox - w / 2
            d += stall(x, 1420 + k * 6, w, h, col)
            d += lantern(x + w * .5, 1420 + k * 6 - h * 1.02, .9, RED if k % 2 else GOLD)
            POINTS["lanterns"].append({"x": round((x + w * .5) / S, 4), "y": round((1420 + k * 6 - h * 1.02 + 32) / S, 4), "size": round(54 / S, 4)})
    for sx in (-1, 1):
        d += string(CX + sx * 1040, 700, CX + sx * 330, 820, 60, 7, 1.25)
        d += string(CX + sx * 1040, 470, CX + sx * 60, 250, 90, 9, 1.0)
        d += string(CX + sx * 1030, 1060, CX + sx * 280, 1010, 40, 6, .8)
    d += branch(-30, 60, 1, 4) + branch(S + 30, 90, -1, 9)
    # foreground: dark roofs at the very bottom corners, then a fade so the control bar reads
    for sx in (-1, 1):
        x = CX + sx * 820
        d += ol(f"M{x - 420},{S} L{x - 360},1760 Q{x},1650 {x + 360},1760 L{x + 420},{S} Z", NIGHT0, 7)
        d += f'<path d="M{x - 350},1764 Q{x},1660 {x + 350},1764" fill="none" stroke="{GOLD}" stroke-width="8"/>'
    if feature:   # foxfire rising across the scene
        for i in range(14):
            x, y, h = R.uniform(80, S - 80), R.uniform(640, 1480), R.uniform(70, 130)
            # only the place is kept: the game draws the live flame there
            POINTS["wisps"].append({"x": round(x / S, 4), "y": round(y / S, 4), "size": round(h / S, 4)})
    d += f'<rect y="1500" width="{S}" height="{S - 1500}" fill="url(#fade)"/>'
    d = f'<g filter="url(#grain)">{d}</g>'
    open(os.path.join(OUT, name + ".svg"), "w").write(svg(d, S, defs))


# =============================================================================================
FW, FH, BX, BY, BW, BH = 708, 608, 54, 54, 600, 500


def tile(x, y, s):
    """The panel behind one symbol: a flat indigo square with a thin key line."""
    t = f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="9" fill="#0C1130"/>'
    t += f'<rect x="{x + 1.5}" y="{y + 1.5}" width="{s - 3}" height="{s - 3}" rx="8" fill="#161D4A" stroke="#2C3A78" stroke-width="1.6"/>'
    t += f'<rect x="{x + 7}" y="{y + 7}" width="{s - 14}" height="{s - 14}" rx="5" fill="none" stroke="{GOLD}" stroke-opacity=".22" stroke-width="1"/>'
    return t


def frame():
    defs = "".join([
        lin("panel", [(0, "#0A0E28", .95), (1, "#070919", .97)]),
        rad("inner", [(.66, "#000", 0), (1, "#000", .55)], .5, .5, .72),
        '<filter id="fsh" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#04050F" flood-opacity=".8"/></filter>',
        '<filter id="fb3" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>',
        '<filter id="fb7" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="7"/></filter>',
    ])
    bg = f'<rect x="{BX - 8}" y="{BY - 8}" width="{BW + 16}" height="{BH + 16}" rx="8" fill="url(#panel)"/>'
    for c in range(6):
        for r in range(5):
            bg += tile(BX + c * 100 + 4, BY + r * 100 + 4, 92)
    bg += f'<rect x="{BX - 8}" y="{BY - 8}" width="{BW + 16}" height="{BH + 16}" rx="8" fill="url(#inner)"/>'
    open(os.path.join(OUT, "cell_tile.svg"), "w").write(svg(tile(4, 4, 92), w=100, h=100, pw=128, ph=128))
    open(os.path.join(OUT, "frame_bg.svg"), "w").write(svg(bg, w=FW, h=FH, defs=defs))

    # ---- the lacquered gate around the board ----
    sw = 3.5
    st = f'stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round"'
    x0, y0, x1, y1 = BX - 12, BY - 12, BX + BW + 12, BY + BH + 12      # inner edge of the wood
    e = '<g filter="url(#fsh)">'
    # posts
    for sx, px in ((-1, x0 - 24), (1, x1)):
        e += f'<rect x="{px}" y="{y0 - 6}" width="24" height="{y1 - y0 + 12}" fill="{RED}" {st}/>'
        e += f'<rect x="{px + (15 if sx > 0 else 3)}" y="{y0 - 6}" width="6" height="{y1 - y0 + 12}" fill="{RED_D if sx > 0 else RED_L}" opacity=".8"/>'
        for yy in (y0 + 70, (y0 + y1) / 2 - 9, y1 - 88):
            e += f'<rect x="{px - 2}" y="{yy}" width="28" height="18" fill="{GOLD}" {st}/><rect x="{px + 2}" y="{yy + 6}" width="20" height="4" fill="{GOLD_D}"/>'
        e += f'<rect x="{px - 5}" y="{y1 - 12}" width="34" height="30" rx="3" fill="{NIGHT0}" {st}/><rect x="{px - 1}" y="{y1 - 6}" width="26" height="5" fill="{GOLD}"/>'
    # sill
    e += f'<rect x="{x0 - 30}" y="{y1}" width="{x1 - x0 + 60}" height="18" rx="3" fill="{RED}" {st}/><rect x="{x0 - 28}" y="{y1 + 11}" width="{x1 - x0 + 56}" height="5" fill="{RED_D}"/>'
    for k in range(9):
        cx = lerp(x0 + 30, x1 - 30, k / 8)
        e += f'<circle cx="{cx}" cy="{y1 + 9}" r="4" fill="{GOLD}" stroke="{INK}" stroke-width="2"/>'
    # the two top beams, the upper one curved up at its ends
    e += f'<rect x="{x0 - 30}" y="{y0 - 20}" width="{x1 - x0 + 60}" height="20" fill="{RED}" {st}/><rect x="{x0 - 28}" y="{y0 - 7}" width="{x1 - x0 + 56}" height="5" fill="{RED_D}"/>'
    xa, xb = 8, FW - 8
    e += (f'<path d="M{xa},{y0 - 40} Q{FW / 2},{y0 - 26} {xb},{y0 - 40} L{xb - 8},{y0 - 18} Q{FW / 2},{y0 - 12} {xa + 8},{y0 - 18} Z" fill="{NIGHT0}" {st}/>'
          f'<path d="M{xa + 4},{y0 - 34} Q{FW / 2},{y0 - 21} {xb - 4},{y0 - 34}" fill="none" stroke="{GOLD}" stroke-width="4"/>')
    for sx, px in ((-1, xa + 2), (1, xb - 2)):
        e += f'<circle cx="{px + (10 if sx < 0 else -10)}" cy="{y0 - 29}" r="7" fill="{GOLD}" {st}/>'
    # thin gold lip on the inside
    e += f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="none" stroke="{INK}" stroke-width="5"/>'
    e += f'<rect x="{x0 + 1}" y="{y0 + 1}" width="{x1 - x0 - 2}" height="{y1 - y0 - 2}" fill="none" stroke="{GOLD}" stroke-width="2.2"/>'
    e += '</g>'
    # two small lanterns hang from the beam ends
    for px in (x0 - 12, x1 + 12):
        e += f'<g transform="translate({px},{y0 + 2}) scale(.42)">{lantern(0, 0, 1, RED, glow=False)}</g>'
    open(os.path.join(OUT, "frame_edge.svg"), "w").write(svg(f'<g filter="url(#grain)">{e}</g>', w=FW, h=FH, defs=defs))

    # ---- glow overlay (additive): lantern light along the inner lip ----
    g = f'<rect x="{x0 - 2}" y="{y0 - 2}" width="{x1 - x0 + 4}" height="{y1 - y0 + 4}" fill="none" stroke="{GOLD}" stroke-width="10" opacity=".75" filter="url(#fb7)"/>'
    g += f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="none" stroke="{GOLD_L}" stroke-width="2.5" filter="url(#fb3)"/>'
    g += f'<path d="M{xa + 4},{y0 - 34} Q{FW / 2},{y0 - 21} {xb - 4},{y0 - 34}" fill="none" stroke="{TEAL}" stroke-width="9" opacity=".6" filter="url(#fb7)"/>'
    for px in (x0 - 12, x1 + 12):
        g += f'<circle cx="{px}" cy="{y0 + 18}" r="30" fill="url(#hot)" opacity=".7"/>'
    open(os.path.join(OUT, "frame_glow.svg"), "w").write(svg(g, w=FW, h=FH, defs=defs))


if __name__ == "__main__":
    background("bg_base", False)
    base_points = json.loads(json.dumps(POINTS))
    POINTS["lanterns"] = []
    background("bg_feature", True)
    base_points["wisps"] = POINTS["wisps"]
    frame()
    json.dump(base_points, open(os.path.join(os.path.dirname(OUT.rstrip("/")), "scene.json"), "w"), indent=1)
    print("scene written")
