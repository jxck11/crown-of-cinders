"""Everything of the lantern festival theme that is not a symbol, the scene or the fox: logo, plaques, panels, buttons,
win banners, feature cards, the lit cell tiles, the flat effect sprites and the big dragon for the sweep.
Writes SVGs to build/extras/ (file names match the first theme, so one packer serves both)."""
import json, math, os, random, sys
from lib import *
import symbols as SY
import scene as SC

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/extras"
os.makedirs(OUT, exist_ok=True)
TITLE = ("FOXFIRE", "FESTIVAL")

XDEFS = "".join([
    lin("pn", [(0, "#1B2456"), (1, "#0B0F2A")]),
    lin("pnRed", [(0, RED), (1, RED_D)]),
    lin("gd", [(0, GOLD_L), (.5, GOLD), (1, GOLD_D)]),
    '<filter id="psh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#04050F" flood-opacity=".7"/></filter>',
])


def out(name, body, vw, vh, pw=None, ph=None, defs=""):
    open(os.path.join(OUT, name + ".svg"), "w").write(svg(body, w=vw, h=vh, pw=pw, ph=ph, defs=XDEFS + defs))


def panel(x, y, w, h, r=14, fill="url(#pn)", sw=5, lip=GOLD, corners=True, shadow=True):
    """The theme's panel: an indigo block with the ink line, a gold inner line and red corner pieces."""
    b = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"/>'
    b += f'<rect x="{x + sw + 3}" y="{y + sw + 3}" width="{w - 2 * sw - 6}" height="{h - 2 * sw - 6}" rx="{max(2, r - 6)}" fill="none" stroke="{lip}" stroke-width="{max(1.5, sw * .5)}"/>'
    if corners:
        k = min(w, h) * .16
        for cx, cy, sx, sy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
            b += (f'<path d="M{cx + sx * 2},{cy + sy * (k + 2)} L{cx + sx * 2},{cy + sy * (r * .6 + 2)} Q{cx + sx * 2},{cy + sy * 2} {cx + sx * (r * .6 + 2)},{cy + sy * 2} L{cx + sx * (k + 2)},{cy + sy * 2}" '
                  f'fill="none" stroke="{INK}" stroke-width="{sw * 2.6}" stroke-linecap="round"/>'
                  f'<path d="M{cx + sx * 2},{cy + sy * (k + 2)} L{cx + sx * 2},{cy + sy * (r * .6 + 2)} Q{cx + sx * 2},{cy + sy * 2} {cx + sx * (r * .6 + 2)},{cy + sy * 2} L{cx + sx * (k + 2)},{cy + sy * 2}" '
                  f'fill="none" stroke="{RED}" stroke-width="{sw * 1.3}" stroke-linecap="round"/>')
    return f'<g filter="url(#psh)">{b}</g>' if shadow else b


def art(sym_body, x, y, size):
    """A 512 symbol drawing placed with its centre at (x, y)."""
    k = size / 512
    return f'<g transform="translate({x - size / 2},{y - size / 2}) scale({k})">{sym_body}</g>'


def lit_tile(x, y, s, tier, label=None):
    c = {"low": (GOLD, GOLD_L, GOLD_D), "mid": (RED, RED_L, RED_D), "high": (TEAL, WHITE, TEAL_D)}[tier]
    b = f'<rect x="{x - s / 2 - s * .1}" y="{y - s / 2 - s * .1}" width="{s * 1.2}" height="{s * 1.2}" rx="{s * .22}" fill="{c[0]}" opacity="{.35 if label else .22}" filter="url(#blur10)"/>'
    b += f'<rect x="{x - s / 2}" y="{y - s / 2}" width="{s}" height="{s}" rx="{s * .14}" fill="{c[0]}" fill-opacity="{.5 if label else .26}" stroke="{c[1]}" stroke-width="{s * .045}"/>'
    for k in (-1, 0, 1):
        b += f'<path d="M{x - s * .44},{y + k * s * .25} q{s * .44},{s * .07} {s * .88},0" fill="none" stroke="{c[2]}" stroke-width="{s * .02}" opacity=".7"/>'
    b += f'<ellipse cx="{x}" cy="{y}" rx="{s * .26}" ry="{s * .36}" fill="{c[1]}" opacity="{.45 if label else .16}"/>'
    if label:
        b += text(label, x, y + s * .14, s * .4, WHITE, s * .09)
    return b


