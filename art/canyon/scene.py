"""Backgrounds and the board frame of the Coyote Canyon theme.
Writes bg_base (high noon), bg_feature (the showdown at sunset), frame_bg, frame_edge, frame_glow and cell_tile to
build/scene/, and the points the game animates to build/scene.json."""
import json, math, os, random, sys
from lib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/scene"
os.makedirs(OUT, exist_ok=True)
S = 2048
CX = S / 2
HZ = 1230                     # the horizon
POINTS = {"sun": {}, "clouds": [], "windows": [], "road": {}}
LW = 7


def tone(c, feature, k=.55, to="#3A1450"):
    """Sunset pulls every colour toward plum."""
    return mix(c, to, k) if feature else c


def cloud(x, y, s, col=WHITE, shade="#D6EEF0", op=1.0):
    """A cartoon cloud: a heap of circles on a flat base, one outline round the lot."""
    blobs = [(-120, 0, 62), (-50, -44, 80), (40, -60, 92), (120, -20, 70), (180, 6, 50)]
    out = f'<g opacity="{op}">'
    base = f'<rect x="{x - 170 * s:.1f}" y="{y - 10 * s:.1f}" width="{400 * s:.1f}" height="{66 * s:.1f}" rx="{33 * s:.1f}"'
    out += "".join(f'<circle cx="{x + bx * s:.1f}" cy="{y + by * s:.1f}" r="{br * s + LW:.1f}" fill="{INK}"/>' for bx, by, br in blobs)
    out += base.replace(f'x="{x - 170 * s:.1f}"', f'x="{x - 170 * s - LW:.1f}"').replace(f'y="{y - 10 * s:.1f}"', f'y="{y - 10 * s - LW:.1f}"') \
        .replace(f'width="{400 * s:.1f}"', f'width="{400 * s + 2 * LW:.1f}"').replace(f'height="{66 * s:.1f}"', f'height="{66 * s + 2 * LW:.1f}"') + f' fill="{INK}"/>'
    out += base + f' fill="{shade}"/>'
    out += "".join(f'<circle cx="{x + bx * s:.1f}" cy="{y + by * s:.1f}" r="{br * s:.1f}" fill="{shade}"/>' for bx, by, br in blobs)
    out += "".join(f'<circle cx="{x + (bx - 8) * s:.1f}" cy="{y + (by - 10) * s:.1f}" r="{br * s * .86:.1f}" fill="{col}"/>' for bx, by, br in blobs)
    return out + '</g>'


def mesa(x, base, w, h, col, dark, light, seed=1, sw=LW):
    """A flat-topped butte with stepped sides and bands of rock."""
    R = random.Random(seed)
    top = base - h
    right = [(x + w * .22, top), (x + w * .26, top + h * .22), (x + w * .34, top + h * .26), (x + w * .36, top + h * .55), (x + w * .46, top + h * .6), (x + w * .5, base)]
    pts = [(x - px + x, py) for px, py in reversed(right)]
    pts = [(2 * x - px, py + R.uniform(-.03, .03) * h) for px, py in reversed(right)][:-0 or None]
    pts[0] = (2 * x - right[-1][0], base)
    d = poly_d(pts + right)
    ins = ""
    for k in range(1, 6):
        y = top + h * k / 6 + R.uniform(-8, 8)
        ins += f'<path d="M{x - w},{y:.1f} q{w * .5:.1f},{R.uniform(-14, 14):.1f} {w:.1f},0 t{w:.1f},0" fill="none" stroke="{dark}" stroke-width="{sw * 1.3:.1f}" opacity=".7"/>'
    ins += f'<rect x="{x - w}" y="{top - 10}" width="{2 * w}" height="{h * .09:.1f}" fill="{light}"/>'
    return cel(d, col, dark, None, sw, dx=-w * .07, dy=0, inside=ins)


