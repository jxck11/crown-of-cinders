"""The twelve reel symbols of the Coyote Canyon theme, each on a 512 box.
Low symbols are enamel tokens, each its own colour and outline. High symbols are objects on a colour-coded tile.
The four premium ones (coyote, dynamite, wild sign, golden eagle) are built from parts so that premium.py can layer them."""
import math, os, sys
from lib import *

C = 256
SYMS = {}


def sym(fn):
    SYMS[fn.__name__] = fn
    return fn


def wrap(body, defs=""):
    return svg(f'<g filter="url(#shadow)">{body}</g>', defs=defs)


# ---- low symbols: enamel tokens ------------------------------------------------------------------
def scallop(n, depth=.07, rot=-90):
    def f(r):
        return smooth([pol(C, C, r * (1.04 if i % 2 == 0 else 1.04 - depth * 2), rot + i * 180 / n) for i in range(n * 2)], k=.9)
    return f


def polyshape(n, rot=-90, round_=.8, spread=10):
    def f(r):
        pts = []
        for i in range(n):
            a = rot + i * 360 / n
            pts += [pol(C, C, r * 1.07, a - spread), pol(C, C, r * 1.07, a + spread)]
        return smooth(pts, k=round_)
    return f


def token(shape, col, dark, light, motif):
    b = ol(shape(198), dark, SW + 1)
    b += cel(shape(166), col, mix(col, dark, .55), light, SW - 3, dx=-12, dy=-12)
    # stitches round the rim
    b += f'<path d="{shape(182)}" fill="none" stroke="{light}" stroke-width="5" stroke-dasharray="3 19" stroke-linecap="round" opacity=".85"/>'
    return b + motif


def L1():   # bull skull, terracotta
    m = ""
    for sx in (-1, 1):
        m += cel(f"M{C + sx * 62},212 C{C + sx * 112},222 {C + sx * 160},196 {C + sx * 172},128 C{C + sx * 196},186 {C + sx * 164},250 {C + sx * 70},244 Z",
                 CREAM, CREAM_D, None, SW - 1, dx=-6 * sx, dy=-8)
    skull = smooth(mirror([(C, 180), (C + 60, 186), (C + 86, 224), (C + 64, 268), (C + 46, 306), (C + 36, 352), (C + 18, 382)]) + [], k=.8)
    m += cel(skull, CREAM, CREAM_D, None, SW - 1, dx=-10, dy=-8)
    for sx in (-1, 1):
        m += f'<ellipse cx="{C + sx * 38}" cy="240" rx="19" ry="24" fill="{INK}" transform="rotate({sx * 14} {C + sx * 38} 240)"/>'
        m += f'<path d="M{C + sx * 5},340 q{sx * 12},10 {sx * 4},28 Z" fill="{INK}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
    m += line(f"M{C},196 v34", 4, CREAM_D)
    return token(lambda r: circle_d(C, C, r * 1.03), CLAY, CLAY_D, CLAY_L, m)


def L2():   # horseshoe, blue
    R, r, cy = 104, 60, 236
    d = (f"M{C - R},{cy} A{R},{R} 0 1 1 {C + R},{cy} L{C + R - 10},{cy + 138} L{C + r - 4},{cy + 138} L{C + r},{cy} "
         f"A{r},{r} 0 1 0 {C - r},{cy} L{C - r + 4},{cy + 138} L{C - R + 10},{cy + 138} Z")
    m = cel(d, STEEL_L, STEEL, None, SW, dx=-10, dy=-10)
    for a in (-180, -135, -90, -45, 0):
        x, y = pol(C, cy, 82, a)
        m += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{INK}"/>'
    for sx in (-1, 1):
        m += f'<circle cx="{C + sx * 79}" cy="{cy + 62}" r="8" fill="{INK}"/><circle cx="{C + sx * 77}" cy="{cy + 112}" r="8" fill="{INK}"/>'
    return token(polyshape(6, -90, .8, 9), BLUE, BLUE_D, BLUE_L, m)