# =============================================================================================
def dragon_big():
    p = SY.dragon_parts()
    VW, VH, OX, OY, K = 760, 640, 124, 50, 1.5
    wrap = lambda inner: f'<g transform="translate({OX},{OY})" filter="url(#shadow)">{inner}</g>'
    for n, k in (("phoenix_tail", "tail"), ("phoenix_wing_l", "wingL"), ("phoenix_wing_r", "wingR"), ("phoenix_body", "body")):
        out(n, wrap(p[k]), VW, VH, int(VW * K), int(VH * K))
    piv = lambda x, y: {"x": round((x + OX) * K), "y": round((y + OY) * K)}
    pivots = {
        "size": {"w": int(VW * K), "h": int(VH * K)},
        "order": ["phoenix_tail", "phoenix_wing_l", "phoenix_wing_r", "phoenix_body"],
        "pivots": {"phoenix_body": piv(256, 262), "phoenix_wing_l": piv(256 - 110, 236), "phoenix_wing_r": piv(256 + 110, 236), "phoenix_tail": piv(256, 250)},
        "flap": {"wing_r_degrees": [-12, 10], "wing_l_degrees": [12, -10], "tail_degrees": [-4, 4]},
    }
    json.dump(pivots, open(os.path.join(os.path.dirname(OUT.rstrip("/")), "phoenix_pivots.json"), "w"), indent=1)


# =============================================================================================
def title_block(cx, y, size, gap=1.0, two_lines=True):
    """The game's name in the display face: cream letters, red block shadow, ink line."""
    def word(t, yy, s, fill):
        a = f'x="{cx}" font-family="Dela Gothic One" font-size="{s}" text-anchor="middle" letter-spacing="{s * .04}"'
        return (f'<text {a} y="{yy + s * .09}" fill="{RED_D}" stroke="{INK}" stroke-width="{s * .2}" stroke-linejoin="round">{t}</text>'
                f'<text {a} y="{yy}" fill="none" stroke="{INK}" stroke-width="{s * .2}" stroke-linejoin="round">{t}</text>'
                f'<text {a} y="{yy}" fill="{fill}">{t}</text>')
    if two_lines:
        return word(TITLE[0], y, size, PAPER) + word(TITLE[1], y + size * gap, size * .86, GOLD)
    return word(" ".join(TITLE), y, size, PAPER)


def logo():
    VW, VH = 1600, 1000
    b = f'<circle cx="800" cy="330" r="270" fill="{RED}" stroke="{INK}" stroke-width="12"/>'
    b += cloud(300, 420, 420, 60, PAPER, 9) + cloud(900, 360, 440, 60, PAPER, 9) + cloud(1010, 120, 300, 46, PAPER, 8) + cloud(330, 170, 260, 42, PAPER, 8)
    _, mp = SY.mask_parts()
    fl = "".join(foxfire(x, y, h * .3, h, .12 if x < 256 else -.12) for x, y, h in SY.MASK_FLAMES)
    b += art(fl + mp["head"] + mp["jaw"] + mp["eyes"] + mp["crown"], 800, 300, 500)
    b += title_block(800, 690, 230)
    for x, y, r in ((250, 640, 54), (1370, 600, 60), (1310, 860, 40), (300, 880, 44)):
        b += sakura(x, y, r, PINK, RED, 7, 20)
    out("logo", f'<g filter="url(#grain)">{b}</g>', VW, VH)
    b = art(fl + mp["head"] + mp["jaw"] + mp["eyes"] + mp["crown"], 170, 176, 320)
    a = f'font-family="Dela Gothic One" font-size="92" letter-spacing="2"'
    t = " ".join(TITLE)
    b += (f'<text x="340" y="218" {a} fill="{RED_D}" stroke="{INK}" stroke-width="20" stroke-linejoin="round">{t}</text><text x="340" y="210" {a} fill="none" stroke="{INK}" stroke-width="26" stroke-linejoin="round">{t}</text>'
          f'<text x="340" y="210" {a} fill="{PAPER}">{t}</text>')
    out("logo_wide", f'<g filter="url(#grain)">{b}</g>', 1800, 360)


