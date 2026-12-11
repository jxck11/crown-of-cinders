"""Phoenix parts, title logo, UI plates and cards, ember cells, particles and the flame animation strip.
Writes SVGs (already at their final pixel size) to build/extras/ and pivots to build/phoenix_pivots.json."""
import json, math, os, random, sys
from lib import *
import symbols as SY

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/extras"
os.makedirs(OUT, exist_ok=True)


def out(name, body, vw, vh, pw=None, ph=None, defs=""):
    pw = pw or vw
    ph = ph or vh
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" width="{pw}" height="{ph}"><defs>{DEFS}{defs}</defs>{body}</svg>')
    open(os.path.join(OUT, name + ".svg"), "w").write(s)


# =============================================================================================
# Phoenix for the sweep: separate parts on one shared canvas, so stacking them rebuilds the bird
# =============================================================================================
def phoenix_big():
    p = SY.phoenix_parts()
    VW, VH, OX, OY, K = 760, 640, 124, 50, 1.5      # canvas in design units, offset of the 512 art, pixel scale
    wrap = lambda inner, f="glow": f'<g transform="translate({OX},{OY})" filter="url(#{f})">{inner}</g>'
    out("phoenix_tail", wrap(p["tail"]), VW, VH, int(VW * K), int(VH * K), SY.PHX_DEFS)
    out("phoenix_wing_l", wrap(p["wingL"]), VW, VH, int(VW * K), int(VH * K), SY.PHX_DEFS)
    out("phoenix_wing_r", wrap(p["wingR"]), VW, VH, int(VW * K), int(VH * K), SY.PHX_DEFS)
    out("phoenix_body", wrap(p["body"], "glowS"), VW, VH, int(VW * K), int(VH * K), SY.PHX_DEFS)
    full = f'<circle cx="{VW / 2}" cy="{OY + 250}" r="300" fill="url(#haloGold)"/>' + wrap(p["tail"]) + wrap(p["wingL"]) + wrap(p["wingR"]) + wrap(p["body"], "glowS")
    out("phoenix_full", full, VW, VH, int(VW * K), int(VH * K), SY.PHX_DEFS)
    piv = lambda x, y: {"x": round((x + OX) * K), "y": round((y + OY) * K)}
    pivots = {
        "note": "All four parts share one 1140x960 canvas. Draw them at the same position (tail, wings, body on top) to rebuild the bird. Rotate each part about its pivot (pixels from the top left of its frame).",
        "size": {"w": int(VW * K), "h": int(VH * K)},
        "order": ["phoenix_tail", "phoenix_wing_l", "phoenix_wing_r", "phoenix_body"],
        "pivots": {"phoenix_body": piv(256, 262), "phoenix_wing_l": piv(256 - 26, 262), "phoenix_wing_r": piv(256 + 26, 262), "phoenix_tail": piv(256, 318)},
        "flap": {"wing_r_degrees": [-18, 14], "wing_l_degrees": [18, -14], "tail_degrees": [-5, 5]},
    }
    json.dump(pivots, open(os.path.join(os.path.dirname(OUT.rstrip("/")), "phoenix_pivots.json"), "w"), indent=1)


# =============================================================================================
# Title logo
# =============================================================================================
LOGO_DEFS = "".join([
    lin("logoGold", [(0, "#FFF8D2"), (.30, "#FFD766"), (.50, "#F2A51E"), (.53, "#8A4A08"), (.74, "#E9A62C"), (1, "#FFE9A0")]),
    lin("logoFire", [(0, "#FFE27A"), (.45, ORANGE), (1, PINK)]),
    '<filter id="lgGlow" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="18"/></filter>',
    '<filter id="lgSh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="10" stdDeviation="8" flood-color="#000" flood-opacity=".75"/></filter>',
])


def word(txt, x, y, size, ls=0, fill="url(#logoGold)", fam="Cinzel Black", sw=None):
    sw = sw or size * .085
    a = f'x="{x}" y="{y}" text-anchor="middle" font-family="{fam}" font-size="{size}" letter-spacing="{ls}"'
    return (f'<text {a} fill="{ORANGE}" opacity=".85" filter="url(#lgGlow)">{txt}</text>'
            f'<g filter="url(#lgSh)"><text {a} fill="#1A0806" stroke="#1A0806" stroke-width="{sw * 2.2}" stroke-linejoin="round">{txt}</text>'
            f'<text {a} fill="{GOLD_INK}" stroke="url(#goldDark)" stroke-width="{sw}" stroke-linejoin="round">{txt}</text></g>'
            f'<text {a} fill="{fill}">{txt}</text>')


def mini_crown(cx, cy, s):
    """The game's crown emblem, with fire behind it."""
    g = f'<g transform="translate({cx},{cy}) scale({s})">'
    g += f'<g transform="translate(-256,-256)">{flames(256, 330, 96, 300, seed=2, licks=5)}</g>'
    g += (f'<g filter="url(#lgSh)"><path d="M-150,70 L-190,-110 L-108,-26 L-80,-160 L-38,-40 L0,-196 L38,-40 L80,-160 L108,-26 L190,-110 L150,70 Z" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="7" stroke-linejoin="round" filter="url(#bevel)"/>'
          f'<path d="M0,-186 L38,-40 L80,-150 L108,-26 L186,-100 L150,66 L0,66 Z" fill="#6E3A05" opacity=".3"/>'
          f'<path d="M-158,56 Q0,96 158,56 L152,116 Q0,156 -152,116 Z" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="7" stroke-linejoin="round" filter="url(#bevel)"/></g>')
    for x, y, r in ((-190, -112, 14), (190, -112, 14), (-80, -164, 15), (80, -164, 15), (0, -200, 18)):
        g += f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#goldD)" stroke="{GOLD_INK}" stroke-width="5"/>'
    g += f'<polygon points="0,78 26,106 0,134 -26,106" fill="url(#emberGem)" stroke="{GOLD_INK}" stroke-width="4"/>'
    for x in (-86, 86):
        g += f'<circle cx="{x}" cy="98" r="14" fill="url(#emberGem)" stroke="{GOLD_INK}" stroke-width="4"/>'
    return g + '</g>'