def cactus(x, base, s, col=GREEN, dark=GREEN_D, light=GREEN_L, arms=(1, 1), sw=LW):
    paths = [(f"M{x},{base} V{base - 250 * s:.1f}", 58 * s)]
    if arms[0]:
        paths.append((f"M{x},{base - 110 * s:.1f} H{x - 76 * s:.1f} V{base - 190 * s:.1f}", 40 * s))
    if arms[1]:
        paths.append((f"M{x},{base - 150 * s:.1f} H{x + 76 * s:.1f} V{base - 236 * s:.1f}", 40 * s))
    out = "".join(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + sw * 2:.1f}" stroke-linecap="round" stroke-linejoin="round"/>' for d, w in paths)
    out += f'<rect x="{x - 29 * s - sw:.1f}" y="{base - 30 * s:.1f}" width="{58 * s + 2 * sw:.1f}" height="{30 * s:.1f}" fill="{INK}"/>'
    out += "".join(f'<path d="{d}" fill="none" stroke="{dark}" stroke-width="{w:.1f}" stroke-linecap="round" stroke-linejoin="round"/>' for d, w in paths)
    out += f'<rect x="{x - 29 * s:.1f}" y="{base - 30 * s:.1f}" width="{58 * s:.1f}" height="{30 * s + 2:.1f}" fill="{dark}"/>'
    out += "".join(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w * .7:.1f}" stroke-linecap="round" stroke-linejoin="round" transform="translate({-5 * s:.1f},{-3 * s:.1f})"/>' for d, w in paths)
    out += f'<path d="M{x - 10 * s:.1f},{base - 236 * s:.1f} V{base - 20 * s:.1f}" stroke="{light}" stroke-width="{6 * s:.1f}" stroke-linecap="round" opacity=".8"/>'
    return out


def rock(x, base, w, h, col, dark, seed=1):
    R = random.Random(seed)
    pts = [(x - w / 2, base), (x - w * .42, base - h * .6), (x - w * .12, base - h), (x + w * .22, base - h * .82), (x + w * .46, base - h * .4), (x + w / 2, base)]
    return cel(poly_d(pts), col, dark, None, LW, dx=-w * .12, dy=-4)


def window(x, y, w, h, lit, frame=WOOD_D, record=True, sw=5):
    if record:
        POINTS["windows"].append({"x": round((x + w / 2) / S, 4), "y": round((y + h / 2) / S, 4), "w": round(w / S, 4), "h": round(h / S, 4)})
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{lit}" stroke="{INK}" stroke-width="{sw}"/>'
    out += f'<path d="M{x + w / 2},{y} v{h} M{x},{y + h / 2} h{w}" stroke="{INK}" stroke-width="{sw - 1}"/>'
    return out + f'<rect x="{x - 8}" y="{y + h}" width="{w + 16}" height="10" fill="{frame}" stroke="{INK}" stroke-width="{sw - 1}"/>'