def plaque():
    VW, VH = 900, 240
    b = '<g filter="url(#psh)">'
    b += f'<path d="M40,96 h820 l28,56 l-28,56 h-820 l-28,-56 Z" fill="{RED}" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
    b += f'<path d="M58,112 h784 l20,40 l-20,40 h-784 l-20,-40 Z" fill="{NIGHT1}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
    b += f'<path d="M66,120 h768 l16,32 l-16,32 h-768 l-16,-32 Z" fill="none" stroke="{GOLD}" stroke-width="3"/>'
    b += '</g>'
    b += sakura(450, 70, 44, PINK, RED, 6)
    t = " ".join(TITLE)
    b += text(t, 450, 174, 54, PAPER, 10, ls=1)
    out("logo_plaque", f'<g filter="url(#grain)">{b}</g>', VW, VH)


def feature_panel():
    """The stage the free spins intro is shown on: a festival stand with a striped awning."""
    VW, VH = 1200, 900
    defs = rad("stage", [(0, "#2C3A78"), (1, "#0B0F26")], .5, .2, .9)
    b = '<g filter="url(#psh)">'
    b += f'<rect x="90" y="150" width="1020" height="660" fill="url(#stage)" stroke="{INK}" stroke-width="9"/>'
    b += f'<clipPath id="st"><rect x="94" y="154" width="1012" height="652"/></clipPath><g clip-path="url(#st)">'
    for i in range(14):
        a0, a1 = -180 + i * 180 / 14, -180 + (i + .5) * 180 / 14
        p0, p1 = pol(600, 160, 1100, -a0), pol(600, 160, 1100, -a1)
        b += f'<polygon points="600,160 {p0[0]:.0f},{p0[1]:.0f} {p1[0]:.0f},{p1[1]:.0f}" fill="{PAPER}" opacity=".06"/>'
    b += '</g>'
    for x in (60, 1088):   # posts
        b += f'<rect x="{x}" y="130" width="52" height="700" fill="{RED}" stroke="{INK}" stroke-width="9"/><rect x="{x + 34}" y="134" width="12" height="692" fill="{RED_D}"/>'
        for y in (300, 470, 640):
            b += f'<rect x="{x - 6}" y="{y}" width="64" height="30" fill="{GOLD}" stroke="{INK}" stroke-width="7"/>'
    b += f'<rect x="30" y="800" width="1140" height="60" rx="6" fill="{RED}" stroke="{INK}" stroke-width="9"/><rect x="36" y="838" width="1128" height="14" fill="{RED_D}"/>'
    n = 12
    for i in range(n):   # awning
        x0 = 24 + i * 1152 / n
        w = 1152 / n
        c = RED if i % 2 == 0 else PAPER
        b += f'<path d="M{x0},150 h{w} l-8,-96 h{-w + 16} Z" fill="{c}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
        b += f'<path d="M{x0},150 h{w} a{w / 2},34 0 0 1 {-w},0 Z" fill="{c}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
    b += '</g>'
    for x in (86, 1114):
        b += f'<g transform="translate({x},186) scale(1.5)">{SC.lantern(0, 0, 1, RED)}</g>'
    out("feature_panel", f'<g filter="url(#grain)">{b}</g>', VW, VH, defs=defs)


# =============================================================================================
def win_plates():
    VW, VH = 1000, 300
    tiers = {"win_smoulder": 0, "win_blaze": 1, "win_inferno": 2, "win_rebirth": 3, "win_max": 4}
    for name, lv in tiers.items():
        b = ""
        if lv >= 2:   # rays behind
            for i in range(24):
                a = i * 15
                p0, p1 = pol(500, 160, 560, a - 3), pol(500, 160, 560, a + 3)
                b += f'<polygon points="500,160 {p0[0]:.0f},{p0[1]:.0f} {p1[0]:.0f},{p1[1]:.0f}" fill="{GOLD if lv < 4 else GOLD_L}" opacity="{.22 + lv * .04}"/>'
        rim = (NIGHT3, RED, RED, GOLD, GOLD)[lv]
        b += '<g filter="url(#psh)">'
        b += f'<path d="M150,104 h700 l44,56 l-44,56 h-700 l-44,-56 Z" fill="{rim}" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
        b += f'<path d="M166,120 h668 l32,40 l-32,40 h-668 l-32,-40 Z" fill="{NIGHT1 if lv < 4 else NIGHT0}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        b += f'<path d="M172,127 h656 l26,33 l-26,33 h-656 l-26,-33 Z" fill="none" stroke="{GOLD}" stroke-width="2.5"/>'
        b += '</g>'
        if lv >= 1:
            for sx in (-1, 1):
                b += sakura(500 + sx * 394, 160, 40 + lv * 3, PINK, RED, 6, 10)
        if lv >= 2:
            for sx in (-1, 1):
                b += f'<g transform="translate({500 + sx * 300},40) scale(1.1)">{SC.lantern(0, 0, 1, RED)}</g>'
        if lv >= 3:
            for sx in (-1, 1):
                b += foxfire(500 + sx * 440, 110, 22, 80, -sx * .2, sw=5) + foxfire(500 + sx * 180, 100, 18, 62, sx * .15, sw=5)
        if lv == 4:
            _, mp = SY.mask_parts()
            b += art(mp["head"] + mp["jaw"] + mp["eyes"] + mp["crown"], 500, 74, 170)
        elif lv == 3:
            b += art(SY.bell_parts()["bell"], 500, 70, 130)
        out(name, f'<g filter="url(#grain)">{b}</g>', VW, VH)