def logo():
    W, H = 1600, 1000
    b = mini_crown(W / 2, 250, .78)
    b += word("CROWN", W / 2, 610, 290, 6)
    # "OF" between two gold rules
    b += f'<rect x="{W / 2 - 520}" y="686" width="420" height="8" rx="4" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="2"/><rect x="{W / 2 + 100}" y="686" width="420" height="8" rx="4" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="2"/>'
    b += word("OF", W / 2, 722, 92, 10, "url(#logoFire)", "Cinzel Bold", 7)
    b += word("CINDERS", W / 2, 934, 230, 8)
    b += sparks([(250, 420, 7), (1370, 380, 8), (330, 250, 5), (1260, 220, 5), (180, 700, 6), (1440, 720, 6), (620, 80, 4), (990, 60, 5)])
    out("logo", b, W, H, defs=LOGO_DEFS)
    # one-line version for headers
    W2, H2 = 1800, 360
    b2 = mini_crown(200, 214, .62) + word("CROWN OF CINDERS", W2 / 2 + 160, 232, 112, 3)
    out("logo_wide", b2, W2, H2, defs=LOGO_DEFS)
    # square icon for the game tile and favicon
    ic = (f'<rect width="512" height="512" rx="96" fill="#0D0811"/><rect x="10" y="10" width="492" height="492" rx="88" fill="none" stroke="url(#goldD)" stroke-width="8"/>'
          f'<circle cx="256" cy="250" r="230" fill="url(#halo)"/>' + mini_crown(256, 290, .98))
    out("icon", ic, 512, 512, defs=LOGO_DEFS + '<clipPath id="icc"><rect width="512" height="512" rx="96"/></clipPath>')


def plaque():
    """The title on a plaque that sits on the top edge of the board frame in wide layouts (it covers the frame's small crown)."""
    W, H = 900, 240
    x0, x1, y0, y1, c = 36, W - 36, 96, 214, 30
    pl = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    inn = [(W / 2 + (x - W / 2) * .975, 155 + (y - 155) * .8) for x, y in pl]
    b = f'<ellipse cx="{W / 2}" cy="150" rx="430" ry="80" fill="url(#halo)" opacity=".7"/>'
    b += mini_crown(W / 2, 66, .30)
    b += f'<g filter="url(#lgSh)"><polygon points="{P(pl)}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round" filter="url(#bevel)"/>'
    b += f'<polygon points="{P(inn)}" fill="url(#obs)" stroke="{GOLD_INK}" stroke-width="4" stroke-linejoin="round"/></g>'
    b += f'<polygon points="{P([inn[7], inn[0], inn[1], (W * .62, y0 + 34), (W * .2, y0 + 62)])}" fill="#fff" opacity=".06"/>'
    b += cracks([f"M{x0 + 46},{y1 - 22} l26,-12 l14,-22", f"M{x1 - 50},{y0 + 22} l-24,14 l-10,20"], 3)
    for x in (x0 + 2, x1 - 2):
        b += (f'<g transform="translate({x},155)" filter="url(#lgSh)"><polygon points="0,-26 26,0 0,26 -26,0" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="3" stroke-linejoin="round"/>'
              f'<polygon points="0,-12 12,0 0,12 -12,0" fill="url(#emberGem)" stroke="{GOLD_INK}" stroke-width="2"/></g>')
    t = f'x="{W / 2}" y="179" text-anchor="middle" font-family="Cinzel Black" font-size="62" letter-spacing="3"'
    b += (f'<text {t} fill="{ORANGE}" opacity=".6" filter="url(#blur10)">CROWN OF CINDERS</text>'
          f'<text {t} fill="#1A0806" stroke="#1A0806" stroke-width="9" stroke-linejoin="round">CROWN OF CINDERS</text>'
          f'<text {t} fill="url(#logoGold)">CROWN OF CINDERS</text>')
    out("logo_plaque", b, W, H, defs=LOGO_DEFS)