def building(x, base, w, h, col, dark, light, name, feature, top="step", roof=CLAY, seed=1):
    """A false-front shop: plank wall, a tall front with a sign, a porch on posts."""
    R = random.Random(seed)
    lit = GOLD_L if feature else "#4B7A8C"
    c, dk, lt = tone(col, feature, .4), tone(dark, feature, .45), tone(light, feature, .3)
    out = ""
    fh = h * 1.28
    if top == "step":
        front = [(x, base), (x, base - h), (x + w * .12, base - h), (x + w * .12, base - fh * .93), (x + w * .3, base - fh * .93), (x + w * .3, base - fh),
                 (x + w * .7, base - fh), (x + w * .7, base - fh * .93), (x + w * .88, base - fh * .93), (x + w * .88, base - h), (x + w, base - h), (x + w, base)]
        d = poly_d(front)
    else:
        d = f"M{x},{base} V{base - h} Q{x + w / 2},{base - fh * 1.12} {x + w},{base - h} V{base} Z"
    ins = "".join(f'<path d="M{x - 10},{y:.1f} H{x + w + 10}" stroke="{dk}" stroke-width="4" opacity=".75"/>' for y in [base - h * k / 9 for k in range(1, 12)])
    out += cel(d, c, dk, None, LW, dx=-w * .06, dy=0, inside=ins)
    # the sign
    sw_, sh = w * .62, h * .16
    sy = base - h * 1.04
    out += cel(rrect_d(x + (w - sw_) / 2, sy, sw_, sh, 6), tone(CREAM, feature, .25), tone(CREAM_D, feature, .3), None, 5, dx=0, dy=-sh * .2)
    out += f'<text x="{x + w / 2}" y="{sy + sh * .78:.1f}" font-family="Rye" font-size="{sh * .74:.1f}" text-anchor="middle" fill="{tone(RED_D, feature, .3)}">{name}</text>'
    # upper windows
    for k in (-1, 1):
        out += window(x + w / 2 + k * w * .25 - w * .08, base - h * .8, w * .16, h * .2, lit)
    # porch roof and posts
    py = base - h * .46
    out += cel(poly_d([(x - w * .08, py), (x + w * 1.08, py), (x + w * 1.02, py - h * .1), (x - w * .02, py - h * .1)]), tone(roof, feature, .4), tone(mix(roof, INK, .4), feature, .4), None, LW, dx=0, dy=-h * .04)
    for k in range(4):
        px = x - w * .04 + k * w * 1.08 / 3
        out += f'<rect x="{px - 7:.1f}" y="{py}" width="14" height="{base - py:.1f}" fill="{lt}" stroke="{INK}" stroke-width="5"/>'
    # door and a low window
    out += f'<rect x="{x + w * .42:.1f}" y="{base - h * .36:.1f}" width="{w * .16:.1f}" height="{h * .36:.1f}" fill="{dk}" stroke="{INK}" stroke-width="5"/>'
    out += f'<path d="M{x + w * .42:.1f},{base - h * .2:.1f} h{w * .16:.1f}" stroke="{INK}" stroke-width="4"/>'
    out += window(x + w * .12, base - h * .34, w * .18, h * .18, lit) + window(x + w * .7, base - h * .34, w * .18, h * .18, lit)
    out += f'<rect x="{x - w * .1:.1f}" y="{base - 12}" width="{w * 1.2:.1f}" height="16" fill="{lt}" stroke="{INK}" stroke-width="5"/>'
    return out


def water_tower(x, base, s, feature):
    c, dk = tone(WOOD, feature, .4), tone(WOOD_D, feature, .45)
    out = ""
    for k in (-1, 1):
        out += line(f"M{x + k * 30 * s},{base - 260 * s} L{x + k * 78 * s},{base}", 12 * s + 8) + line(f"M{x + k * 30 * s},{base - 260 * s} L{x + k * 78 * s},{base}", 10 * s, dk)
    out += line(f"M{x - 58 * s},{base - 110 * s} L{x + 66 * s},{base - 60 * s} M{x + 58 * s},{base - 110 * s} L{x - 66 * s},{base - 60 * s}", 6, INK)
    tank = rrect_d(x - 90 * s, base - 430 * s, 180 * s, 180 * s, 8)
    ins = "".join(f'<path d="M{x + k * 30 * s},{base - 440 * s} v{200 * s}" stroke="{dk}" stroke-width="4"/>' for k in (-2, -1, 0, 1, 2))
    out += cel(tank, c, dk, None, LW, dx=-22 * s, dy=0, inside=ins)
    for yy in (380, 300):
        out += f'<rect x="{x - 94 * s}" y="{base - yy * s}" width="{188 * s}" height="{12 * s}" fill="{tone(STEEL, feature, .4)}" stroke="{INK}" stroke-width="4"/>'
    out += cel(poly_d([(x - 110 * s, base - 428 * s), (x, base - 520 * s), (x + 110 * s, base - 428 * s)]), tone(CLAY, feature, .4), tone(CLAY_D, feature, .4), None, LW, dx=-20 * s, dy=0)
    return out


