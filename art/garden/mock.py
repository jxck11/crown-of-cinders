"""A full-screen picture of the game in the new style, for looking at before anything is built in.
usage: python3 mock.py <out.svg> [night]"""
import sys, math, random, base64
import lib
from lib import *
import scene, symbols, kingparts
from lettering import title

W, H = 1422, 800
night = len(sys.argv) > 2 and sys.argv[2] == "night"


def inner(svg_text):
    a = svg_text.index(">") + 1
    return svg_text[a:svg_text.rindex("</svg>")]


def nest(svg_text, x, y, w, h, vw, vh):
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {vw} {vh}">{inner(svg_text)}</svg>'


png = base64.b64encode(open("build/scene_png1/bg_feature.png" if night else "build/scene_png1/bg_base.png", "rb").read()).decode()
world = f'<image x="{(W - 1450) / 2}" y="{(H - 1450) / 2}" width="1450" height="1450" href="data:image/png;base64,{png}"/>'
P = scene.place
# scenery: the corners carry the trees, the ash between stays open
world += P("lava_rill", 1250, 742, .52, -8)
world += P("rock_b", 1380, 250, .6) + P("rock_c", 1130, 40, .6)
world += P("rock_b", 70, 690, .7) + P("rock_c", 170, 760, .6) + P("rock_a", 1392, 640, .5)
world += P("lava_pool", 1300, 560, .34)
world += P("stone_a", 196, 560, .86) + P("stone_b", 110, 470, .8) + P("stone_c", 258, 470, .8) + P("stone_b", 60, 360, .7) + P("stone_c", 300, 640, .7)
world += P("lantern", 318, 318, .55) + P("lantern", 1150, 690, .5)
world += P("mushrooms", 90, 600, .7) + P("mushrooms", 1372, 330, .6) + P("sprout", 330, 730, .8) + P("sprout", 1130, 118, .8) + P("sprout", 250, 250, .7)
world += P("pebbles", 380, 96, .8) + P("pebbles", 1120, 560, .8) + P("leaves", 220, 190, .8) + P("leaves", 1200, 470, .7) + P("leaves", 380, 700, .6)

bw = 600 * .97
bx, by = W / 2 - bw / 2, 800 * .405 - 500 * .97 / 2
cell = 100 * .97
world += nest(scene.board_bed(night=night), bx - 54 * .97, by - 54 * .97, 708 * .97, 608 * .97, 1416, 1216)
ks = .44
world += f'<g transform="translate({184 - 300 * ks:.1f} {560 - 730 * ks:.1f}) scale({ks})">{kingparts.whole((6, 0)).replace("<!--S-->", "").replace("<!--/S-->", "")}</g>'
# trees lean in over the corners, above everything
world += P("canopy_a", 60, 70, .95) + P("canopy_b", 250, -30, .8) + P("pine_a", -40, 300, .7)
world += P("canopy_b", 1390, 800, .9) + P("pine_a", 1240, 850, .6) + P("canopy_a", 1470, -70, .5)
world += P("pine_a", 420, 840, .5)

body = world
if night:
    # the same garden after dark: everything cools and dims, and only fire gives light
    body += f'<rect width="{W}" height="{H}" fill="#22348A" opacity=".55" style="mix-blend-mode:multiply"/>'
    body += f'<rect width="{W}" height="{H}" fill="#0A1040" opacity=".25"/>'
    lights = [(318, 240, 150, LAVA2), (1150, 615, 140, LAVA2), (1300, 560, 170, LAVA1), (1180, 760, 220, LAVA1), (1330, 720, 180, LAVA1),
              (90, 585, 70, LAVA2), (1372, 318, 60, LAVA2), (184, 300, 120, LAVA2), (240, 330, 60, LAVA3)]
    for x, y, r, c in lights:
        body += f'<g style="mix-blend-mode:screen">{glow(x, y, r, c, .42)}</g>'
    rnd = random.Random(8)
    for i in range(46):   # sparks rising off the hot ash
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        r = rnd.uniform(1.6, 4.2)
        body += glow(x, y, r * 6, LAVA2, .5) + f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{LAVA3}"/>'

LIT = ({(0, 1): 4, (1, 1): 8, (1, 2): 16, (2, 0): 2, (2, 1): 12, (2, 2): 6, (2, 3): 32, (3, 2): 9, (3, 3): 3, (1, 3): 5, (4, 2): 2, (3, 4): 7, (0, 4): 2, (4, 4): 3}
       if night else {(2, 1): 3, (2, 2): 2, (2, 3): 5, (3, 2): 2})


def ember(cx, cy, n):
    """A lit cell: the dish holds a live coal and its ring glows."""
    hot = min(1, n / 16)
    e = glow(cx, cy, 70 + 16 * hot, LAVA1, .85) + glow(cx, cy, 40 + 8 * hot, LAVA3, .55 + .3 * hot)
    e += f'<circle cx="{cx}" cy="{cy}" r="44" fill="none" stroke="{LAVA1}" stroke-width="9" opacity=".35" filter="url(#soft4)"/>'
    e += f'<circle cx="{cx}" cy="{cy}" r="44" fill="none" stroke="{mix(LAVA2, LAVA3, hot)}" stroke-width="3.5" opacity=".9"/>'
    return e


def tag(cx, cy, n):
    return title(f"x{n}", cx + 24, cy + 42, 30, top="#FFFFFF", mid=LAVA3, bot=LAVA2, edge="#8A2A10", bounce=0, tilt=0, shadow_op=.6)


for (r_, c_), n in LIT.items():
    body += ember(bx + c_ * cell + cell / 2, by + r_ * cell + cell / 2, n)
grid = [["L5", "L2", "H4", "L3", "S", "L4"], ["L2", "L1", "L1", "H3", "L5", "H2"], ["H3", "L1", "L1", "L1", "L2", "L3"],
        ["L3", "H1", "L1", "L5", "W", "L4"], ["L4", "S", "L2", "H2", "L3", "P"]]
BIG = {"H1": 1.16, "H2": 1.2, "H3": 1.14, "H4": 1.14, "S": 1.14, "P": 1.2, "W": 1.14}
for r_, row in enumerate(grid):
    for c_, k in enumerate(row):
        sv = svg(symbols.SYMBOLS[k](), grain=True)
        sz = cell * 1.04 * BIG.get(k, 1)
        body += nest(sv, bx + c_ * cell + cell / 2 - sz / 2, by + r_ * cell + cell / 2 - sz / 2, sz, sz, 512, 512)
for (r_, c_), n in LIT.items():
    body += tag(bx + c_ * cell + cell / 2, by + r_ * cell + cell / 2, n)
body += P("logo", 1236, 150, .52)
if night:
    body += title("REBIRTH SPINS", 1236, 300, 34, top="#FFFFFF", mid=LAVA3, bot=LAVA2, edge="#8A2A10", bounce=.04, tilt=2)
    body += title("7 OF 10", 1236, 344, 28, top="#FFFFFF", mid=TEAL2, bot=TEAL1, edge=TEAL0, bounce=0, tilt=0)
open(sys.argv[1], "w").write(svg(body, W, H, grain=False))