def L3():   # saguaro, green
    paths = [(f"M{C},392 V168", 62), (f"M{C},312 H{C - 84} V236", 44), (f"M{C},276 H{C + 84} V196", 44)]
    m = "".join(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + SW * 2 - 2}" stroke-linecap="round" stroke-linejoin="round"/>' for d, w in paths)
    m += "".join(f'<path d="{d}" fill="none" stroke="{GREEN_D}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>' for d, w in paths)
    m += "".join(f'<path d="{d}" fill="none" stroke="{GREEN_L}" stroke-width="{w - 16}" stroke-linecap="round" stroke-linejoin="round" transform="translate(-6,-4)"/>' for d, w in paths)
    for x, y0, y1 in ((C - 4, 180, 380), (C - 90, 244, 300), (C + 78, 204, 262)):
        m += line(f"M{x},{y0} V{y1}", 4, GREEN_D, .9)
    # the flower on top
    for a in (-150, -90, -30):
        x, y = pol(C, 140, 20, a)
        m += circ(x, y, 15, "#FF8FB0", 5)
    m += circ(C, 142, 11, GOLD, 5)
    return token(scallop(8, .05), GREEN, GREEN_D, GREEN_L, m)


def L4():   # spade, purple
    d = (f"M{C},138 C{C + 34},196 {C + 126},232 {C + 126},306 C{C + 126},360 {C + 52},380 {C + 16},336 L{C + 40},400 H{C - 40} L{C - 16},336 "
         f"C{C - 52},380 {C - 126},360 {C - 126},306 C{C - 126},232 {C - 34},196 {C},138 Z")
    m = cel(d, CREAM, CREAM_D, None, SW, dx=-12, dy=-10) + shine(C - 56, 268, 46, 15, -52)
    return token(polyshape(4, -90, .75, 20), PURPLE, PURPLE_D, PURPLE_L, m)


def L5():   # wagon wheel, teal
    m = circ(C, C, 128, WOOD, SW) + f'<path d="{circle_d(C, C, 124)}" fill="none" stroke="{WOOD_L}" stroke-width="7" stroke-dasharray="120 80" opacity=".9" transform="rotate(-150 {C} {C})"/>'
    m += circ(C, C, 96, TEAL, SW - 2)
    for i in range(8):
        x, y = pol(C, C, 100, i * 45 + 22.5)
        m += line(f"M{C},{C} L{x:.1f},{y:.1f}", 26) + line(f"M{C},{C} L{x:.1f},{y:.1f}", 12, WOOD_L)
    m += circ(C, C, 34, WOOD, SW - 1) + circ(C, C, 13, GOLD, 5)
    for i in range(8):
        x, y = pol(C, C, 112, i * 45)
        m += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{INK}"/>'
    return token(lambda r: circle_d(C, C, r * 1.03), TEAL, TEAL_D, TEAL_L, m)


for f in (L1, L2, L3, L4, L5):
    sym(f)


# ---- high symbols: an object on its own coloured tile --------------------------------------------
def tile(col, dark, light):
    b = ol(rrect_d(40, 44, 432, 432, 76), dark, SW + 1)
    burst = rays(C, C + 20, 0, 420, 14, light, .32)
    b += cel(rrect_d(62, 62, 388, 388, 56), col, mix(col, dark, .5), None, SW - 3, dx=-12, dy=-14, inside=burst)
    for x, y in ((86, 86), (426, 86), (86, 426), (426, 426)):
        b += f'<circle cx="{x}" cy="{y}" r="8" fill="{light}" stroke="{INK}" stroke-width="4"/>'
    return b


@sym
def H4():   # money bag on green
    b = tile(GREEN, GREEN_D, GREEN_L)
    for x, y, r in ((136, 412, 34), (384, 418, 30), (336, 430, 26)):
        b += circ(x, y, r, GOLD, SW - 2) + f'<circle cx="{x}" cy="{y}" r="{r * .58:.1f}" fill="none" stroke="{GOLD_D}" stroke-width="5"/>' + shine(x - r * .3, y - r * .4, r * .6, 6, -35)
    b += cel(poly_d([(C - 30, 176), (C - 86, 100), (C - 34, 122), (C, 92), (C + 34, 122), (C + 86, 100), (C + 30, 176)]), SAND, SAND_D, None, SW, dx=-10, dy=-8)
    sack = smooth([(C - 34, 172), (C + 34, 172), (C + 124, 252), (C + 148, 346), (C + 100, 420), (C, 436), (C - 100, 420), (C - 148, 346), (C - 124, 252)], k=.9)
    b += cel(sack, SAND, SAND_D, SAND_L, SW + 1, dx=-22, dy=-18)
    b += rope([(C - 52, 180), (C, 190), (C + 52, 180)], 13, CLAY, CLAY_D)
    b += ol(f"M{C + 34},186 q34,22 26,64 q-22,-14 -40,-54 Z", CLAY, SW - 2)
    b += text("$", C - 4, 392, 176, GREEN_D, 0) + text("$", C - 8, 388, 176, GREEN, 0)
    b += shine(C - 92, 268, 60, 17, -58, WHITE, .75)
    return b


