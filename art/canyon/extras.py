"""Everything of the Coyote Canyon theme that is not a symbol, the scene or the coyote: logo, plaques, panels, buttons,
win banners, feature cards, the lit cell tiles, the flat effect sprites and the big eagle for the sweep.
Writes SVGs to build/extras/ (file names match the first theme, so one packer serves every theme)."""
import json, math, os, random, sys
from lib import *
import symbols as SY
import scene as SC

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/extras"
os.makedirs(OUT, exist_ok=True)
TITLE = ("COYOTE", "CANYON")
DARK0, DARK1, DARK2 = "#1E0F14", "#2E1A22", "#45262C"     # the walnut of every panel

XDEFS = "".join([
    lin("pn", [(0, DARK2), (1, DARK0)]),
    lin("gd", [(0, GOLD_L), (.5, GOLD), (1, GOLD_D)]),
    '<filter id="psh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="7" stdDeviation="3" flood-color="#1E0A08" flood-opacity=".6"/></filter>',
])


def out(name, body, vw, vh, pw=None, ph=None, defs=""):
    open(os.path.join(OUT, name + ".svg"), "w").write(svg(body, w=vw, h=vh, pw=pw, ph=ph, defs=XDEFS + defs))


def panel(x, y, w, h, r=14, fill="url(#pn)", sw=5, lip=SAND, corners=True, shadow=True):
    """The theme's panel: a walnut board with the outline, a rope line inside and steel corner plates."""
    b = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"/>'
    i = sw + 4
    b += f'<rect x="{x + i}" y="{y + i}" width="{w - 2 * i}" height="{h - 2 * i}" rx="{max(2, r - 6)}" fill="none" stroke="{lip}" stroke-width="{max(1.6, sw * .5)}" stroke-dasharray="{sw * 1.2} {sw * .8}" opacity=".9"/>'
    if corners:
        k = min(w, h) * .15
        for cx, cy, sx, sy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
            d = (f"M{cx + sx * 2},{cy + sy * (k + 2)} L{cx + sx * 2},{cy + sy * (r * .6 + 2)} Q{cx + sx * 2},{cy + sy * 2} {cx + sx * (r * .6 + 2)},{cy + sy * 2} L{cx + sx * (k + 2)},{cy + sy * 2}")
            b += f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{sw * 2.8}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{GOLD}" stroke-width="{sw * 1.4}" stroke-linecap="round"/>'
    return f'<g filter="url(#psh)">{b}</g>' if shadow else b


def art(sym_body, x, y, size):
    """A 512 symbol drawing placed with its centre at (x, y)."""
    k = size / 512
    return f'<g transform="translate({x - size / 2},{y - size / 2}) scale({k})">{sym_body}</g>'


def lit_tile(x, y, s, tier, label=None):
    """A cell that has been won on: a coloured plate with a sheriff's star stamped in it."""
    c = {"low": (GOLD, GOLD_L, GOLD_D), "mid": (RED, RED_L, RED_D), "high": (SKY0, WHITE, TEAL_D)}[tier]
    b = f'<rect x="{x - s / 2 - s * .1}" y="{y - s / 2 - s * .1}" width="{s * 1.2}" height="{s * 1.2}" rx="{s * .22}" fill="{c[0]}" opacity="{.35 if label else .22}" filter="url(#blur10)"/>'
    b += f'<rect x="{x - s / 2}" y="{y - s / 2}" width="{s}" height="{s}" rx="{s * .14}" fill="{c[0]}" fill-opacity="{.5 if label else .28}" stroke="{c[1]}" stroke-width="{s * .045}"/>'
    b += f'<path d="{star_d(x, y, s * .4, inner=.5)}" fill="{c[1]}" opacity="{.5 if label else .2}" stroke="{c[2]}" stroke-width="{s * .02}" stroke-linejoin="round"/>'
    if label:
        b += text(label, x, y + s * .14, s * .4, WHITE, s * .09)
    return b