def card(vw, vh, top_art, top=0):
    b = panel(14, 14 + top, vw - 28, vh - 28 - top, 22, sw=6)
    b += top_art
    y = top + (vh - top) * .62
    b += f'<path d="M{vw * .2},{y} H{vw * .8}" stroke="{GOLD}" stroke-width="3"/>' + sakura(vw / 2, y, 16, PINK, RED, 3)
    return f'<g filter="url(#grain)">{b}</g>'


def buy_cards():
    VW, VH = 420, 560
    tiles = lit_tile(150, 210, 100, "low", " ") + lit_tile(270, 210, 100, "low", " ") + lit_tile(210, 120, 100, "mid", " ")
    out("buy_ember", card(VW, VH, tiles), VW, VH)
    bell = SY.bell_parts()
    out("buy_freespins", card(VW, VH, art(bell["halo"] + bell["bell"], 210, 180, 300)), VW, VH)
    ff = "".join(foxfire(210 + dx, 300, w, h, ln, sw=5) for dx, w, h, ln in ((-120, 30, 120, .2), (120, 30, 120, -.2), (-60, 22, 80, .1), (60, 22, 80, -.1)))
    out("buy_inferno", card(VW, VH, ff + art(bell["bell"], 210, 176, 280)), VW, VH)
    dp = SY.dragon_parts()
    out("buy_phoenix", card(VW, VH, art(f'<circle cx="256" cy="250" r="250" fill="url(#haloTeal)"/>' + dp["tail"] + dp["wingL"] + dp["wingR"] + dp["body"], 210, 180, 320)), VW, VH)


def panels():
    out("panel", f'<g filter="url(#grain)">{panel(10, 10, 780, 300, 18, sw=6)}</g>', 800, 320)
    out("panel9", panel(8, 8, 176, 176, 18, sw=5, shadow=False), 192, 192)
    for name, fill, lip in (("btn_gold", GOLD, GOLD_L), ("btn_dark", NIGHT1, GOLD)):
        b = f'<g filter="url(#psh)"><rect x="10" y="12" width="460" height="108" rx="54" fill="{fill}" stroke="{INK}" stroke-width="7"/>'
        b += f'<rect x="20" y="22" width="440" height="88" rx="44" fill="none" stroke="{lip}" stroke-width="3"/>'
        b += f'<path d="M64,34 H416" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity="{.5 if name == "btn_gold" else .12}"/></g>'
        out(name, b, 480, 140)
    b = f'<g filter="url(#psh)"><circle cx="100" cy="98" r="84" fill="{RED}" stroke="{INK}" stroke-width="7"/><circle cx="100" cy="98" r="66" fill="{NIGHT1}" stroke="{INK}" stroke-width="5"/><circle cx="100" cy="98" r="59" fill="none" stroke="{GOLD}" stroke-width="2.5"/></g>'
    out("btn_round", b, 200, 200)


# =============================================================================================
def flame_frame(ph):
    """One frame of the spirit flame strip. Drawn without the ink line: the game adds these to the picture as light."""
    a = ph * math.tau
    lean = .16 * math.sin(a)
    w = 34 + 3 * math.sin(a * 2 + 1)
    h = 150 + 12 * math.sin(a + .7)
    b = f'<ellipse cx="64" cy="150" rx="46" ry="26" fill="{TEAL}" opacity=".35" filter="url(#blur10)"/>'
    b += foxfire(64, 182, w, h, lean, (TEAL_D, TEAL, TEAL_L, WHITE), 0, swirl=False, outline=False)
    # a droplet that breaks from the tip and rises
    t = ph
    b += f'<circle cx="{64 + lean * 60 + 10 * math.sin(a * 2):.1f}" cy="{34 - t * 24:.1f}" r="{7 * (1 - t) + 1:.1f}" fill="{TEAL_L}" opacity="{1 - t:.2f}"/>'
    return b