@sym
def H3():   # boot and spur on blue
    b = tile(BLUE, BLUE_D, BLUE_L)
    # the spur behind the heel
    b += line("M204,356 C150,350 128,372 112,392", SW + 10) + line("M204,356 C150,350 128,372 112,392", 10, STEEL_L)
    b += ol(star_d(100, 404, 44, 8, .5, 10), GOLD, SW - 2) + f'<circle cx="100" cy="404" r="9" fill="{INK}"/>'
    boot = ("M196,92 C230,76 300,76 338,96 L326,262 C350,300 430,316 452,372 C458,398 444,410 420,410 L262,410 L262,438 L186,438 "
            "L180,336 C174,252 206,172 196,92 Z")
    inside = flat("M170,398 H470 V450 H170 Z", WOOD_D)
    inside += flat("M190,84 H345 L342,150 C300,166 240,166 198,150 Z", CREAM)
    inside += line("M198,150 C240,166 300,166 342,150", 5, INK_S)
    inside += line("M322,270 C300,300 250,300 214,286", 5, CLAY_D) + line("M330,292 C370,316 410,330 436,366", 5, CLAY_D, .9)
    b += cel(boot, CLAY, CLAY_D, CLAY_L, SW + 1, dx=-18, dy=-10, inside=inside)
    b += line("M182,398 H452", SW - 2)
    b += badge(264, 224, 46, GOLD, GOLD_D, GOLD_L, SW - 3, balls=False)
    for sx in (0, 1):   # pull straps
        x = 214 + sx * 104
        b += ol(f"M{x - 13},100 v-34 q13,-16 26,0 v34 Z", CREAM_D, SW - 2)
    b += shine(398, 352, 40, 12, 28, WHITE, .7)
    return b


@sym
def H2():   # strongbox of gold on purple
    b = tile(PURPLE, PURPLE_D, PURPLE_L)
    # the lid, thrown back
    b += cel(f"M112,262 L132,140 Q{C},96 380,140 L400,262 Z", WOOD_D, "#4A2414", None, SW, dx=0, dy=-12)
    for x in (176, 336):
        b += ol(f"M{x - 15},262 L{x - 9 if x < C else x - 19},128 h28 L{x + 15},262 Z", STEEL, SW - 3)
    # the heap of coins
    for x, y, r in ((170, 238, 34), (236, 214, 36), (306, 222, 34), (352, 244, 30), (204, 256, 32), (276, 252, 36), (330, 262, 28)):
        b += circ(x, y, r, GOLD, SW - 3) + f'<circle cx="{x}" cy="{y}" r="{r * .56:.1f}" fill="none" stroke="{GOLD_D}" stroke-width="5"/>' + shine(x - r * .3, y - r * .42, r * .6, 6, -35)
    # the box
    box = rrect_d(96, 262, 320, 166, 16)
    ins = "".join(line(f"M96,{y} H416", 4, WOOD_D, .85) for y in (318, 374))
    b += cel(box, WOOD, WOOD_D, WOOD_L, SW + 1, dx=0, dy=-22, inside=ins)
    for x in (176, 336):
        b += cel(rrect_d(x - 17, 258, 34, 174, 4), STEEL, STEEL_D, STEEL_L, SW - 3, dx=-7, dy=0)
        for y in (284, 404):
            b += f'<circle cx="{x}" cy="{y}" r="5" fill="{INK}"/>'
    b += cel(rrect_d(C - 30, 280, 60, 72, 12), GOLD, GOLD_D, GOLD_L, SW - 2, dx=-6, dy=-6)
    b += f'<circle cx="{C}" cy="308" r="9" fill="{INK}"/><path d="M{C - 5},310 h10 l4,24 h-18 Z" fill="{INK}"/>'
    b += glint(232, 184, 30) + glint(338, 196, 20)
    return b


# ---- H1: the coyote, in parts -------------------------------------------------------------------
MASK_S, MASK_DY = .84, 52            # the face is drawn large for the side figure and set into the symbol box at this scale
MOUTH_IN = "#5A1420"