def head(x, y, size):
    _, mp = SY.mask_parts()
    return art(mp["head"] + mp["jaw"] + mp["eyes"] + mp["crown"], x, y, size)


# =============================================================================================
def eagle_big():
    p = SY.eagle_parts()
    VW, VH, OX, OY, K = 760, 640, 124, 60, 1.5
    wrap = lambda inner: f'<g transform="translate({OX},{OY})" filter="url(#shadow)">{inner}</g>'
    for n, k in (("phoenix_tail", "tail"), ("phoenix_wing_l", "wingL"), ("phoenix_wing_r", "wingR"), ("phoenix_body", "body")):
        out(n, wrap(p[k]), VW, VH, int(VW * K), int(VH * K))
    piv = lambda x, y: {"x": round((x + OX) * K), "y": round((y + OY) * K)}
    wx, wy = SY.WING_ROOT
    pivots = {
        "size": {"w": int(VW * K), "h": int(VH * K)},
        "order": ["phoenix_tail", "phoenix_wing_l", "phoenix_wing_r", "phoenix_body"],
        "pivots": {"phoenix_body": piv(256, 290), "phoenix_wing_l": piv(256 - wx, wy), "phoenix_wing_r": piv(256 + wx, wy), "phoenix_tail": piv(256, 366)},
        "flap": {"wing_r_degrees": [-16, 14], "wing_l_degrees": [16, -14], "tail_degrees": [-5, 5]},
    }
    json.dump(pivots, open(os.path.join(os.path.dirname(OUT.rstrip("/")), "phoenix_pivots.json"), "w"), indent=1)


# =============================================================================================
def word(t, cx, y, s, fill, anchor="middle"):
    a = f'x="{cx}" font-family="Rye" font-size="{s}" text-anchor="{anchor}" letter-spacing="{s * .03}"'
    return (f'<text {a} y="{y + s * .1}" fill="{RED_D}" stroke="{INK}" stroke-width="{s * .2}" stroke-linejoin="round">{t}</text>'
            f'<text {a} y="{y}" fill="none" stroke="{INK}" stroke-width="{s * .2}" stroke-linejoin="round">{t}</text>'
            f'<text {a} y="{y}" fill="{fill}">{t}</text>')


def logo():
    VW, VH = 1600, 1000
    b = rays(800, 330, 250, 470, 18, GOLD_L, .8, 400)
    b += f'<circle cx="800" cy="330" r="270" fill="{GOLD}" stroke="{INK}" stroke-width="12"/><circle cx="780" cy="310" r="230" fill="{GOLD_L}" opacity=".7"/>'
    b += SC.cactus(330, 560, 1.3, sw=9) + SC.cactus(1290, 560, 1.1, arms=(1, 0), sw=9)
    b += head(800, 300, 520)
    b += word(TITLE[0], 800, 700, 220, CREAM) + word(TITLE[1], 800, 900, 196, GOLD)
    for x, y, r in ((210, 700, 50), (1400, 690, 54), (1330, 900, 38), (270, 900, 40)):
        b += badge(x, y, r, sw=6)
    out("logo", b, VW, VH)
    b = head(170, 176, 320) + word(" ".join(TITLE), 340, 216, 100, CREAM, "start")
    out("logo_wide", b, 1800, 360)


def plaque():
    VW, VH = 900, 240
    b = '<g filter="url(#psh)">'
    for x in (150, 750):
        b += rope([(x, 10), (x + 4, 60), (x, 104)], 10)
    b += plank(24, 96, 852, 116, sw=8, seed=4, r=16, nails=False)
    b += f'<rect x="46" y="112" width="808" height="84" rx="8" fill="{DARK1}" stroke="{INK}" stroke-width="5"/>'
    b += '</g>'
    b += badge(64, 154, 30, sw=5) + badge(836, 154, 30, sw=5)
    b += text(" ".join(TITLE), 450, 176, 58, CREAM, 10, ls=2)
    out("logo_plaque", b, VW, VH)