def effects():
    for n in ("low", "mid", "high"):
        out("ember_" + n, lit_tile(64, 64, 100, n), 128, 128)
    out("win_frame", f'<rect x="16" y="16" width="160" height="160" rx="24" fill="none" stroke="{GOLD}" stroke-width="16" opacity=".6" filter="url(#blur4)"/>'
        f'<rect x="16" y="16" width="160" height="160" rx="24" fill="{GOLD_L}" fill-opacity=".14" stroke="{WHITE}" stroke-width="7"/>'
        f'<rect x="26" y="26" width="140" height="140" rx="17" fill="none" stroke="{GOLD}" stroke-width="3"/>', 192, 192)
    out("spark", f'<circle cx="32" cy="32" r="30" fill="url(#sp)"/>' + glint(32, 32, 30, 1, WHITE), 64, 64,
        defs=rad("sp", [(0, "#fff"), (.25, GOLD_L, .8), (.6, GOLD, .3), (1, GOLD, 0)]))
    out("glow", '<circle cx="128" cy="128" r="128" fill="url(#gl)"/>', 256, 256, defs=rad("gl", [(0, WHITE, .95), (.35, GOLD_L, .55), (1, GOLD, 0)]))
    out("flame", flame_frame(0), 128, 192)
    for f in range(8):
        out(f"flame_{f}", flame_frame(f / 8), 128, 192)
    # a cherry petal, for everything that drifts or scatters
    out("ash", f'<path d="{petal(32, 58, 52, -90, .62)}" fill="{PINK}" stroke="{PINK_D}" stroke-width="2.5" stroke-linejoin="round"/><path d="M32,54 L32,26" stroke="{PINK_D}" stroke-width="2" opacity=".7"/>', 64, 64)
    out("streak", '<ellipse cx="64" cy="16" rx="62" ry="8" fill="url(#st)"/><ellipse cx="98" cy="16" rx="22" ry="4" fill="#fff" opacity=".9"/>', 128, 32,
        defs=lin("st", [(0, TEAL, 0), (.5, TEAL, .7), (.85, TEAL_L, 1), (1, "#fff", 0)], 0, 0, 1, 0))
    out("smoke", f'<g opacity=".5" fill="{PAPER}"><circle cx="50" cy="70" r="34"/><circle cx="82" cy="62" r="30"/><circle cx="64" cy="46" r="28"/></g>', 128, 128)
    out("ring", f'<circle cx="128" cy="128" r="104" fill="none" stroke="{GOLD}" stroke-width="20" opacity=".6" filter="url(#blur10)"/><circle cx="128" cy="128" r="104" fill="none" stroke="{WHITE}" stroke-width="6"/>'
        f'<circle cx="128" cy="128" r="92" fill="none" stroke="{GOLD_L}" stroke-width="2" stroke-dasharray="4 10"/>', 256, 256)
    out("ray", '<polygon points="128,256 96,0 160,0" fill="url(#ry)"/>', 256, 256, defs=lin("ry", [(0, PAPER, 0), (.6, GOLD, .35), (1, PAPER, .7)], 0, 0, 0, 1))
    # ---- the painted set of the first theme, here as flat print shapes ----
    for f in range(12):
        t = f / 11
        b = ""
        if t < .5:   # the pop: a many pointed star
            k = t / .5
            r = 20 + 60 * k
            pts = [pol(96, 96, r * (1 if i % 2 == 0 else .52), i * 15) for i in range(24)]
            b += f'<polygon points="{P(pts)}" fill="{WHITE if k < .5 else GOLD_L}" stroke="{GOLD}" stroke-width="4" stroke-linejoin="round" opacity="{1 - k * .5:.2f}"/>'
        if t > .15:  # then a ring of petals thrown outward
            k = (t - .15) / .85
            for i in range(10):
                x, y = pol(96, 96, 26 + 58 * k, i * 36 + 18)
                s = 26 * (1 - k * .5)
                b += f'<path d="{petal(x, y, s, i * 36 + 18, .6, inner=-.5)}" fill="{PINK if i % 2 else GOLD_L}" opacity="{1 - k ** 2:.2f}"/>'
            b += f'<circle cx="96" cy="96" r="{20 + 66 * k:.1f}" fill="none" stroke="{WHITE}" stroke-width="{6 * (1 - k) + .5:.1f}" opacity="{1 - k:.2f}"/>'
        out(f"burst_{f}", b, 192, 192)
    for f in range(8):   # a holed coin turning
        w = abs(math.cos(f / 8 * math.pi))
        rx = max(4, 40 * w)
        b = f'<ellipse cx="48" cy="48" rx="{rx:.1f}" ry="40" fill="{GOLD}" stroke="{INK}" stroke-width="5"/>'
        if w > .2:
            b += f'<ellipse cx="48" cy="48" rx="{rx * .74:.1f}" ry="30" fill="none" stroke="{GOLD_D}" stroke-width="3"/>'
            b += f'<rect x="{48 - 11 * w:.1f}" y="37" width="{22 * w:.1f}" height="22" fill="{NIGHT1}" stroke="{INK}" stroke-width="4"/>'
            b += f'<ellipse cx="{48 - rx * .4:.1f}" cy="30" rx="{rx * .2:.1f}" ry="8" fill="{GOLD_L}"/>'
        out(f"coin_{f}", b, 96, 96)
    out("shock", f'<circle cx="128" cy="128" r="100" fill="none" stroke="{GOLD_L}" stroke-width="30" opacity=".5" filter="url(#blur10)"/><circle cx="128" cy="128" r="100" fill="none" stroke="{WHITE}" stroke-width="8"/>', 256, 256)
    out("flare", '<circle cx="128" cy="128" r="120" fill="url(#gl)"/>' + glint(128, 128, 124, 1, WHITE), 256, 256, defs=rad("gl", [(0, WHITE, .9), (.3, GOLD_L, .4), (1, GOLD, 0)]))
    b = ""
    for i in range(16):   # the rising sun rays
        p0, p1 = pol(256, 256, 256, i * 22.5 - 5.6), pol(256, 256, 256, i * 22.5 + 5.6)
        b += f'<polygon points="256,256 {p0[0]:.1f},{p0[1]:.1f} {p1[0]:.1f},{p1[1]:.1f}" fill="{GOLD_L}"/>'
    out("rays", f'<mask id="rm"><circle cx="256" cy="256" r="256" fill="url(#rf)"/></mask><g mask="url(#rm)">{b}</g>', 512, 512, defs=rad("rf", [(0, "#fff", 1), (.5, "#fff", .6), (1, "#fff", 0)]))
    out("puff", f'<g fill="{PAPER}" opacity=".85"><circle cx="46" cy="72" r="30"/><circle cx="82" cy="70" r="28"/><circle cx="64" cy="50" r="30"/></g>', 128, 128)
    out("shard", f'<path d="{petal(24, 44, 40, -90, .62)}" fill="#fff"/>', 48, 48)
    R = random.Random(2)
    b = "".join(f'<ellipse cx="{R.uniform(60, 452):.0f}" cy="{R.uniform(120, 392):.0f}" rx="{R.uniform(90, 170):.0f}" ry="{R.uniform(30, 60):.0f}" fill="{PAPER}" opacity="{R.uniform(.1, .22):.2f}"/>' for _ in range(14))
    out("fog", f'<g filter="url(#blur20)">{b}</g>', 512, 512)