def background(name, feature):
    R = random.Random(21)
    sky = [(0, "#1FA4C4"), (.3, SKY0), (.5, SKY1), (.62, "#D8F4DC")] if not feature else [(0, "#2A0F4A"), (.25, "#7A1F6A"), (.45, "#E0443E"), (.6, "#FFB340")]
    defs = "".join([
        lin("sky", sky + [(1, sky[-1][1])]),
        rad("sunGlow", [(0, WHITE if not feature else GOLD_L, .85), (.45, GOLD_L if not feature else RED_L, .35), (1, GOLD_L if not feature else RED, 0)]),
        lin("ground", [(0, SAND if not feature else "#C4573F"), (1, SAND_D if not feature else "#6A2648")]),
        lin("fade", [(0, "#2A0F0C", 0), (1, "#2A0F0C", .82)]),
    ])
    d = f'<rect width="{S}" height="{S}" fill="url(#sky)"/>'
    # the sun stands behind the board: straight overhead at noon, huge and low for the showdown
    sx_, sy_, sr = (CX, 470, 190) if not feature else (CX, 900, 430)
    POINTS["sun" if not feature else "sun_feature"] = {"x": sx_ / S, "y": sy_ / S, "size": round(sr * 2 / S, 4)}
    d += f'<circle cx="{sx_}" cy="{sy_}" r="{sr * 2.6}" fill="url(#sunGlow)"/>'
    d += rays(sx_, sy_, sr * 1.12, sr * 2.5, 20, WHITE if not feature else GOLD_L, .3 if not feature else .22, sr * 1.9)
    d += f'<circle cx="{sx_}" cy="{sy_}" r="{sr}" fill="{GOLD_L if not feature else "#FF5A3C"}" stroke="{INK}" stroke-width="{LW}"/>'
    d += f'<circle cx="{sx_ - sr * .12}" cy="{sy_ - sr * .12}" r="{sr * .8}" fill="{WHITE if not feature else "#FF8A4A"}" opacity=".7"/>'
    if not feature:
        for x, y, s_, op in ((250, 330, 1.0, 1), (1700, 250, 1.2, 1), (1340, 600, .7, .95), (560, 640, .6, .95), (60, 760, .8, .9), (1900, 790, .7, .9), (930, 160, .55, .9)):
            POINTS["clouds"].append({"x": round(x / S, 4), "y": round(y / S, 4), "size": round(400 * s_ / S, 4)})
            d += cloud(x, y, s_, op=op)
    else:
        for x, y, s_ in ((250, 330, 1.0), (1700, 250, 1.2), (1340, 560, .7), (560, 600, .6), (930, 160, .55)):
            d += cloud(x, y, s_, "#FF9A6A", "#B8406A", .95)
    # far mesas, then the nearer buttes framing the town
    far, far_d = ("#B99AD6", "#9478BE") if not feature else ("#6A2A6E", "#4E1C58")
    for x, w, h, sd in ((180, 520, 300, 2), (760, 380, 200, 3), (1300, 440, 240, 4), (1880, 560, 320, 5)):
        d += mesa(x, HZ, w, h, far, far_d, mix(far, WHITE, .3), sd, 6)
    mid, mid_d, mid_l = (CLAY_L, CLAY, "#FFC08A") if not feature else ("#8A2A4E", "#5E1A42", "#C24A4A")
    d += mesa(-40, HZ + 20, 900, 640, mid, mid_d, mid_l, 7)
    d += mesa(S + 60, HZ + 20, 980, 720, mid, mid_d, mid_l, 9)
    d += mesa(520, HZ + 10, 300, 330, mid, mid_d, mid_l, 11)
    d += mesa(1560, HZ + 10, 280, 280, mid, mid_d, mid_l, 13)
    # the ground and the road that runs out to the horizon
    d += f'<rect y="{HZ}" width="{S}" height="{S - HZ}" fill="url(#ground)"/>' + line(f"M0,{HZ} H{S}", LW)
    road = f"M{CX - 70},{HZ} L{CX + 70},{HZ} L{CX + 620},{S} L{CX - 620},{S} Z"
    POINTS["road"] = {"x": .5, "y": HZ / S}
    d += flat(road, SAND_L if not feature else "#E0704A") + f'<path d="{road}" fill="none" stroke="{INK}" stroke-width="{LW}"/>'
    for k in range(7):   # wheel ruts
        t = k / 7
        y = HZ + 30 + (S - HZ) * t ** 1.5
        hw = 70 + (620 - 70) * (y - HZ) / (S - HZ)
        d += line(f"M{CX - hw * .5:.1f},{y:.1f} h{hw * .22:.1f} M{CX + hw * .3:.1f},{y + 12:.1f} h{hw * .2:.1f}", 6, SAND_D if not feature else "#8A3046", .8)
    # the town: three fronts on each side of the road, a water tower behind
    d += water_tower(CX - 600, HZ + 6, 1.0, feature) + water_tower(CX + 760, HZ + 4, .8, feature)
    for side, shops in ((-1, (("BANK", 250, 330, 360, BLUE, BLUE_D, BLUE_L, "step"), ("SALOON", 590, 380, 400, RED, RED_D, RED_L, "arch"), ("STORE", 960, 300, 320, GREEN, GREEN_D, GREEN_L, "step"))),
                        (1, (("HOTEL", 250, 330, 380, PURPLE, PURPLE_D, PURPLE_L, "arch"), ("SHERIFF", 590, 380, 340, GOLD, GOLD_D, GOLD_L, "step"), ("LIVERY", 960, 300, 320, TEAL, TEAL_D, TEAL_L, "step")))):
        for k, (nm, ox, w, h, c, dk, lt, top) in enumerate(reversed(shops)):
            x = CX + side * ox - w / 2
            d += building(x, HZ + 150 - k * 40 + 80, w, h, c, dk, lt, nm, feature, top, seed=k)
    # desert dressing
    gc, gd, gl = (GREEN, GREEN_D, GREEN_L) if not feature else ("#3E5A5A", "#24383E", "#6A8A7A")
    rc, rd = (CLAY_L, CLAY) if not feature else ("#8A2A4E", "#5E1A42")
    for x, b, s_, arms in ((90, 1560, 1.3, (1, 1)), (S - 100, 1540, 1.4, (1, 1)), (330, 1680, .8, (0, 1)), (S - 380, 1700, .9, (1, 0)), (700, 1500, .55, (1, 1)), (S - 730, 1490, .5, (1, 1))):
        d += cactus(x, b, s_, gc, gd, gl, arms)
    for x, b, w, h, sd in ((210, 1600, 170, 80, 1), (S - 230, 1590, 200, 90, 2), (520, 1740, 130, 60, 3), (S - 560, 1760, 150, 70, 4)):
        d += rock(x, b, w, h, rc, rd, sd)
    # a hitching rail in the foreground corners, then the fade so the control bar reads
    wc, wd = tone(WOOD, feature, .4), tone(WOOD_D, feature, .45)
    for side in (-1, 1):
        x0 = CX + side * 1020
        x1 = CX + side * 560
        for px in (x0, (x0 + x1) / 2, x1):
            d += f'<rect x="{px - 16}" y="1760" width="32" height="300" fill="{wd}" stroke="{INK}" stroke-width="{LW}"/>'
        d += f'<rect x="{min(x0, x1) - 30}" y="1790" width="{abs(x1 - x0) + 60}" height="34" rx="8" fill="{wc}" stroke="{INK}" stroke-width="{LW}"/>'
        d += f'<rect x="{min(x0, x1) - 30}" y="1880" width="{abs(x1 - x0) + 60}" height="30" rx="8" fill="{wc}" stroke="{INK}" stroke-width="{LW}"/>'
    d += f'<rect y="1560" width="{S}" height="{S - 1560}" fill="url(#fade)"/>'
    open(os.path.join(OUT, name + ".svg"), "w").write(svg(d, S, defs))