def feature_panel():
    """The stage the free spins intro is shown on: the saloon front, swing doors thrown open."""
    VW, VH = 1200, 900
    defs = rad("stage", [(0, "#6A2A3E"), (1, DARK0)], .5, .2, .9)
    b = f'<rect x="90" y="150" width="1020" height="660" fill="url(#stage)" stroke="{INK}" stroke-width="9"/>'
    b += f'<clipPath id="st"><rect x="94" y="154" width="1012" height="652"/></clipPath><g clip-path="url(#st)">{rays(600, 170, 0, 1200, 20, GOLD_L, .07)}</g>'
    b += '<g filter="url(#psh)">'
    for x in (56, 1084):
        b += cel(rrect_d(x, 120, 60, 720, 8), WOOD, WOOD_D, WOOD_L, 9, dx=-16, dy=0)
        for y in (300, 470, 640):
            b += cel(rrect_d(x - 6, y, 72, 30, 4), STEEL, STEEL_D, STEEL_L, 7, dx=0, dy=-8)
    b += plank(24, 800, 1152, 64, sw=9, seed=3, r=8)
    b += cel(f"M20,150 H1180 L1140,60 Q600,-10 60,60 Z", RED, RED_D, RED_L, 9, dx=0, dy=-22)
    for k in range(-2, 3):
        b += badge(600 + k * 150, 92, 30 if k else 40, sw=5)
    b += '</g>'
    b += badge(86, 196, 44, sw=6) + badge(1114, 196, 44, sw=6)
    out("feature_panel", b, VW, VH, defs=defs)


# =============================================================================================
def win_plates():
    VW, VH = 1000, 300
    tiers = {"win_smoulder": 0, "win_blaze": 1, "win_inferno": 2, "win_rebirth": 3, "win_max": 4}
    for name, lv in tiers.items():
        b = ""
        if lv >= 2:
            b += rays(500, 160, 0, 560, 24, GOLD if lv < 4 else GOLD_L, .22 + lv * .04)
        rim = (WOOD, WOOD, RED, RED, GOLD)[lv]
        rim_d = (WOOD_D, WOOD_D, RED_D, RED_D, GOLD_D)[lv]
        b += '<g filter="url(#psh)">'
        for sx in (-1, 1):   # ribbon tails
            b += ol(poly_d([(500 + sx * 350, 120), (500 + sx * 440, 104), (500 + sx * 412, 164), (500 + sx * 440, 224), (500 + sx * 350, 224)]), rim_d, 8)
        b += cel(f"M120,100 Q500,74 880,100 L880,220 Q500,194 120,220 Z", rim, rim_d, None, 8, dx=0, dy=-18)
        b += f'<path d="M140,118 Q500,94 860,118 L860,202 Q500,178 140,202 Z" fill="{DARK1 if lv < 4 else DARK0}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        b += f'<path d="M148,126 Q500,102 852,126 L852,194 Q500,170 148,194 Z" fill="none" stroke="{SAND}" stroke-width="2.5" stroke-dasharray="6 4"/>'
        b += '</g>'
        if lv >= 1:
            for sx in (-1, 1):
                b += badge(500 + sx * 400, 160, 38 + lv * 3, sw=6)
        if lv >= 2:
            for sx in (-1, 1):
                b += badge(500 + sx * 300, 70, 26, sw=5)
        if lv >= 3:
            for sx in (-1, 1):
                b += flame(500 + sx * 450, 110, 20, 78, -sx * .2, sw=5) + flame(500 + sx * 200, 92, 16, 58, sx * .15, sw=5)
        if lv == 4:
            b += head(500, 74, 176)
        elif lv == 3:
            b += art(SY.dynamite_parts()["bell"], 500, 66, 132)
        out(name, b, VW, VH)


def card(vw, vh, top_art, top=0):
    b = panel(14, 14 + top, vw - 28, vh - 28 - top, 22, sw=6)
    b += top_art
    y = top + (vh - top) * .62
    b += f'<path d="M{vw * .2},{y} H{vw * .8}" stroke="{SAND}" stroke-width="3" stroke-dasharray="7 5"/>' + badge(vw / 2, y, 17, sw=3)
    return b