def feature_panel():
    """The framed page shown when a bonus starts: a burned gateway of obsidian and gold, no wording (the game writes the text)."""
    W, H = 1200, 900
    R = random.Random(12)
    d = "".join([
        lin("fpIn", [(0, "#2A0F1A"), (.45, "#150A12"), (1, "#070408")]),
        lin("fpPil", [(0, "#0B0810"), (.28, "#3E3549"), (.5, "#5E546E"), (.7, "#2A2233"), (1, "#08060B")], 0, 0, 1, 0),
        lin("fpSlab", [(0, "#6A5F7C"), (.25, "#352C42"), (1, "#0D0912")]),
        lin("fpBase", [(0, "#3A3046"), (.3, "#1D1626"), (1, "#060408")]),
        rad("fpLight", [(0, PALE, .55), (.3, AMBER, .3), (.7, PINK, .1), (1, PINK, 0)], .5, 0, .9),
        rad("fpVig", [(.55, "#000", 0), (1, "#000", .75)], .5, .45, .75),
        '<filter id="fpSh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#000" flood-opacity=".8"/></filter>',
        '<filter id="fpTex" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".03 .07" numOctaves="4" seed="6"/>'
        '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.7 0 0 0 -.6"/></filter>',
        '<clipPath id="fpClip"><rect x="150" y="150" width="900" height="600"/></clipPath>',
    ])
    rim = lambda x, y, w, h, sw=6: (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="none" stroke="{GOLD_INK}" stroke-width="{sw + 5}"/>'
                                    f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="none" stroke="url(#goldD)" stroke-width="{sw}"/>')
    b = f'<ellipse cx="{W / 2}" cy="460" rx="640" ry="460" fill="url(#halo)" opacity=".55"/>'
    # the opening: dark, lit from above, with drifting embers
    b += f'<rect x="150" y="150" width="900" height="600" fill="url(#fpIn)"/><g clip-path="url(#fpClip)">'
    b += f'<ellipse cx="{W / 2}" cy="150" rx="560" ry="460" fill="url(#fpLight)"/>'
    for a0, a1, op in ((-62, -44, .10), (-34, -18, .14), (-8, 8, .18), (18, 34, .14), (44, 62, .10)):
        p0, p1 = math.radians(90 + a0), math.radians(90 + a1)
        b += f'<polygon points="{P([(W / 2 - 30, 130), (W / 2 + 30, 130), (W / 2 + 900 * math.cos(p1), 130 + 900 * math.sin(p1)), (W / 2 + 900 * math.cos(p0), 130 + 900 * math.sin(p0))])}" fill="{PALE}" opacity="{op}" filter="url(#blur10)"/>'
    for i in range(70):
        x, y, r = R.uniform(160, 1040), 750 - abs(R.gauss(0, 260)), R.uniform(1.5, 4.5)
        b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{R.choice([AMBER, ORANGE, PINK, PALE])}" opacity="{R.uniform(.25, .8):.2f}"/>'
    b += f'<rect x="150" y="150" width="900" height="600" fill="url(#fpVig)"/></g>'
    b += rim(150, 150, 900, 600)
    # pillars
    for sx in (-1, 1):
        x = W / 2 + sx * 500 - 50
        g = f'<g filter="url(#fpSh)"><rect x="{x}" y="128" width="100" height="640" fill="url(#fpPil)" stroke="#000" stroke-width="5"/>'
        for fx in (22, 40, 60, 78):
            g += f'<rect x="{x + fx - 2}" y="190" width="4" height="516" fill="#000" opacity=".45"/><rect x="{x + fx + 3}" y="190" width="2" height="516" fill="#fff" opacity=".06"/>'
        for y in (128, 700):
            g += f'<rect x="{x - 14}" y="{y}" width="128" height="68" fill="url(#fpSlab)" stroke="#000" stroke-width="5"/>'
            g += f'<rect x="{x - 14}" y="{y}" width="128" height="9" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="2"/><rect x="{x - 14}" y="{y + 59}" width="128" height="9" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="2"/>'
            g += f'<polygon points="{x + 50},{y + 16} {x + 68},{y + 34} {x + 50},{y + 52} {x + 32},{y + 34}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="2.5"/><polygon points="{x + 50},{y + 25} {x + 59},{y + 34} {x + 50},{y + 43} {x + 41},{y + 34}" fill="url(#emberGem)"/>'
        g += '</g>'
        cr = [f"M{x + 30},{250} l18,40 l-22,46 l26,50 l-14,40", f"M{x + 76},{470} l-20,36 l16,44 l-24,52"]
        b += g + cracks(cr, 4)
    # lintel with the crown, and the base slab
    b += f'<g filter="url(#fpSh)"><polygon points="{P([(40, 150), (60, 76), (W / 2 - 150, 70), (W / 2, 44), (W / 2 + 150, 70), (W - 60, 76), (W - 40, 150)])}" fill="url(#fpSlab)" stroke="#000" stroke-width="6" stroke-linejoin="round"/>'
    b += f'<polyline points="{P([(60, 76), (W / 2 - 150, 70), (W / 2, 44), (W / 2 + 150, 70), (W - 60, 76)])}" fill="none" stroke="#B8AFCC" stroke-opacity=".6" stroke-width="2.5"/>'
    b += f'<rect x="40" y="138" width="{W - 80}" height="14" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="3"/>'
    b += f'<polygon points="{P([(30, 760), (W - 30, 760), (W - 10, 850), (10, 850)])}" fill="url(#fpBase)" stroke="#000" stroke-width="6" stroke-linejoin="round"/>'
    b += f'<rect x="30" y="752" width="{W - 60}" height="14" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="3"/>'
    for x in range(120, W - 60, 152):
        b += f'<line x1="{x + R.uniform(-20, 20)}" y1="768" x2="{x + R.uniform(-30, 30)}" y2="848" stroke="#000" stroke-opacity=".6" stroke-width="4"/>'
    b += '</g>'
    b += f'<g clip-path="url(#fpAll)"><rect width="{W}" height="{H}" filter="url(#fpTex)" opacity=".5"/></g>'
    b += cracks([jag_x(R, 120, 800, 380, 812), jag_x(R, 700, 822, 1040, 800), jag_x(R, 230, 104, 420, 112), jag_x(R, 800, 110, 960, 100)], 3.5)
    for x in (300, 900):
        b += f'<g transform="translate({x},108)"><polygon points="0,-16 16,0 0,16 -16,0" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="2.5"/><polygon points="0,-7 7,0 0,7 -7,0" fill="url(#emberGem)"/></g>'
    b += mini_crown(W / 2, 76, .30)
    # fire at the foot of each pillar
    for x in (100, W - 100):
        b += flames(x, 790, 46, 150, seed=int(x), licks=3)
        b += f'<path d="M{x - 62},786 H{x + 62} L{x + 44},826 H{x - 44} Z" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round"/>'
    d += f'<clipPath id="fpAll"><path d="M40,150 L60,76 L{W / 2 - 150},70 L{W / 2},44 L{W / 2 + 150},70 L{W - 60},76 L{W - 40},150 Z M36,128 h128 v640 h-128 Z M{W - 164},128 h128 v640 h-128 Z M30,760 H{W - 30} L{W - 10},850 H10 Z"/></clipPath>'
    out("feature_panel", b, W, H, defs=LOGO_DEFS + d)


def jag_x(R, x0, y0, x1, y1, n=7, amp=9):
    pts = [(lerp(x0, x1, i / n), lerp(y0, y1, i / n) + (R.uniform(-amp, amp) if 0 < i < n else 0)) for i in range(n + 1)]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


# =============================================================================================
# UI
# =============================================================================================
UI_DEFS = "".join([
    lin("uiPanel", [(0, "#221626"), (.5, "#140C18"), (1, "#0A060C")]),
    lin("uiPanelHot", [(0, "#3A1220"), (.6, "#1C0A12"), (1, "#0C0508")]),
    '<filter id="uiSh" x="-10%" y="-20%" width="120%" height="150%"><feDropShadow dx="0" dy="8" stdDeviation="8" flood-color="#000" flood-opacity=".7"/></filter>',
    '<filter id="ub6" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6"/></filter>',
])


def plate_path(x, y, w, h, cut):
    """A plaque with clipped corners."""
    return (f"M{x + cut},{y} H{x + w - cut} L{x + w},{y + cut} V{y + h - cut} L{x + w - cut},{y + h} H{x + cut} L{x},{y + h - cut} V{y + cut} Z")


def win_plates():
    W, H = 1000, 300
    tiers = {
        # name: (glow colour, flame count, flame height, wings, crown, panel)
        "smoulder": (ORANGE, 0, 0, False, False, "uiPanel"),
        "blaze": (ORANGE, 7, 90, False, False, "uiPanel"),
        "inferno": (PINK, 11, 130, False, False, "uiPanelHot"),
        "rebirth": (AMBER, 9, 120, True, False, "uiPanelHot"),
        "max": (YELLOW, 13, 150, True, True, "uiPanelHot"),
    }
    for i, (name, (gc, nf, fh, wings, crown, panel)) in enumerate(tiers.items()):
        R = random.Random(i + 3)
        px, py, pw, ph = 130, 118, 740, 150
        b = f'<ellipse cx="{W / 2}" cy="{py + ph / 2}" rx="{pw * .62}" ry="{ph * .95}" fill="{gc}" opacity="{.25 + .08 * i}" filter="url(#blur20)"/>'
        if wings:
            for sx in (-1, 1):
                w = ""
                for k in range(8):
                    t = k / 7
                    ang = lerp(28, -62, t)
                    ln = 150 * (0.6 + 0.4 * math.sin(math.pi * t * .9 + .2))
                    w += f'<g transform="translate({W / 2 + sx * (300 + t * 40):.1f},{py + ph * .6 - t * 50:.1f}) scale({sx},1) rotate({ang:.1f})">{SY.feather(ln, 24, "url(#fthOuter)", curve=-.18)}</g>'
                for k in range(6):
                    t = k / 5
                    ang = lerp(24, -54, t)
                    w += f'<g transform="translate({W / 2 + sx * (300 + t * 36):.1f},{py + ph * .6 - t * 44:.1f}) scale({sx},1) rotate({ang:.1f})">{SY.feather(84, 20, "url(#fthMid)", curve=-.18)}</g>'
                b += f'<g filter="url(#glowS)">{w}</g>'
        for k in range(nf):
            fx = px + 40 + (pw - 80) * (k / max(1, nf - 1))
            hh = fh * (0.55 + 0.45 * math.sin(math.pi * k / max(1, nf - 1))) * R.uniform(.8, 1.1)
            b += flames(fx, py + 16, 26 + fh * .08, hh, seed=i * 20 + k, licks=1 if k % 2 else 3, glow=False)
        b += '<g filter="url(#uiSh)">'
        b += f'<path d="{plate_path(px - 10, py - 10, pw + 20, ph + 20, 34)}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round" filter="url(#bevel)"/>'
        b += f'<path d="{plate_path(px, py, pw, ph, 28)}" fill="url(#{panel})" stroke="{GOLD_INK}" stroke-width="4" stroke-linejoin="round"/>'
        b += '</g>'
        b += f'<path d="{plate_path(px + 10, py + 10, pw - 20, ph - 20, 22)}" fill="none" stroke="url(#goldD)" stroke-opacity=".5" stroke-width="2"/>'
        b += f'<path d="M{px + 30},{py + 6} H{px + pw - 30}" stroke="#fff" stroke-opacity=".10" stroke-width="3"/>'
        # end caps
        for sx in (-1, 1):
            cx = W / 2 + sx * (pw / 2 + 4)
            b += (f'<g transform="translate({cx},{py + ph / 2})" filter="url(#uiSh)"><polygon points="0,-34 30,0 0,34 -30,0" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="4" stroke-linejoin="round"/>'
                  f'<polygon points="0,-16 14,0 0,16 -14,0" fill="url(#emberGem)" stroke="{GOLD_INK}" stroke-width="2"/></g>')
        if crown:
            b += mini_crown(W / 2, py - 6, .30)
        else:
            b += f'<g transform="translate({W / 2},{py - 4})" filter="url(#uiSh)"><polygon points="0,-22 26,0 0,22 -26,0" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="4"/><polygon points="0,-10 11,0 0,10 -11,0" fill="url(#emberGem)"/></g>'
        if i >= 1:
            cr = cracks([f"M{px + 40},{py + ph - 30} l30,10 l16,-14 l34,8", f"M{px + pw - 44},{py + 34} l-28,-8 l-20,14 l-30,-6"], 2.4)
            b += cr
        out(f"win_{name}", b, W, H, defs=UI_DEFS + SY.PHX_DEFS + LOGO_DEFS)


def buy_cards():
    W, H = 420, 560
    cards = {"ember": ORANGE, "freespins": AMBER, "inferno": PINK, "phoenix": YELLOW}
    for i, (name, gc) in enumerate(cards.items()):
        b = f'<rect x="20" y="20" width="{W - 40}" height="{H - 40}" rx="34" fill="{gc}" opacity=".35" filter="url(#blur10)"/>'
        b += '<g filter="url(#uiSh)">'
        b += f'<path d="{plate_path(16, 16, W - 32, H - 32, 36)}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round" filter="url(#bevel)"/>'
        b += f'<path d="{plate_path(27, 27, W - 54, H - 54, 30)}" fill="url(#{"uiPanelHot" if i >= 2 else "uiPanel"})" stroke="{GOLD_INK}" stroke-width="4" stroke-linejoin="round"/>'
        b += '</g>'
        b += f'<path d="{plate_path(38, 38, W - 76, H - 76, 24)}" fill="none" stroke="url(#goldD)" stroke-opacity=".45" stroke-width="2"/>'
        # picture well in the top half
        b += f'<circle cx="{W / 2}" cy="186" r="150" fill="url(#{"haloGold" if i % 2 else "halo"})"/>'
        if name == "ember":
            for k, (dx, dy) in enumerate(((-74, 18), (0, -34), (74, 18))):
                b += f'<g transform="translate({W / 2 + dx - 50},{186 + dy - 50}) scale(.78125)">{ember_tile(ORANGE, AMBER, "#5A1606", 5 + k)}</g>'
        elif name == "freespins":
            b += f'<g transform="translate({W / 2 - 140},{186 - 150}) scale(.547)">{crown_art()}</g>'
        elif name == "inferno":
            b += f'<clipPath id="cardclip"><path d="{plate_path(29, 29, W - 58, H - 58, 30)}"/></clipPath><g clip-path="url(#cardclip)">{flames(W / 2, 346, 84, 300, seed=77, licks=5, spread=.9)}</g>'
            b += f'<g transform="translate({W / 2 - 120},{186 - 104}) scale(.47)">{crown_art()}</g>'
        else:
            p = SY.phoenix_parts()
            b += f'<g transform="translate({W / 2 - 150},{186 - 156}) scale(.586)"><g filter="url(#glow)">{p["tail"]}{p["wingL"]}{p["wingR"]}</g>{p["body"]}</g>'
        # divider under the picture
        b += f'<rect x="70" y="352" width="{W - 140}" height="5" rx="2.5" fill="url(#goldH)"/><polygon points="{W / 2},342 {W / 2 + 13},354.5 {W / 2},367 {W / 2 - 13},354.5" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="2.5"/>'
        out(f"buy_{name}", b, W, H, defs=UI_DEFS + SY.PHX_DEFS)


def crown_art():
    """The scatter crown without its halo, in a 512 box."""
    s = SY.SYMS["S"]
    return s[s.index("</defs>") + 7:-6]


def panels():
    # panel.png 800x320: stretched by the game, so the border is thin
    W, H = 800, 320
    b = '<g filter="url(#uiSh)">'
    b += f'<path d="{plate_path(14, 12, W - 28, H - 30, 30)}" fill="url(#uiPanel)" fill-opacity=".94" stroke="{GOLD_INK}" stroke-width="9" stroke-linejoin="round"/>'
    b += f'<path d="{plate_path(14, 12, W - 28, H - 30, 30)}" fill="none" stroke="url(#goldD)" stroke-width="5" stroke-linejoin="round"/></g>'
    b += f'<path d="{plate_path(26, 24, W - 52, H - 54, 22)}" fill="none" stroke="url(#goldD)" stroke-opacity=".35" stroke-width="2"/>'
    for x, y in ((14 + 15, 12 + 15), (W - 29, 27), (29, H - 33), (W - 29, H - 33)):
        b += f'<polygon points="{x},{y - 9} {x + 9},{y} {x},{y + 9} {x - 9},{y}" fill="url(#emberGem)" stroke="{GOLD_INK}" stroke-width="2"/>'
    out("panel", b, W, H, defs=UI_DEFS)
    # panel9.png 192x192: nine-slice version, insets 56 on every side
    W = H = 192
    b = '<g filter="url(#uiSh)">'
    b += f'<path d="{plate_path(12, 10, W - 24, H - 26, 26)}" fill="url(#uiPanel)" fill-opacity=".94" stroke="{GOLD_INK}" stroke-width="8" stroke-linejoin="round"/>'
    b += f'<path d="{plate_path(12, 10, W - 24, H - 26, 26)}" fill="none" stroke="url(#goldD)" stroke-width="4.5" stroke-linejoin="round"/></g>'
    b += f'<path d="{plate_path(22, 20, W - 44, H - 46, 20)}" fill="none" stroke="url(#goldD)" stroke-opacity=".35" stroke-width="2"/>'
    out("panel9", b, W, H, defs=UI_DEFS)
    # buttons: gold call to action, dark secondary, round
    for name, fill, txt in (("btn_gold", "url(#gold)", None), ("btn_dark", "url(#uiPanel)", None)):
        W, H = 480, 140
        b = f'<rect x="24" y="26" width="{W - 48}" height="{H - 56}" rx="44" fill="{ORANGE}" opacity=".45" filter="url(#blur10)"/>' if name == "btn_gold" else ""
        b += '<g filter="url(#uiSh)">'
        b += f'<path d="{plate_path(14, 12, W - 28, H - 36, 26)}" fill="{fill}" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round" {"filter=\"url(#bevel)\"" if name == "btn_gold" else ""}/>'
        if name == "btn_dark":
            b += f'<path d="{plate_path(14, 12, W - 28, H - 36, 26)}" fill="none" stroke="url(#goldD)" stroke-width="4" stroke-linejoin="round"/>'
        b += '</g>'
        b += f'<path d="{plate_path(24, 21, W - 48, H - 54, 20)}" fill="none" stroke="{"#fff" if name == "btn_gold" else "url(#goldD)"}" stroke-opacity=".35" stroke-width="2"/>'
        b += f'<path d="M48,24 H{W - 48}" stroke="#fff" stroke-opacity="{.5 if name == "btn_gold" else .12}" stroke-width="3" stroke-linecap="round"/>'
        out(name, b, W, H, defs=UI_DEFS)
    W = H = 200
    b = f'<circle cx="100" cy="100" r="84" fill="{ORANGE}" opacity=".5" filter="url(#blur10)"/><g filter="url(#uiSh)"><circle cx="100" cy="96" r="80" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="5" filter="url(#bevel)"/>'
    b += f'<circle cx="100" cy="96" r="64" fill="url(#uiPanelHot)" stroke="{GOLD_INK}" stroke-width="4"/></g><circle cx="100" cy="96" r="56" fill="none" stroke="url(#goldD)" stroke-opacity=".5" stroke-width="2"/>'
    out("btn_round", b, W, H, defs=UI_DEFS)


# =============================================================================================
# Ember cells and effects
# =============================================================================================
def ember_tile(c1, c2, dk, seed=1, hot=0.0):
    """A glowing coal that sits behind a symbol (128 box). Returns a fragment with its own gradients."""
    R = random.Random(seed)
    u = f"e{seed}{c1[1:]}"
    d = (rad(u + "r", [(0, c2, .42 + .12 * hot), (.55, c1, .40 + .15 * hot), (1, dk, .7)], .5, .6, .65)
         + lin(u + "l", [(0, c1), (1, c2)], 0, 1, 0, 0)
         + f'<clipPath id="{u}c"><rect x="10" y="10" width="108" height="108" rx="16"/></clipPath>')
    g = f'<defs>{d}</defs>'
    g += f'<rect x="10" y="10" width="108" height="108" rx="16" fill="none" stroke="{c1}" stroke-width="9" opacity=".9" filter="url(#blur4)"/>'
    g += f'<rect x="10" y="10" width="108" height="108" rx="16" fill="{dk}" fill-opacity=".85"/>'
    g += f'<rect x="10" y="10" width="108" height="108" rx="16" fill="url(#{u}r)"/>'
    # coal plates: dark islands with glowing seams between them
    pts = [(64 + 52 * math.cos(a) * R.uniform(.55, 1.1), 64 + 52 * math.sin(a) * R.uniform(.55, 1.1)) for a in [i * 2 * math.pi / 9 + R.uniform(-.2, .2) for i in range(9)]]
    seams = []
    for i, (x, y) in enumerate(pts):
        near = sorted(pts, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)[1:3]
        for nx, ny in near:
            mx, my = (x + nx) / 2 + R.uniform(-6, 6), (y + ny) / 2 + R.uniform(-6, 6)
            seams.append(f"M{x:.1f},{y:.1f} L{mx:.1f},{my:.1f} L{nx:.1f},{ny:.1f}")
    sd = " ".join(seams)
    g += f'<g clip-path="url(#{u}c)"><path d="{sd}" fill="none" stroke="{c2}" stroke-width="5" opacity=".30" filter="url(#blur4)"/><path d="{sd}" fill="none" stroke="{c2}" stroke-width="1.2" opacity=".38" stroke-linejoin="round"/></g>'
    g += f'<rect x="10" y="10" width="108" height="108" rx="16" fill="none" stroke="url(#{u}l)" stroke-width="3.5"/>'
    g += f'<rect x="14.5" y="14.5" width="99" height="99" rx="12" fill="none" stroke="#fff" stroke-opacity="{.18 + .3 * hot}" stroke-width="1.2"/>'
    return g


def flame_frame(ph):
    """One frame of the looping flame (128x192 box). ph = phase 0..1."""
    a = 2 * math.pi * ph
    cx, by = 64, 178
    spec = [  # offset x, width, height, lean
        (0, 30, 150 * (1 + .07 * math.sin(2 * a + 1)), .22 * math.sin(a)),
        (-22, 19, 92 * (1 + .16 * math.sin(a + 2.1)), -.30 + .22 * math.sin(a + 1.3)),
        (22, 18, 84 * (1 + .18 * math.sin(a + 4.0)), .30 + .22 * math.sin(a + 3.1)),
    ]
    g = ""
    for fill, ws, hs in (("url(#fire)", 1.0, 1.0), ("url(#fireMid)", .68, .74), ("url(#fireCore)", .40, .46)):
        d = " ".join(tongue(cx + ox * (ws ** .5), by, w * ws, h * hs, ln) for ox, w, h, ln in spec)
        # a flamelet that breaks off and rises through the loop
        fy = by - 120 - 50 * ph
        fs = (1 - ph) * ws
        if fs > .08:
            d += " " + tongue(cx + 10 * math.sin(a) + 6, fy, 9 * fs, 30 * fs * hs, .3 * math.cos(a))
        g += f'<path d="{d}" fill="{fill}"/>'
    return f'<g filter="url(#glowS)">{g}</g>'


def effects():
    tiers = {"ember_low": (ORANGE, AMBER, "#3A1004", 0.0), "ember_mid": (PINK, ORANGE, "#3E0614", .4), "ember_high": ("#FFC2D6", "#FFFFFF", "#7A1E3A", 1.0)}
    for i, (n, (c1, c2, dk, hot)) in enumerate(tiers.items()):
        out(n, ember_tile(c1, c2, dk, 11 + i, hot), 128, 128)
    out("win_frame", f'<rect x="10" y="10" width="108" height="108" rx="16" fill="none" stroke="{PALE}" stroke-width="10" filter="url(#blur4)"/>'
        f'<rect x="10" y="10" width="108" height="108" rx="16" fill="{PALE}" fill-opacity=".12" stroke="{WHITEHOT}" stroke-width="4"/>'
        f'<rect x="15" y="15" width="98" height="98" rx="12" fill="none" stroke="{AMBER}" stroke-width="1.5" stroke-opacity=".8"/>', 128, 128)
    out("spark", '<circle cx="32" cy="32" r="32" fill="url(#sp)"/>', 64, 64,
        defs=rad("sp", [(0, "#fff"), (.22, PALE), (.5, ORANGE, .6), (1, PINK, 0)]))
    out("glow", '<circle cx="128" cy="128" r="128" fill="url(#gl)"/>', 256, 256,
        defs=rad("gl", [(0, PALE, .95), (.35, ORANGE, .55), (1, PINK, 0)]))
    out("flame", flame_frame(0), 128, 192)
    for f in range(8):
        out(f"flame_{f}", flame_frame(f / 8), 128, 192)
    # ash flake: a pale grey shard
    out("ash", f'<polygon points="10,36 24,12 46,8 56,26 44,52 22,56" fill="url(#ash)" opacity=".9"/><polygon points="24,12 46,8 34,30" fill="#fff" opacity=".35"/>'
        f'<polygon points="10,36 22,56 34,30" fill="#000" opacity=".25"/><path d="M40,48 l10,-18" stroke="{ORANGE}" stroke-width="2.5" opacity=".9"/>', 64, 64)
    # ember streak: for fast movers and the Phoenix trail
    out("streak", '<ellipse cx="64" cy="16" rx="62" ry="9" fill="url(#st)"/><ellipse cx="96" cy="16" rx="26" ry="5" fill="#fff" opacity=".85" filter="url(#blur4)"/>', 128, 32,
        defs=lin("st", [(0, PINK, 0), (.5, ORANGE, .7), (.85, PALE, 1), (1, "#fff", 0)], 0, 0, 1, 0))
    # smoke puff
    out("smoke", '<circle cx="64" cy="64" r="60" fill="url(#sm)" filter="url(#smk)"/>', 128, 128,
        defs=rad("sm", [(0, "#B9B3C2", .55), (.5, "#6F687A", .3), (1, "#2E2937", 0)])
        + '<filter id="smk" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="3" seed="5" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="26"/></filter>')
    # shockwave ring for the Phoenix burst and ember flares
    out("ring", f'<circle cx="128" cy="128" r="104" fill="none" stroke="{ORANGE}" stroke-width="22" opacity=".7" filter="url(#blur10)"/><circle cx="128" cy="128" r="104" fill="none" stroke="{PALE}" stroke-width="5"/>', 256, 256)
    # light ray for big wins
    out("ray", '<polygon points="128,256 96,0 160,0" fill="url(#ry)"/>', 256, 256,
        defs=lin("ry", [(0, PALE, 0), (.6, AMBER, .35), (1, PALE, .7)], 0, 0, 0, 1))


def anticipation():
    """Highlight for a reel that is still spinning with a bonus in reach. One column is 100x500 units; the art is 120x520
    (10 units of glow on every side) and is rendered at 2x."""
    VW, VH = 120, 520
    x, y, w, h, r = 10, 10, 100, 500, 11
    d = "".join([
        lin("anFill", [(0, PINK, 0), (.35, PINK, .10), (.75, ORANGE, .26), (1, AMBER, .50)]),
        lin("anEdge", [(0, PINK), (.45, ORANGE), (.8, YELLOW), (1, WHITEHOT)]),
        lin("anStreak", [(0, PALE, 0), (.6, AMBER, .55), (1, WHITEHOT, .95)]),
        rad("anPool", [(0, WHITEHOT, .95), (.3, YELLOW, .7), (.65, ORANGE, .3), (1, PINK, 0)]),
        '<filter id="an2" x="-60%" y="-10%" width="220%" height="120%"><feGaussianBlur stdDeviation="2"/></filter>'
        '<filter id="an5" x="-60%" y="-10%" width="220%" height="120%"><feGaussianBlur stdDeviation="5"/></filter>',
        f'<clipPath id="anClip"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>',
    ])
    rect = f'x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"'
    # ---- frame: drawn with normal blending, over the reel and under the symbols ----
    f = f'<rect {rect} fill="none" stroke="{ORANGE}" stroke-width="9" opacity=".85" filter="url(#an5)"/>'
    f += f'<rect {rect} fill="url(#anFill)"/>'
    f += f'<rect {rect} fill="none" stroke="#2A0D06" stroke-width="5.5"/>'
    f += f'<rect {rect} fill="none" stroke="url(#anEdge)" stroke-width="3.2"/>'
    f += f'<rect x="{x + 4}" y="{y + 4}" width="{w - 8}" height="{h - 8}" rx="{r - 3}" fill="none" stroke="{PALE}" stroke-opacity=".45" stroke-width=".8"/>'
    # faint lines between the five cells, so the column still reads as a reel
    for i in range(1, 5):
        f += f'<line x1="{x + 14}" y1="{y + i * 100}" x2="{x + w - 14}" y2="{y + i * 100}" stroke="{AMBER}" stroke-opacity=".22" stroke-width="1"/>'
    # corner studs and a crown marker at the top
    for cx, cy in ((x + 3, y + 3), (x + w - 3, y + 3), (x + 3, y + h - 3), (x + w - 3, y + h - 3)):
        f += f'<polygon points="{cx},{cy - 6} {cx + 6},{cy} {cx},{cy + 6} {cx - 6},{cy}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="1"/><polygon points="{cx},{cy - 2.6} {cx + 2.6},{cy} {cx},{cy + 2.6} {cx - 2.6},{cy}" fill="url(#emberGem)"/>'
    f += (f'<g transform="translate({VW / 2},{y + 1})"><circle cx="0" cy="0" r="16" fill="url(#hot)" opacity=".7"/>'
          f'<path d="M-13,6 L-16,-7 L-9,-1 L-5,-10 L0,-2 L5,-10 L9,-1 L16,-7 L13,6 Z" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="1.2" stroke-linejoin="round"/>'
          f'<polygon points="0,0 3,3 0,6 -3,3" fill="url(#emberGem)"/></g>')
    out("antic_frame", f, VW, VH, VW * 2, VH * 2, d)
    # ---- heat: additive; pulse its alpha and stretch it a little in y ----
    R = random.Random(12)
    g = f'<g clip-path="url(#anClip)"><ellipse cx="{VW / 2}" cy="{y + h + 10}" rx="{w * .75}" ry="150" fill="url(#anPool)"/>'
    st = ""
    for i in range(13):
        sx = x + 6 + (w - 12) * (i + R.uniform(.1, .9)) / 13
        hh = R.uniform(.25, .95) * h
        ww = R.uniform(1.2, 3.4)
        st += f'<rect x="{sx - ww / 2:.1f}" y="{y + h - hh:.1f}" width="{ww:.1f}" height="{hh:.1f}" rx="{ww / 2:.1f}" fill="url(#anStreak)" opacity="{R.uniform(.35, .8):.2f}"/>'
    g += f'<g filter="url(#an2)">{st}</g></g>'
    g += f'<rect {rect} fill="none" stroke="{AMBER}" stroke-width="5" opacity=".7" filter="url(#an5)"/>'
    out("antic_heat", g, VW, VH, VW * 2, VH * 2, d)
    # ---- chevrons: an additive tile that repeats upward; scroll it up the column ----
    c = ""
    for k, (yy, op) in enumerate(((78, .75), (58, .45), (38, .22))):
        c += f'<path d="M20,{yy} L50,{yy - 22} L80,{yy}" fill="none" stroke="{[PALE, AMBER, ORANGE][k]}" stroke-width="{7 - k * 1.5}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'
    c = f'<g filter="url(#an2)" opacity=".7">{c}</g>' + c
    out("antic_chevron", c, 100, 100, 200, 200, d)


def loading():
    """Loading bar: an empty track and a molten fill on the same 900x120 canvas, so the game draws both at one
    position and reveals the fill from the left. The channel runs from x=44 to x=856, y=42 to y=78."""
    W, H = 900, 120
    cx0, cy0, cw, chh = 44, 42, 812, 36
    d = "".join([
        lin("ldChan", [(0, "#000"), (.5, "#0C060A"), (1, "#1C0E14")]),
        lin("ldFill", [(0, PINK), (.14, ORANGE), (.5, AMBER), (.85, YELLOW), (1, WHITEHOT)], 0, 0, 1, 0),
        lin("ldShine", [(0, "#fff", .75), (.45, "#fff", .12), (.55, "#000", 0), (1, "#3A0610", .45)]),
        f'<clipPath id="ldClip"><rect x="{cx0}" y="{cy0}" width="{cw}" height="{chh}" rx="{chh / 2}"/></clipPath>',
    ])
    t = '<g filter="url(#uiSh)">'
    t += f'<path d="{plate_path(10, 16, W - 20, 88, 34)}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round" filter="url(#bevel)"/>'
    t += f'<path d="{plate_path(21, 26, W - 42, 68, 27)}" fill="url(#uiPanel)" stroke="{GOLD_INK}" stroke-width="4" stroke-linejoin="round"/></g>'
    t += f'<rect x="{cx0 - 3}" y="{cy0 - 3}" width="{cw + 6}" height="{chh + 6}" rx="{chh / 2 + 3}" fill="url(#goldD)" stroke="{GOLD_INK}" stroke-width="2"/>'
    t += f'<rect x="{cx0}" y="{cy0}" width="{cw}" height="{chh}" rx="{chh / 2}" fill="url(#ldChan)"/>'
    t += f'<rect x="{cx0 + 8}" y="{cy0 + chh - 7}" width="{cw - 16}" height="2" rx="1" fill="{ORANGE}" opacity=".25"/>'
    for sx in (-1, 1):
        ex = W / 2 + sx * (W / 2 - 14)
        t += (f'<g transform="translate({ex},60)" filter="url(#uiSh)"><polygon points="0,-30 26,0 0,30 -26,0" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="4" stroke-linejoin="round"/>'
              f'<polygon points="0,-13 12,0 0,13 -12,0" fill="url(#emberGem)" stroke="{GOLD_INK}" stroke-width="2"/></g>')
    t += f'<g transform="translate({W / 2},17)" filter="url(#uiSh)"><path d="M-22,10 L-27,-12 L-15,-2 L-8,-17 L0,-4 L8,-17 L15,-2 L27,-12 L22,10 Z" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="2.5" stroke-linejoin="round"/><polygon points="0,-1 5,4 0,9 -5,4" fill="url(#emberGem)"/></g>'
    out("load_track", t, W, H, defs=UI_DEFS + d)
    R = random.Random(8)
    f = f'<rect x="{cx0 - 4}" y="{cy0 - 4}" width="{cw + 8}" height="{chh + 8}" rx="{chh / 2 + 4}" fill="{ORANGE}" opacity=".55" filter="url(#ub6)"/>'
    f += f'<g clip-path="url(#ldClip)"><rect x="{cx0}" y="{cy0}" width="{cw}" height="{chh}" fill="url(#ldFill)"/>'
    # slow lava swirls and bright seams
    for i in range(26):
        x = cx0 + R.uniform(0, cw); w = R.uniform(40, 130); yy = cy0 + R.uniform(4, chh - 4)
        f += f'<path d="M{x:.0f},{yy:.0f} q{w * .25:.0f},{R.uniform(-9, 9):.0f} {w * .5:.0f},0 t{w * .5:.0f},0" fill="none" stroke="{R.choice([PALE, YELLOW, "#B0123E", PINK])}" stroke-width="{R.uniform(1.5, 4):.1f}" stroke-linecap="round" opacity="{R.uniform(.25, .6):.2f}"/>'
    f += f'<rect x="{cx0}" y="{cy0}" width="{cw}" height="{chh}" fill="url(#ldShine)"/></g>'
    out("load_fill", f, W, H, defs=UI_DEFS + d)


def intro():
    """Bonus description page: three feature cards whose picture bursts out of the top, a volatility badge and a
    max win seal. No words are baked in (the game draws headings and text live); only the multiplier numbers."""
    W, H = 520, 800
    top = 190      # the card body starts here; the picture sits above and over it
    cards = (("intro_embers", ORANGE, "uiPanel"), ("intro_rebirth", AMBER, "uiPanelHot"), ("intro_phoenix", PINK, "uiPanelHot"))
    for i, (name, gc, panel) in enumerate(cards):
        b = f'<rect x="26" y="{top + 10}" width="{W - 52}" height="{H - top - 36}" rx="36" fill="{gc}" opacity=".45" filter="url(#blur10)"/>'
        b += '<g filter="url(#uiSh)">'
        b += f'<path d="{plate_path(18, top, W - 36, H - top - 22, 40)}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round" filter="url(#bevel)"/>'
        b += f'<path d="{plate_path(30, top + 12, W - 60, H - top - 46, 33)}" fill="url(#{panel})" stroke="{GOLD_INK}" stroke-width="4" stroke-linejoin="round"/></g>'
        b += f'<path d="{plate_path(42, top + 24, W - 84, H - top - 70, 26)}" fill="none" stroke="url(#goldD)" stroke-opacity=".45" stroke-width="2"/>'
        # heat rising inside the top of the card, behind the picture
        b += f'<clipPath id="ic{i}"><path d="{plate_path(32, top + 14, W - 64, H - top - 50, 32)}"/></clipPath>'
        b += f'<g clip-path="url(#ic{i})"><ellipse cx="{W / 2}" cy="{top + 40}" rx="230" ry="210" fill="url(#{"haloGold" if i else "halo"})"/></g>'
        # divider between the picture and the text block
        b += f'<rect x="84" y="430" width="{W - 168}" height="5" rx="2.5" fill="url(#goldH)"/><polygon points="{W / 2},418 {W / 2 + 15},432.5 {W / 2},447 {W / 2 - 15},432.5" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="2.5"/>'
        # corner gems at the bottom
        for cx in (62, W - 62):
            b += f'<polygon points="{cx},{H - 62} {cx + 9},{H - 53} {cx},{H - 44} {cx - 9},{H - 53}" fill="url(#emberGem)" stroke="{GOLD_INK}" stroke-width="2"/>'
        # ---- picture ----
        if name == "intro_embers":
            tiles = (("x2", ORANGE, AMBER, "#3A1004", 0.0, -142, 96, -9, 1.3), ("x256", "#FFC2D6", "#FFFFFF", "#7A1E3A", 1.0, 142, 96, 9, 1.3), ("x16", PINK, ORANGE, "#3E0614", .4, 0, -6, 0, 1.6))
            for k, (txt, c1, c2, dk, hot, dx, dy, rot, sc) in enumerate(tiles):
                cx, cy = W / 2 + dx, 196 + dy
                b += f'<g transform="translate({cx},{cy}) rotate({rot}) scale({sc}) translate(-64,-64)" filter="url(#uiSh)">{ember_tile(c1, c2, dk, 40 + k, hot)}</g>'
                fs = 46 * sc * (.8 if len(txt) > 3 else 1)
                b += (f'<g transform="translate({cx},{cy}) rotate({rot})"><text x="0" y="{fs * .36}" text-anchor="middle" font-family="Cinzel Black" font-size="{fs}" fill="#2A0D06" stroke="#2A0D06" stroke-width="{fs * .2}" stroke-linejoin="round">{txt}</text>'
                      f'<text x="0" y="{fs * .36}" text-anchor="middle" font-family="Cinzel Black" font-size="{fs}" fill="url(#logoGold)">{txt}</text></g>')
        elif name == "intro_rebirth":
            b += flames(W / 2, 330, 110, 320, seed=77, licks=5, spread=.95)
            b += f'<g transform="translate({W / 2 - 205},{-18}) scale(.8)">{crown_art()}</g>'
        else:
            p = SY.phoenix_parts()
            b += f'<g transform="translate({W / 2 - 256 * .76},{24}) scale(.76)"><g filter="url(#glow)">{p["tail"]}{p["wingL"]}{p["wingR"]}</g><g filter="url(#shadow)">{p["body"]}</g></g>'
        b += sparks([(70, 150, 4), (450, 120, 4), (110, 60, 3), (420, 50, 3)], seed=i)
        out(name, b, W, H, defs=UI_DEFS + SY.PHX_DEFS + LOGO_DEFS)
    # ---- volatility badge: label goes on the left half (drawn live), five flames on the right ----
    W, H = 560, 130
    b = '<g filter="url(#uiSh)">'
    b += f'<path d="{plate_path(12, 22, W - 24, 86, 30)}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round" filter="url(#bevel)"/>'
    b += f'<path d="{plate_path(22, 31, W - 44, 68, 24)}" fill="url(#uiPanelHot)" stroke="{GOLD_INK}" stroke-width="3.5" stroke-linejoin="round"/></g>'
    for k in range(5):
        b += flames(330 + k * 44, 92, 15, 58, seed=60 + k, licks=1, glow=False)
    b += f'<g transform="translate({W / 2},22)" filter="url(#uiSh)"><path d="M-22,10 L-27,-12 L-15,-2 L-8,-17 L0,-4 L8,-17 L15,-2 L27,-12 L22,10 Z" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="2.5" stroke-linejoin="round"/><polygon points="0,-1 5,4 0,9 -5,4" fill="url(#emberGem)"/></g>'
    out("intro_volatility", b, W, H, defs=UI_DEFS)
    # ---- max win seal: a sunburst medallion; the number is drawn live in the middle ----
    S = 300
    pts = []
    for k in range(40):
        a = math.radians(k * 9)
        r = 138 if k % 2 == 0 else 120
        pts.append((150 + r * math.cos(a), 146 + r * math.sin(a)))
    b = f'<circle cx="150" cy="146" r="130" fill="{ORANGE}" opacity=".5" filter="url(#blur10)"/><g filter="url(#uiSh)">'
    b += f'<polygon points="{P(pts)}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="4" stroke-linejoin="round" filter="url(#bevel)"/>'
    b += f'<circle cx="150" cy="146" r="104" fill="url(#uiPanelHot)" stroke="{GOLD_INK}" stroke-width="4"/></g>'
    b += f'<circle cx="150" cy="146" r="94" fill="none" stroke="url(#goldD)" stroke-width="2.5" stroke-dasharray="3 7" opacity=".8"/>'
    b += f'<circle cx="150" cy="146" r="100" fill="url(#halo)" opacity=".8"/>'
    out("intro_seal", b, S, S, defs=UI_DEFS)


if __name__ == "__main__":
    intro()
    loading()
    anticipation()
    phoenix_big(); logo(); plaque(); feature_panel(); win_plates(); buy_cards(); panels(); effects()
    print("extras written")