def head_parts():
    """The coyote's face on a 512 box: sandy fur, cream muzzle, half-closed sly eyes, a hat pulled low.
    Parts: head, jaw, mouth, eyes, eye_flare, crown (the hat)."""
    p = {}
    h = ""
    for sx in (-1, 1):   # ears, pink inside, a nick out of one
        ear = smooth([(C + sx * 92, 214), (C + sx * 150, 130), (C + sx * 224, 70), (C + sx * 216, 170), (C + sx * 176, 250)], k=.7)
        h += cel(ear, FUR, FUR_D, None, SW + 1, dx=-10, dy=-8)
        h += flat(smooth([(C + sx * 128, 206), (C + sx * 166, 150), (C + sx * 204, 108), (C + sx * 198, 168), (C + sx * 170, 220)], k=.7), CLAY_L)
    face = smooth(mirror([(C, 158), (C + 88, 164), (C + 148, 214), (C + 160, 276), (C + 214, 322), (C + 160, 344), (C + 178, 392),
                          (C + 112, 392), (C + 66, 432), (C, 448)]), k=.62)
    mask = smooth(mirror([(C, 286), (C + 34, 300), (C + 70, 336), (C + 150, 318), (C + 230, 330), (C + 190, 420), (C + 70, 470), (C, 480)]), k=.7)
    ins = flat(mask, CREAM)
    ins += flat(f"M{C - 22},160 Q{C},210 {C + 22},160 Z", FUR_D, .55)      # a darker blaze under the hat
    for sx in (-1, 1):      # cheek fur ticks
        ins += line(f"M{C + sx * 150},300 l{sx * 26},10", 5, FUR_D) + line(f"M{C + sx * 142},366 l{sx * 22},12", 5, CREAM_D)
    h += cel(face, FUR, FUR_D, FUR_L, SW + 1, dx=-20, dy=-14, inside=ins)
    # eye sockets: the heavy upper lid is what gives him the look
    for sx in (-1, 1):
        ex = C + sx * 66
        h += f'<ellipse cx="{ex}" cy="268" rx="42" ry="46" fill="{CREAM_D}" stroke="{INK}" stroke-width="{SW - 1}" transform="rotate({sx * -8} {ex} 268)"/>'
    # the nose and the line down to the lip
    h += line(f"M{C},372 V400", 6)
    h += ol(f"M{C - 34},334 Q{C},318 {C + 34},334 Q{C + 30},368 {C},378 Q{C - 30},368 {C - 34},334 Z", INK, 4)
    h += shine(C - 8, 338, 22, 8, -10, WHITE, .75)
    for sx in (-1, 1):      # whisker dots
        for k, (dx, dy) in enumerate(((46, 384), (70, 372), (62, 400))):
            h += f'<circle cx="{C + sx * dx}" cy="{dy}" r="4" fill="{FUR_D}"/>'
    for sx in (-1, 1):      # brows: low and level, the sly look
        h += ol(f"M{C + sx * 20},236 Q{C + sx * 70},196 {C + sx * 130},212 Q{C + sx * 76},218 {C + sx * 28},252 Z", FUR_D, 5)
    p["head"] = h
    # the chin: its top edge is the mouth line, a smirk hooked up on one side
    p["jaw"] = (f'<path d="M{C - 66},398 Q{C - 34},420 {C},400 Q{C + 36},420 {C + 78},384 Q{C + 70},438 {C + 30},456 Q{C},468 {C - 30},456 Q{C - 58},438 {C - 66},398 Z" '
                f'fill="{CREAM}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
                f'<path d="M{C + 78},384 q10,-6 12,-18" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
    m = flat(f"M{C - 60},402 Q{C},388 {C + 72},392 L{C + 50},452 Q{C},470 {C - 44},452 Z", MOUTH_IN)
    m += f'<ellipse cx="{C + 4}" cy="452" rx="30" ry="16" fill="{RED_L}"/>'
    for x, col in ((-44, CREAM), (-20, CREAM), (22, CREAM), (48, GOLD)):
        m += f'<path d="M{C + x - 9},398 l9,22 l9,-22 Z" fill="{col}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
    p["mouth"] = m
    e = f = b = ""
    for sx in (-1, 1):
        ex = C + sx * 66
        i = uid("e")
        eye = f'<ellipse cx="{ex}" cy="268" rx="38" ry="42" transform="rotate({sx * -8} {ex} 268)"'
        e += f'<clipPath id="{i}">{eye}/></clipPath><g clip-path="url(#{i})">{eye} fill="{GOLD_L}"/>'
        e += f'<ellipse cx="{ex - sx * 8}" cy="278" rx="15" ry="21" fill="{INK}"/><circle cx="{ex - sx * 8 - 6}" cy="268" r="6" fill="{WHITE}"/>'
        # the lid, lower on the outside
        e += f'<path d="M{ex - 60},{258 + sx * 8} L{ex + 60},{258 - sx * 8} V200 H{ex - 60} Z" fill="{FUR_D}"/>'
        e += f'<path d="M{ex - 60},{258 + sx * 8} L{ex + 60},{258 - sx * 8}" stroke="{INK}" stroke-width="7"/></g>'
        f += f'<ellipse cx="{ex}" cy="272" rx="80" ry="54" fill="url(#hot)"/><ellipse cx="{ex}" cy="278" rx="34" ry="24" fill="#fff"/>'
    p["eyes"] = e
    p["eye_flare"] = f
    # the hat: brim swept up at the sides, a dented crown, a red band with the badge
    brim = (f"M{C - 232},150 C{C - 190},206 {C - 90},176 {C},180 C{C + 90},176 {C + 190},206 {C + 232},150 C{C + 196},112 {C + 150},124 {C + 112},136 "
            f"L{C - 112},136 C{C - 150},124 {C - 196},112 {C - 232},150 Z")
    crown = (f"M{C - 114},150 C{C - 126},66 {C - 86},10 {C - 34},34 Q{C},50 {C + 34},34 C{C + 86},10 {C + 126},66 {C + 114},150 Z")
    hat = ""
    hat += cel(crown, WOOD, WOOD_D, WOOD_L, SW + 1, dx=-16, dy=-12,
               inside=flat(f"M{C - 130},108 Q{C},128 {C + 130},108 V152 H{C - 130} Z", RED) + line(f"M{C - 130},108 Q{C},128 {C + 130},108", 5) + line(f"M{C},48 V84", 6, WOOD_D))
    hat += cel(brim, WOOD, WOOD_D, WOOD_L, SW + 1, dx=-10, dy=-12)
    hat += badge(C, 134, 34, GOLD, GOLD_D, GOLD_L, SW - 4, balls=False)
    p["crown"] = hat
    return p


def mask_parts():
    """The coyote symbol: the same face as the outlaw beside the board, set into the symbol box. Returns (defs, parts)."""
    t = f'translate({C * (1 - MASK_S):.1f},{MASK_DY}) scale({MASK_S})'
    return "", {k: f'<g transform="{t}">{v}</g>' for k, v in head_parts().items()}


H1_TILE = lambda: tile(RED, RED_D, RED_L)


@sym
def H1():
    _, p = mask_parts()
    return f'{H1_TILE()}{p["head"]}{p["jaw"]}{p["eyes"]}{p["crown"]}'


# ---- S: the dynamite (scatter) -------------------------------------------------------------------
S_T = f'translate({C},{C}) scale(.92) translate({-C},{-C + 8})'
FUSE_TIP = (C + 66, 70)


def dynamite_parts():
    p = {}
    p["halo"] = f'<circle cx="{C}" cy="{C}" r="250" fill="url(#haloGold)"/>' + rays(C, C, 150, 248, 16, GOLD_L, .6, 208)
    b = ""
    for rot, dx in ((-13, -70), (13, 70), (0, 0)):
        st = cel(rrect_d(C - 44 + dx, 132, 88, 300, 14), RED, RED_D, RED_L, SW, dx=-14, dy=0,
                 inside=flat(f"M{C - 60 + dx},120 h120 v34 h-120 Z", CREAM) + line(f"M{C - 60 + dx},154 h120", 5, INK_S))
        b += f'<g transform="rotate({rot} {C + dx * .4:.1f} 440)">{st}</g>'
    # the straps
    for y, hgt in ((214, 46), (336, 46)):
        b += cel(f"M{C - 150},{y + 10} Q{C},{y - 12} {C + 150},{y + 10} L{C + 146},{y + hgt + 10} Q{C},{y + hgt - 12} {C - 146},{y + hgt + 10} Z",
                 SAND, SAND_D, SAND_L, SW - 1, dx=0, dy=-10)
    b += cel(rrect_d(C - 28, 204, 56, 56, 8), GOLD, GOLD_D, GOLD_L, SW - 3, dx=-5, dy=-5) + f'<rect x="{C - 12}" y="220" width="24" height="24" rx="3" fill="{SAND_D}" stroke="{INK}" stroke-width="4"/>'
    # the fuse and its spark
    fuse = f"M{C},134 C{C - 6},96 {C + 30},100 {FUSE_TIP[0] - 14},{FUSE_TIP[1] + 10}"
    b += line(fuse, SW + 8) + line(fuse, 8, CREAM_D) + f'<path d="{fuse}" fill="none" stroke="{WOOD}" stroke-width="8" stroke-dasharray="5 9"/>'
    b += spark(FUSE_TIP[0], FUSE_TIP[1], 46, 8, GOLD, WHITE, SW - 2, 12)
    p["bell"] = b
    p["hot"] = (f'<circle cx="{FUSE_TIP[0]}" cy="{FUSE_TIP[1]}" r="120" fill="url(#hot)"/>' + glint(FUSE_TIP[0], FUSE_TIP[1], 96)
                + f'<circle cx="{C}" cy="290" r="190" fill="url(#hot)" opacity=".55"/>')
    return p


@sym
def S():
    p = dynamite_parts()
    return f'<g transform="{S_T}">{p["halo"]}{p["bell"]}</g>'


# ---- W: the wild sign ----------------------------------------------------------------------------
W_T = f'translate({C},{C}) scale(.95) translate({-C},{-C})'


def wild_parts():
    p = {}
    p["halo"] = f'<circle cx="{C}" cy="{C}" r="250" fill="url(#haloGold)"/>'
    b = ""
    for sx in (-1, 1):   # the ropes it hangs from
        b += rope([(C + sx * 120, 30), (C + sx * 126, 80), (C + sx * 120, 124)], 11)
    b += f'<g transform="rotate(-2 {C} 160)">{plank(C - 190, 106, 380, 104, seed=3)}</g>'
    b += f'<g transform="rotate(1.5 {C} 366)">{plank(C - 180, 318, 360, 104, seed=8)}</g>'
    b += plank(C - 204, 206, 408, 116, WOOD_L, WOOD, "#DDA36A", seed=5)
    for sx in (-1, 1):
        b += badge(C + sx * 132, 156, 34, GOLD, GOLD_D, GOLD_L, SW - 4)
        b += badge(C + sx * 120, 372, 28, GOLD, GOLD_D, GOLD_L, SW - 4)
    b += cel(star_d(C, 152, 26, 4, .4, 0), CREAM, CREAM_D, None, 5, dx=-3, dy=-3) + cel(star_d(C, 372, 22, 4, .4, 0), CREAM, CREAM_D, None, 5, dx=-3, dy=-3)
    p["plate"] = b
    # the banner
    ban = ""
    for sx in (-1, 1):
        ban += ol(poly_d([(C + sx * 190, 228), (C + sx * 252, 216), (C + sx * 232, 268), (C + sx * 252, 320), (C + sx * 190, 320)]), RED_D, SW)
    ban += cel(f"M{C - 222},212 Q{C},192 {C + 222},212 L{C + 222},326 Q{C},306 {C - 222},326 Z", RED, RED_D, RED_L, SW + 1, dx=0, dy=-16)
    p["text"] = ban + text("WILD", C, 306, 112, GOLD, 16, ls=3, drop=INK) + text("WILD", C, 301, 112, GOLD_L, 0, ls=3) + \
        f'<clipPath id="wtx"><rect x="0" y="262" width="512" height="80"/></clipPath><g clip-path="url(#wtx)">{text("WILD", C, 306, 112, GOLD, 0, ls=3)}</g>'
    p["hot"] = f'<ellipse cx="{C}" cy="268" rx="250" ry="120" fill="url(#hot)" opacity=".8"/>' + text("WILD", C, 306, 112, WHITE, 0, ls=3)
    return "", p


@sym
def W():
    _, p = wild_parts()
    return f'<g transform="{W_T}">{p["halo"]}{p["plate"]}{p["text"]}</g>'


# ---- P: the golden eagle -------------------------------------------------------------------------
P_T = f'translate({C},{C}) scale(.93) translate({-C},{-C + 10})'
WING_ROOT = 56, 232


def eagle_parts():
    """Front view, wings thrown up. Parts: tail, wingL / wingR, body (with the head)."""
    p = {}
    t = ""
    for a, ln in ((-42, 104), (-21, 122), (0, 130), (21, 122), (42, 104)):
        fe = cel(f"M{C - 24},372 Q{C - 30},{372 + ln * .7} {C},{372 + ln} Q{C + 30},{372 + ln * .7} {C + 24},372 Z", CREAM, CREAM_D, None, SW - 1, dx=-7, dy=0,
                 inside=flat(f"M{C - 40},{372 + ln * .68} h80 v80 h-80 Z", WOOD))
        t += f'<g transform="rotate({a} {C} 360)">{fe}</g>'
    p["tail"] = t
    for sx, name in ((-1, "wingL"), (1, "wingR")):
        X = lambda v: C + sx * v
        pts = [(X(40), 214), (X(104), 118), (X(184), 62), (X(252), 40), (X(232), 96), (X(256), 116), (X(226), 152), (X(248), 180), (X(210), 208),
               (X(226), 240), (X(176), 256), (X(182), 292), (X(120), 290), (X(64), 318), (X(34), 270)]
        ins = flat(poly_d([(X(40), 214), (X(104), 118), (X(184), 62), (X(252), 40), (X(196), 110), (X(130), 168), (X(70), 250), (X(34), 270)]), GOLD_L)
        for x0, y0, x1, y1 in ((176, 124, 214, 196), (136, 164, 170, 244), (98, 206, 124, 278)):
            ins += line(f"M{X(x0)},{y0} L{X(x1)},{y1}", 5, GOLD_D)
        p[name] = cel(poly_d(pts), GOLD, GOLD_D, None, SW + 1, dx=-8, dy=-14, inside=ins)
    b = ""
    for sx in (-1, 1):   # feet
        b += ol(f"M{C + sx * 30},392 l{sx * -16},40 l{sx * 16},-10 l{sx * 4},18 l{sx * 14},-16 l{sx * 16},8 l{sx * -12},-42 Z", CLAY_L, SW - 2)
    body = smooth([(C, 196), (C + 74, 232), (C + 84, 322), (C + 50, 392), (C, 410), (C - 50, 392), (C - 84, 322), (C - 74, 232)], k=.9)
    ins = ""
    for r in range(4):
        for i in range(-2, 3):
            x, y = C + i * 40 + (20 if r % 2 else 0), 286 + r * 30
            ins += f'<path d="M{x - 18},{y} q18,24 36,0" fill="none" stroke="{WOOD_D}" stroke-width="5" stroke-linecap="round"/>'
    b += cel(body, WOOD, WOOD_D, WOOD_L, SW + 1, dx=-16, dy=-10, inside=ins)
    # the head: white, a heavy brow, a hooked beak
    head = smooth([(C, 96), (C + 66, 120), (C + 80, 190), (C + 56, 250), (C, 232), (C - 56, 250), (C - 80, 190), (C - 66, 120)], k=.85)
    b += cel(head, CREAM, CREAM_D, None, SW + 1, dx=-14, dy=-10)
    for sx in (-1, 1):
        b += f'<circle cx="{C + sx * 38}" cy="170" r="17" fill="{GOLD}" stroke="{INK}" stroke-width="6"/><circle cx="{C + sx * 36}" cy="172" r="7" fill="{INK}"/>'
        b += ol(f"M{C + sx * 8},156 L{C + sx * 76},128 L{C + sx * 66},162 Q{C + sx * 36},150 {C + sx * 10},170 Z", CREAM_D, 6)
    b += cel(f"M{C - 26},176 Q{C},160 {C + 26},176 Q{C + 24},224 {C},262 Q{C - 24},224 {C - 26},176 Z", GOLD, GOLD_D, GOLD_L, SW - 1, dx=-8, dy=-6)
    p["body"] = b
    return p


@sym
def P_():
    p = eagle_parts()
    return (f'<g transform="{P_T}"><circle cx="{C}" cy="250" r="250" fill="url(#haloSky)"/>{rays(C, 250, 120, 250, 14, WHITE, .4, 214)}'
            f'{p["tail"]}{p["wingL"]}{p["wingR"]}{p["body"]}</g>')


SYMS["P"] = SYMS.pop("P_")

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "build/svg"
    os.makedirs(out, exist_ok=True)
    for name, fn in SYMS.items():
        open(os.path.join(out, f"{name}.svg"), "w").write(wrap(fn()))
    print("symbols written", len(SYMS))