def eagle_art():
    p = SY.eagle_parts()
    return f'<circle cx="256" cy="250" r="250" fill="url(#haloSky)"/>' + p["tail"] + p["wingL"] + p["wingR"] + p["body"]


def buy_cards():
    VW, VH = 420, 560
    tiles = lit_tile(150, 210, 100, "low", " ") + lit_tile(270, 210, 100, "low", " ") + lit_tile(210, 120, 100, "mid", " ")
    out("buy_ember", card(VW, VH, tiles), VW, VH)
    dy = SY.dynamite_parts()
    out("buy_freespins", card(VW, VH, art(dy["halo"] + dy["bell"], 210, 180, 300)), VW, VH)
    ff = "".join(flame(210 + dx, 300, w, h, ln, sw=5) for dx, w, h, ln in ((-120, 30, 120, .2), (120, 30, 120, -.2), (-60, 22, 80, .1), (60, 22, 80, -.1)))
    out("buy_inferno", card(VW, VH, ff + art(dy["bell"], 210, 176, 280)), VW, VH)
    out("buy_phoenix", card(VW, VH, art(eagle_art(), 210, 180, 320)), VW, VH)


def panels():
    out("panel", panel(10, 10, 780, 300, 18, sw=6), 800, 320)
    out("panel9", panel(8, 8, 176, 176, 18, sw=5, shadow=False), 192, 192)
    for name, fill, dark, lip in (("btn_gold", GOLD, GOLD_D, GOLD_L), ("btn_dark", DARK2, DARK0, SAND)):
        b = '<g filter="url(#psh)">' + cel(rrect_d(10, 12, 460, 108, 54), fill, dark, None, 7, dx=0, dy=-14)
        b += f'<rect x="22" y="24" width="436" height="84" rx="42" fill="none" stroke="{lip}" stroke-width="3" stroke-dasharray="8 6" opacity=".85"/>'
        b += shine(110, 40, 90, 9, 0, WHITE, .55 if name == "btn_gold" else .12) + '</g>'
        out(name, b, 480, 140)
    b = '<g filter="url(#psh)">' + cel(circle_d(100, 98, 84), WOOD, WOOD_D, WOOD_L, 7, dx=-8, dy=-8)
    b += f'<circle cx="100" cy="98" r="66" fill="{DARK1}" stroke="{INK}" stroke-width="5"/><circle cx="100" cy="98" r="58" fill="none" stroke="{SAND}" stroke-width="2.5" stroke-dasharray="5 4"/>'
    for a in range(0, 360, 45):
        x, y = pol(100, 98, 75, a + 22.5)
        b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="{INK}"/>'
    out("btn_round", b + '</g>', 200, 200)


# =============================================================================================
def flame_frame(ph):
    """One frame of the fire strip. Drawn without the outline: the game adds these to the picture as light."""
    a = ph * math.tau
    lean = .16 * math.sin(a)
    w = 34 + 3 * math.sin(a * 2 + 1)
    h = 150 + 12 * math.sin(a + .7)
    b = f'<ellipse cx="64" cy="150" rx="46" ry="26" fill="{GOLD}" opacity=".35" filter="url(#blur10)"/>'
    b += flame(64, 182, w, h, lean, ("#FF5A2A", GOLD, GOLD_L, WHITE), 0, outline=False)
    t = ph
    b += f'<path d="{star_d(64 + lean * 60 + 10 * math.sin(a * 2), 34 - t * 24, 9 * (1 - t) + 2, 4, .4, 0)}" fill="{GOLD_L}" opacity="{1 - t:.2f}"/>'
    return b


