"""Effect sprites, small interface pieces and the loading art of the cinder garden style.
usage: python3 fx.py <out dir>"""
import math, os, sys, random
from lib import *
from kingparts import flame, puff
import scene, symbols
from lettering import title

OUT = {}


def add(name, body, w, h=None, grain=True, defs=""):
    OUT[name] = svg(body, w, h or w, grain=grain, defs=defs)


# soft white shapes the game tints
add("g_glow", f'<defs>{rad("a", [(0, "#FFFFFF", 1), (.35, "#FFFFFF", .55), (.7, "#FFFFFF", .16), (1, "#FFFFFF", 0)])}</defs><circle cx="128" cy="128" r="128" fill="url(#a)"/>', 256, grain=False)
add("g_dot", f'<defs>{rad("a", [(0, "#FFFFFF", 1), (.4, "#FFFFFF", .9), (1, "#FFFFFF", 0)])}</defs><circle cx="32" cy="32" r="32" fill="url(#a)"/>', 64, grain=False)
add("g_ring", '<circle cx="128" cy="128" r="112" fill="none" stroke="#FFFFFF" stroke-width="7"/>'
              '<circle cx="128" cy="128" r="112" fill="none" stroke="#FFFFFF" stroke-width="18" opacity=".35" filter="url(#soft4)"/>', 256, grain=False)
add("g_ringsoft", '<circle cx="128" cy="128" r="96" fill="none" stroke="#FFFFFF" stroke-width="30" opacity=".8" filter="url(#soft)"/>', 256, grain=False)
add("g_shadow", f'<defs>{rad("a", [(0, DEEP, .6), (.6, DEEP, .33), (1, DEEP, 0)])}</defs><ellipse cx="128" cy="64" rx="128" ry="64" fill="url(#a)"/>', 256, 128, grain=False)
add("g_streak", f'<defs>{lin("a", [(0, "#FFFFFF", 0), (.7, "#FFFFFF", .8), (1, "#FFFFFF", 1)], 0, 0, 1, 0)}</defs><path d="M0,32 Q150,8 252,24 Q262,32 252,40 Q150,56 0,32Z" fill="url(#a)"/>', 256, 64, grain=False)
add("g_spark", symbols.star(64, 64, 62), 128, grain=False)
add("g_white", '<rect width="16" height="16" fill="#FFFFFF"/>', 16, grain=False)

# a puff of ash, pale and round like the beard
for i in range(3):
    pts = puff(128, 132, 84, 7 + i, 10 + i, .22, 1.1, .86, i)
    body = paint(pts, "#B9AFCF", sw=7, light="#F2ECFA", dark="#6E6488", line="#4A4066", shade=.45, glow=.55, k=.6)
    add(f"g_puff_{i}", body, 256)

# six drawn flames, so fire can flicker by changing picture
for i in range(6):
    lean = (-18, 10, -6, 20, -12, 4)[i]
    w = (150, 138, 156, 142, 150, 146)[i]
    h = (270, 286, 258, 292, 276, 284)[i]
    add(f"g_flame_{i}", flame(100, 306, w, h, lean, 40 + i * 3), 200, 320)

# a live coal and a small spark of fire
coal = glow(96, 96, 96, LAVA1, .8)
coal += paint(blob_pts(96, 100, 46, 40, 9, .14, 3), "#C8401C", sw=7, light=LAVA2, dark="#5A1410", line="#4A1010")
for x, y, r in ((84, 90, 17), (110, 106, 12), (96, 116, 8)):
    coal += f'<path d="{blob(x, y, r, r * .8, 7, .2, int(x))}" fill="{LAVA3}"/>'
add("g_coal", coal, 192)
add("g_ember", glow(48, 48, 48, LAVA1, .9) + f'<circle cx="48" cy="48" r="13" fill="{LAVA3}"/><circle cx="48" cy="48" r="7" fill="#FFFFFF"/>', 96, grain=False)

# maple leaves that blow about
for i, col in enumerate((LEAF1, LEAF2, LEAF3)):
    add(f"g_leaf_{i}", scene.leaf_star(48, 48, 40, .3 + i, col), 96)


def maple(col, vein, size=160):
    """A whole maple leaf, for the leaves big enough to be looked at: five lobes, notches, a stem."""
    half = [(0, -1.0), (.12, -.62), (.31, -.73), (.27, -.38), (.63, -.57), (.56, -.33), (.98, -.2), (.73, .03),
            (.82, .16), (.4, .3), (.46, .52), (.07, .42)]
    pts = half + [(.05, .78)] + [(-.05, .78)] + [(-x, y) for x, y in reversed(half[1:])]
    c, r = size / 2, size * .44
    pts = [(c + x * r, c + y * r + size * .05) for x, y in pts]
    s = f'<path d="{smooth(pts, True, .12)}" fill="{col}" stroke="{line_of(col, .5)}" stroke-width="{size * .035:.1f}" stroke-linejoin="round"/>'
    tip = lambda x, y: (c + x * r * .8, c + y * r * .8 + size * .05)
    base = (c, c + .4 * r + size * .05)
    for x, y in ((0, -1.0), (.63, -.57), (-.63, -.57), (.98, -.2), (-.98, -.2)):
        tx, ty = tip(x, y)
        s += f'<path d="M{base[0]:.1f},{base[1]:.1f} L{tx:.1f},{ty:.1f}" stroke="{vein}" stroke-width="{size * .022:.1f}" stroke-linecap="round" opacity=".7"/>'
    return s


for i, (col, vein) in enumerate(((LEAF1, LEAF0), (LEAF2, LEAF1), (LEAF3, LEAF2))):
    add(f"g_maple_{i}", maple(col, vein), 160, grain=False)