# =============================================================================================
FW, FH, BX, BY, BW, BH = 708, 608, 54, 54, 600, 500
TILE_A, TILE_B, TILE_LINE = "#2E1A22", "#3A222A", "#5A3640"


def tile(x, y, s):
    """The panel behind one symbol: a dark board so the bright symbols stand off it."""
    t = f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="10" fill="#1E1016"/>'
    t += f'<rect x="{x + 1.5}" y="{y + 1.5}" width="{s - 3}" height="{s - 3}" rx="9" fill="{TILE_B}" stroke="{TILE_LINE}" stroke-width="1.6"/>'
    t += f'<rect x="{x + 1.5}" y="{y + s * .55}" width="{s - 3}" height="{s * .45 - 1.5}" rx="9" fill="{TILE_A}" opacity=".7"/>'
    for cx_, cy_ in ((x + 9, y + 9), (x + s - 9, y + 9), (x + 9, y + s - 9), (x + s - 9, y + s - 9)):
        t += f'<circle cx="{cx_}" cy="{cy_}" r="2.2" fill="{TILE_LINE}"/>'
    return t


def frame():
    defs = "".join([
        lin("panel", [(0, "#24121A", .96), (1, "#170B10", .98)]),
        rad("inner", [(.7, "#000", 0), (1, "#000", .45)], .5, .5, .72),
        '<filter id="fsh" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="7" stdDeviation="3" flood-color="#1E0A08" flood-opacity=".6"/></filter>',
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

    # ---- the board is a billboard of sawn planks standing on two posts ----
    sw = 3.5
    x0, y0, x1, y1 = BX - 12, BY - 12, BX + BW + 12, BY + BH + 12      # inner edge of the wood
    e = '<g filter="url(#fsh)">'
    # the posts run past the board top and bottom
    for px in (x0 - 26, x1 + 2):
        e += cel(rrect_d(px, 6, 24, FH - 10, 5), WOOD, WOOD_D, WOOD_L, sw, dx=-7, dy=0)
        e += cel(rrect_d(px - 4, 2, 32, 12, 4), WOOD_L, WOOD, None, sw, dx=0, dy=-3)
        for yy in (y0 + 40, (y0 + y1) / 2, y1 - 40):
            e += cel(rrect_d(px - 3, yy - 9, 30, 18, 3), STEEL, STEEL_D, STEEL_L, sw - 1, dx=0, dy=-5)
            e += f'<circle cx="{px + 12}" cy="{yy}" r="2.6" fill="{INK}"/>'
    # top and bottom rails
    for yy, hh, seed in ((y0 - 22, 22, 2), (y1, 22, 6)):
        e += plank(x0 - 34, yy, x1 - x0 + 68, hh, sw=sw, seed=seed, r=5, nails=False)
        for k in range(7):
            cx_ = lerp(x0 + 20, x1 - 20, k / 6)
            e += f'<circle cx="{cx_:.1f}" cy="{yy + hh / 2}" r="3" fill="{INK}"/><circle cx="{cx_ - .8:.1f}" cy="{yy + hh / 2 - .8}" r="1.1" fill="{STEEL_L}"/>'
    # a rope lip on the inside edge
    e += f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="none" stroke="{INK}" stroke-width="7"/>'
    e += f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="none" stroke="{SAND}" stroke-width="3.6"/>'
    e += f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="none" stroke="{SAND_D}" stroke-width="3.6" stroke-dasharray="3 5"/>'
    # sheriff stars on the four corners
    for cx_, cy_ in ((x0 - 14, y0 - 11), (x1 + 14, y0 - 11), (x0 - 14, y1 + 11), (x1 + 14, y1 + 11)):
        e += badge(cx_, cy_, 15, GOLD, GOLD_D, GOLD_L, 2.6)
    e += '</g>'
    open(os.path.join(OUT, "frame_edge.svg"), "w").write(svg(e, w=FW, h=FH, defs=defs))

    # ---- glow overlay (additive): sun on the rope lip and the stars ----
    g = f'<rect x="{x0 - 2}" y="{y0 - 2}" width="{x1 - x0 + 4}" height="{y1 - y0 + 4}" fill="none" stroke="{GOLD}" stroke-width="10" opacity=".7" filter="url(#fb7)"/>'
    g += f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="none" stroke="{GOLD_L}" stroke-width="2.5" filter="url(#fb3)"/>'
    for cx_, cy_ in ((x0 - 14, y0 - 11), (x1 + 14, y0 - 11), (x0 - 14, y1 + 11), (x1 + 14, y1 + 11)):
        g += f'<circle cx="{cx_}" cy="{cy_}" r="30" fill="url(#hot)" opacity=".75"/>'
    open(os.path.join(OUT, "frame_glow.svg"), "w").write(svg(g, w=FW, h=FH, defs=defs))


if __name__ == "__main__":
    background("bg_base", False)
    base_points = json.loads(json.dumps(POINTS))
    POINTS["windows"] = []
    POINTS["clouds"] = []
    background("bg_feature", True)
    base_points["sun_feature"] = POINTS["sun_feature"]
    frame()
    json.dump(base_points, open(os.path.join(os.path.dirname(OUT.rstrip("/")), "scene.json"), "w"), indent=1)
    print("scene written")