def coin(cx, cy, r, w=1.0, sw=5):
    rx = max(r * .1, r * w)
    b = f'<ellipse cx="{cx}" cy="{cy}" rx="{rx:.1f}" ry="{r}" fill="{GOLD}" stroke="{INK}" stroke-width="{sw}"/>'
    if w > .2:
        b += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx * .74:.1f}" ry="{r * .75}" fill="none" stroke="{GOLD_D}" stroke-width="{sw * .6}"/>'
        b += f'<g transform="translate({cx},{cy}) scale({w:.2f},1)"><path d="{star_d(0, 0, r * .46, inner=.48)}" fill="{GOLD_L}" stroke="{GOLD_D}" stroke-width="{sw * .5}" stroke-linejoin="round"/></g>'
        b += f'<ellipse cx="{cx - rx * .45:.1f}" cy="{cy - r * .45}" rx="{rx * .18:.1f}" ry="{r * .2}" fill="{WHITE}" opacity=".8"/>'
    return b


def effects():
    for n in ("low", "mid", "high"):
        out("ember_" + n, lit_tile(64, 64, 100, n), 128, 128)
    out("win_frame", f'<rect x="16" y="16" width="160" height="160" rx="24" fill="none" stroke="{GOLD}" stroke-width="16" opacity=".6" filter="url(#blur4)"/>'
        f'<rect x="16" y="16" width="160" height="160" rx="24" fill="{GOLD_L}" fill-opacity=".14" stroke="{WHITE}" stroke-width="7"/>'
        f'<rect x="26" y="26" width="140" height="140" rx="17" fill="none" stroke="{GOLD}" stroke-width="3" stroke-dasharray="9 6"/>', 192, 192)
    out("spark", f'<circle cx="32" cy="32" r="30" fill="url(#sp)"/>' + glint(32, 32, 30, 1, WHITE), 64, 64,
        defs=rad("sp", [(0, "#fff"), (.25, GOLD_L, .8), (.6, GOLD, .3), (1, GOLD, 0)]))
    out("glow", '<circle cx="128" cy="128" r="128" fill="url(#gl)"/>', 256, 256, defs=rad("gl", [(0, WHITE, .95), (.35, GOLD_L, .55), (1, GOLD, 0)]))
    out("flame", flame_frame(0), 128, 192)
    for f in range(8):
        out(f"flame_{f}", flame_frame(f / 8), 128, 192)
    # a gold nugget, for everything that drifts or scatters
    out("ash", f'<path d="{poly_d([(14, 30), (22, 14), (40, 10), (52, 24), (48, 44), (30, 54), (16, 46)])}" fill="{GOLD}" stroke="{GOLD_D}" stroke-width="3" stroke-linejoin="round"/>'
        f'<path d="{poly_d([(22, 26), (28, 18), (38, 18), (34, 28)])}" fill="{GOLD_L}"/>', 64, 64)
    out("streak", '<ellipse cx="64" cy="16" rx="62" ry="8" fill="url(#st)"/><ellipse cx="98" cy="16" rx="22" ry="4" fill="#fff" opacity=".9"/>', 128, 32,
        defs=lin("st", [(0, GOLD, 0), (.5, GOLD, .7), (.85, GOLD_L, 1), (1, "#fff", 0)], 0, 0, 1, 0))
    out("smoke", f'<g opacity=".5" fill="{SAND_L}"><circle cx="50" cy="70" r="34"/><circle cx="82" cy="62" r="30"/><circle cx="64" cy="46" r="28"/></g>', 128, 128)
    out("ring", f'<circle cx="128" cy="128" r="104" fill="none" stroke="{GOLD}" stroke-width="20" opacity=".6" filter="url(#blur10)"/><circle cx="128" cy="128" r="104" fill="none" stroke="{WHITE}" stroke-width="6"/>'
        f'<circle cx="128" cy="128" r="92" fill="none" stroke="{GOLD_L}" stroke-width="2" stroke-dasharray="4 10"/>', 256, 256)
    out("ray", '<polygon points="128,256 96,0 160,0" fill="url(#ry)"/>', 256, 256, defs=lin("ry", [(0, CREAM, 0), (.6, GOLD, .35), (1, CREAM, .7)], 0, 0, 0, 1))
    for f in range(12):   # the pop: a comic-book bang, then stars thrown outward in a dust ring
        t = f / 11
        b = ""
        if t < .5:
            k = t / .5
            r = 22 + 62 * k
            pts = [pol(96, 96, r * (1 if i % 2 == 0 else .58), i * 18 + 6) for i in range(20)]
            b += f'<polygon points="{P(pts)}" fill="{WHITE if k < .5 else GOLD_L}" stroke="{GOLD}" stroke-width="5" stroke-linejoin="round" opacity="{1 - k * .5:.2f}"/>'
        if t > .15:
            k = (t - .15) / .85
            for i in range(8):
                x, y = pol(96, 96, 26 + 58 * k, i * 45 + 20)
                b += f'<path d="{star_d(x, y, 15 * (1 - k * .5), rot=i * 45)}" fill="{GOLD if i % 2 else CREAM}" opacity="{1 - k ** 2:.2f}"/>'
            b += f'<circle cx="96" cy="96" r="{20 + 66 * k:.1f}" fill="none" stroke="{WHITE}" stroke-width="{6 * (1 - k) + .5:.1f}" opacity="{1 - k:.2f}"/>'
        out(f"burst_{f}", b, 192, 192)
    for f in range(8):
        out(f"coin_{f}", coin(48, 48, 40, abs(math.cos(f / 8 * math.pi))), 96, 96)
    out("shock", f'<circle cx="128" cy="128" r="100" fill="none" stroke="{GOLD_L}" stroke-width="30" opacity=".5" filter="url(#blur10)"/><circle cx="128" cy="128" r="100" fill="none" stroke="{WHITE}" stroke-width="8"/>', 256, 256)
    out("flare", '<circle cx="128" cy="128" r="120" fill="url(#gl)"/>' + glint(128, 128, 124, 1, WHITE), 256, 256, defs=rad("gl", [(0, WHITE, .9), (.3, GOLD_L, .4), (1, GOLD, 0)]))
    out("rays", f'<mask id="rm"><circle cx="256" cy="256" r="256" fill="url(#rf)"/></mask><g mask="url(#rm)">{rays(256, 256, 0, 256, 16, GOLD_L, 1)}</g>', 512, 512,
        defs=rad("rf", [(0, "#fff", 1), (.5, "#fff", .6), (1, "#fff", 0)]))
    out("puff", f'<g fill="{SAND_L}" opacity=".85"><circle cx="46" cy="72" r="30"/><circle cx="82" cy="70" r="28"/><circle cx="64" cy="50" r="30"/></g>', 128, 128)
    out("shard", f'<path d="{star_d(24, 25, 22)}" fill="#fff"/>', 48, 48)
    R = random.Random(2)
    b = "".join(f'<ellipse cx="{R.uniform(60, 452):.0f}" cy="{R.uniform(120, 392):.0f}" rx="{R.uniform(90, 170):.0f}" ry="{R.uniform(30, 60):.0f}" fill="{SAND_L}" opacity="{R.uniform(.1, .22):.2f}"/>' for _ in range(14))
    out("fog", f'<g filter="url(#blur20)">{b}</g>', 512, 512)