# the lit dish: a ring of fire round a cell
lit = glow(128, 128, 128, LAVA1, .75)
lit += f'<circle cx="128" cy="128" r="92" fill="none" stroke="{LAVA1}" stroke-width="20" opacity=".5" filter="url(#soft4)"/>'
lit += f'<circle cx="128" cy="128" r="92" fill="none" stroke="{LAVA2}" stroke-width="8"/><circle cx="128" cy="128" r="92" fill="none" stroke="{LAVA3}" stroke-width="3"/>'
add("g_dish_lit", lit, 256, grain=False)
hot = glow(128, 128, 128, LAVA2, .9) + glow(128, 128, 80, LAVA3, .7)
hot += f'<circle cx="128" cy="128" r="92" fill="none" stroke="{LAVA2}" stroke-width="22" opacity=".6" filter="url(#soft4)"/>'
hot += f'<circle cx="128" cy="128" r="92" fill="none" stroke="{LAVA3}" stroke-width="9"/><circle cx="128" cy="128" r="92" fill="none" stroke="#FFFFFF" stroke-width="3.5"/>'
add("g_dish_hot", hot, 256, grain=False)


# a slab of basalt for the counters, with moss on one corner
def slab(w, h, seed=1):
    r = 34
    pts = []
    for (cx, cy, a0) in ((w - r - 10, r + 10, -90), (w - r - 10, h - r - 10, 0), (r + 10, h - r - 10, 90), (r + 10, r + 10, 180)):
        for t in range(0, 91, 30):
            a = math.radians(a0 + t)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    rnd = random.Random(seed)
    pts = [(x + rnd.uniform(-3, 3), y + rnd.uniform(-3, 3)) for x, y in pts]
    s = shadow(w / 2 + 6, h / 2 + 12, w * .5, h * .5, .5).replace("<!--S-->", "").replace("<!--/S-->", "")
    inner = f'<path d="{smooth(puff(34, 30, 46, 6, 3, .3))}" fill="{MOSS1}"/><path d="{smooth(puff(26, 22, 22, 5, 4, .3))}" fill="{MOSS2}"/>'
    inner += f'<path d="{smooth(puff(w - 30, h - 22, 34, 6, 5, .3))}" fill="{MOSS0}"/>'
    s += paint(pts, STONE0, sw=7, light=STONE1, dark=DEEP, k=.3, inner=inner, shade=.5, glow=.3)
    inset = [(x * .94 + w * .03, y * .9 + h * .05) for x, y in pts]
    s += f'<path d="{smooth(inset, True, .3)}" fill="none" stroke="{STONE2}" stroke-width="3" opacity=".5"/>'
    return s


add("g_slab", slab(460, 280), 460, 280)
add("g_slab_wide", slab(620, 200, 2), 620, 200)

# buttons for the bet menu, and the four cards on it
def button(col, hi, lo):
    pts = [(24, 20), (456, 16), (468, 70), (458, 122), (22, 124), (12, 70)]
    return paint(pts, col, sw=8, light=hi, dark=lo, k=.3) + f'<path d="M40,34 Q240,22 440,32" fill="none" stroke="#FFFFFF" stroke-width="6" opacity=".4" stroke-linecap="round"/>'


add("btn_gold", button(GOLD2, GOLD3, GOLD0), 480, 140)
add("btn_dark", button(STONE1, STONE2, STONE0), 480, 140)


def card(sym, lit=0, sym2=None):
    s = slab(420, 560, 7)
    s += f'<rect x="40" y="46" width="340" height="340" rx="60" fill="{ASH0}" opacity=".7"/>'
    if lit:
        for x, y in ((130, 130), (290, 130), (130, 300), (290, 300), (210, 216))[:lit]:
            s += glow(x, y, 86, LAVA1, .8) + f'<circle cx="{x}" cy="{y}" r="52" fill="none" stroke="{LAVA2}" stroke-width="5"/>'
    body = symbols.SYMBOLS[sym]().replace("<!--S-->", "").replace("<!--/S-->", "")
    s += f'<g transform="translate(50 56) scale(.625)">{body}</g>'
    if sym2:
        b2 = symbols.SYMBOLS[sym2]().replace("<!--S-->", "").replace("<!--/S-->", "")
        s += f'<g transform="translate(220 220) scale(.34)">{b2}</g>'
    return s


add("buy_ember", card("L1", 5), 420, 560)
add("buy_freespins", card("S"), 420, 560)
add("buy_inferno", card("S", 4, "W"), 420, 560)
add("buy_phoenix", card("P", 4), 420, 560)

# loading bar: a channel in stone that fills with lava
track = paint([(20, 30), (880, 26), (890, 60), (880, 94), (20, 92), (10, 60)], STONE0, sw=8, light=STONE1, dark=DEEP, k=.3, shade=.6)
track += f'<rect x="40" y="42" width="820" height="36" rx="18" fill="{DEEP}" opacity=".8"/>'
add("load_track", track, 900, 120)
fill = f'<defs>{lin("lf", [(0, LAVA3), (.5, LAVA2), (1, LAVA1)])}</defs><rect x="44" y="45" width="812" height="30" rx="15" fill="url(#lf)"/>'
fill += f'<rect x="56" y="50" width="788" height="7" rx="3.5" fill="#FFFFFF" opacity=".5"/>'
add("load_fill", fill, 900, 120, grain=False)

# the page icon
icon = f'<rect width="512" height="512" rx="110" fill="{ASH1}"/>' + glow(256, 256, 256, LAVA1, .5)
icon += symbols.SYMBOLS["S"]().replace("<!--S-->", "").replace("<!--/S-->", "")
add("icon", icon, 512)

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for n, s in OUT.items():
        open(os.path.join(out, n + ".svg"), "w").write(s)
    print("fx", len(OUT))