def anticipation():
    VW, VH = 120, 520
    b = f'<rect x="10" y="10" width="100" height="500" rx="8" fill="url(#af)" stroke="{GOLD}" stroke-width="8" opacity=".6" filter="url(#blur4)"/>'
    b += f'<rect x="10" y="10" width="100" height="500" rx="8" fill="none" stroke="{WHITE}" stroke-width="2.5"/>'
    b += f'<rect x="14" y="14" width="92" height="492" rx="5" fill="none" stroke="{RED}" stroke-width="1.5"/>'
    b += f'<g transform="translate(60,12) scale(.3)">{sakura(0, 0, 40, PINK, RED, 8)}</g>'
    out("antic_frame", b, VW, VH, 240, 1040, defs=lin("af", [(0, TEAL, .12), (.5, TEAL, .2), (1, GOLD, .5)]))
    b = f'<rect x="10" y="10" width="100" height="500" rx="8" fill="url(#ah)"/>'
    for x, w in ((30, 5), (48, 8), (66, 6), (88, 4)):
        b += f'<rect x="{x}" y="200" width="{w}" height="310" fill="url(#ah2)" filter="url(#blur4)"/>'
    out("antic_heat", b, VW, VH, 240, 1040, defs=lin("ah", [(0, GOLD, 0), (.55, GOLD, .08), (1, GOLD_L, .65)]) + lin("ah2", [(0, WHITE, 0), (1, WHITE, .5)]))
    b = "".join(f'<path d="M40,{150 - i * 44} L100,{110 - i * 44} L160,{150 - i * 44}" fill="none" stroke="{(WHITE, GOLD_L, GOLD)[i]}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" opacity="{1 - i * .3}"/>' for i in range(3))
    out("antic_chevron", b, 200, 200)