def anticipation():
    VW, VH = 120, 520
    b = f'<rect x="10" y="10" width="100" height="500" rx="8" fill="url(#af)" stroke="{GOLD}" stroke-width="8" opacity=".6" filter="url(#blur4)"/>'
    b += f'<rect x="10" y="10" width="100" height="500" rx="8" fill="none" stroke="{WHITE}" stroke-width="2.5"/>'
    b += f'<rect x="14" y="14" width="92" height="492" rx="5" fill="none" stroke="{RED}" stroke-width="1.5"/>'
    b += badge(60, 12, 11, sw=1.6)
    out("antic_frame", b, VW, VH, 240, 1040, defs=lin("af", [(0, RED, .12), (.5, RED, .2), (1, GOLD, .5)]))
    b = f'<rect x="10" y="10" width="100" height="500" rx="8" fill="url(#ah)"/>'
    for x, w in ((30, 5), (48, 8), (66, 6), (88, 4)):
        b += f'<rect x="{x}" y="200" width="{w}" height="310" fill="url(#ah2)" filter="url(#blur4)"/>'
    out("antic_heat", b, VW, VH, 240, 1040, defs=lin("ah", [(0, GOLD, 0), (.55, GOLD, .08), (1, GOLD_L, .65)]) + lin("ah2", [(0, WHITE, 0), (1, WHITE, .5)]))
    b = "".join(f'<path d="M40,{150 - i * 44} L100,{110 - i * 44} L160,{150 - i * 44}" fill="none" stroke="{(WHITE, GOLD_L, GOLD)[i]}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" opacity="{1 - i * .3}"/>' for i in range(3))
    out("antic_chevron", b, 200, 200)


def loading():
    b = f'<g filter="url(#psh)"><rect x="20" y="40" width="860" height="44" rx="22" fill="{DARK0}" stroke="{INK}" stroke-width="7"/><rect x="30" y="50" width="840" height="24" rx="12" fill="none" stroke="{SAND}" stroke-width="2.5" stroke-dasharray="7 5"/></g>'
    b += badge(450, 34, 26, sw=4)
    out("load_track", b, 900, 120)
    b = f'<rect x="34" y="53" width="832" height="18" rx="9" fill="url(#lf)"/><rect x="44" y="56" width="812" height="4" rx="2" fill="#fff" opacity=".5"/>'
    out("load_fill", b, 900, 120, defs=lin("lf", [(0, RED), (.6, GOLD), (1, GOLD_L)], 0, 0, 1, 0))
    b = f'<rect width="512" height="512" fill="{SKY0}"/>{rays(256, 250, 0, 420, 16, SKY1, .7)}<circle cx="256" cy="250" r="200" fill="{GOLD}" stroke="{INK}" stroke-width="10"/><circle cx="240" cy="234" r="168" fill="{GOLD_L}" opacity=".7"/>'
    b += head(256, 262, 440)
    out("icon", b, 512, 512)


def intro():
    VW, VH = 520, 800
    tiles = lit_tile(150, 190, 130, "low", "x2") + lit_tile(370, 190, 130, "high", "x256") + lit_tile(260, 110, 150, "mid", "x16")
    out("intro_embers", card(VW, VH, tiles, 120), VW, VH)
    dy = SY.dynamite_parts()
    out("intro_rebirth", card(VW, VH, art(dy["halo"] + dy["bell"], 260, 160, 330), 120), VW, VH)
    out("intro_phoenix", card(VW, VH, art(eagle_art(), 260, 160, 350), 120), VW, VH)
    b = '<g filter="url(#psh)">' + badge(150, 150, 140, sw=7)
    b += f'<circle cx="150" cy="150" r="74" fill="{RED}" stroke="{INK}" stroke-width="5"/><circle cx="150" cy="150" r="64" fill="none" stroke="{GOLD_L}" stroke-width="2.5" stroke-dasharray="3 8"/></g>'
    out("intro_seal", b, 300, 300)
    b = f'<g filter="url(#psh)"><rect x="12" y="30" width="536" height="84" rx="42" fill="{DARK1}" stroke="{INK}" stroke-width="6"/><rect x="21" y="39" width="518" height="66" rx="33" fill="none" stroke="{SAND}" stroke-width="2.5" stroke-dasharray="7 5"/></g>'
    for i in range(5):
        b += f'<g transform="translate({352 + i * 44},72) rotate(20) scale(.16) translate(-256,-290)">{SY.dynamite_parts()["bell"]}</g>'
    out("intro_volatility", b, 560, 130)


if __name__ == "__main__":
    eagle_big(); logo(); plaque(); feature_panel(); win_plates(); buy_cards(); panels(); effects(); anticipation(); loading(); intro()
    print("extras written")