def loading():
    b = f'<g filter="url(#psh)"><rect x="20" y="40" width="860" height="44" rx="22" fill="{NIGHT0}" stroke="{INK}" stroke-width="7"/><rect x="30" y="50" width="840" height="24" rx="12" fill="none" stroke="{GOLD}" stroke-width="2.5"/></g>'
    b += sakura(450, 34, 24, PINK, RED, 4)
    out("load_track", b, 900, 120)
    b = f'<rect x="34" y="53" width="832" height="18" rx="9" fill="url(#lf)"/><rect x="44" y="56" width="812" height="4" rx="2" fill="#fff" opacity=".5"/>'
    out("load_fill", b, 900, 120, defs=lin("lf", [(0, RED), (.6, GOLD), (1, GOLD_L)], 0, 0, 1, 0))
    _, mp = SY.mask_parts()
    b = f'<rect width="512" height="512" fill="{NIGHT1}"/><circle cx="256" cy="250" r="200" fill="{RED}" stroke="{INK}" stroke-width="10"/>'
    b += cloud(20, 330, 220, 44, PAPER, 7) + cloud(300, 96, 200, 40, PAPER, 7)
    b += art(mp["head"] + mp["jaw"] + mp["eyes"] + mp["crown"], 256, 268, 420)
    out("icon", f'<g filter="url(#grain)">{b}</g>', 512, 512)


def intro():
    VW, VH = 520, 800
    tiles = lit_tile(150, 190, 130, "low", "x2") + lit_tile(370, 190, 130, "high", "x256") + lit_tile(260, 110, 150, "mid", "x16")
    out("intro_embers", card(VW, VH, tiles, 120), VW, VH)
    bell = SY.bell_parts()
    out("intro_rebirth", card(VW, VH, art(bell["halo"] + bell["bell"], 260, 160, 330), 120), VW, VH)
    dp = SY.dragon_parts()
    out("intro_phoenix", card(VW, VH, art(f'<circle cx="256" cy="250" r="250" fill="url(#haloTeal)"/>' + dp["tail"] + dp["wingL"] + dp["wingR"] + dp["body"], 260, 160, 350), 120), VW, VH)
    b = ""
    pts = [pol(150, 150, 140 if i % 2 == 0 else 122, i * 360 / 32) for i in range(32)]
    b += f'<g filter="url(#psh)"><polygon points="{P(pts)}" fill="{GOLD}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/><circle cx="150" cy="150" r="104" fill="{RED}" stroke="{INK}" stroke-width="5"/>'
    b += f'<circle cx="150" cy="150" r="92" fill="none" stroke="{GOLD_L}" stroke-width="2.5" stroke-dasharray="3 8"/></g>'
    out("intro_seal", b, 300, 300)
    b = f'<g filter="url(#psh)"><rect x="12" y="30" width="536" height="84" rx="42" fill="{NIGHT1}" stroke="{INK}" stroke-width="6"/><rect x="21" y="39" width="518" height="66" rx="33" fill="none" stroke="{GOLD}" stroke-width="2.5"/></g>'
    for i in range(5):
        b += f'<g transform="translate({330 + i * 44},40) scale(.72)">{SC.lantern(0, 0, 1, RED, glow=False)}</g>'
    out("intro_volatility", b, 560, 130)


if __name__ == "__main__":
    dragon_big(); logo(); plaque(); feature_panel(); win_plates(); buy_cards(); panels(); effects(); anticipation(); loading(); intro()
    print("extras written")
