"""The twelve reel symbols of the lantern festival theme, each on a 512 box.
The four premium ones (fox mask, bell, wild lantern, dragon) are built from parts so that premium.py can layer them."""
import math, os, sys
from lib import *

C = 256
SYMS = {}


def sym(fn):
    SYMS[fn.__name__] = fn
    return fn


def wrap(body, defs=""):
    """Shadow under the whole symbol and the paper grain on top."""
    return svg(f'<g filter="url(#shadow)"><g filter="url(#grain)">{body}</g></g>', defs=defs)


# ---- low symbols: festival crests, one colour and one outline each ---------------------------
def crest(shape, rim, field, light, motif):
    d = shape(196)
    di = shape(160)
    b = ol(d, rim, SW + 1)
    b += f'<path d="{di}" fill="{field}" stroke="{INK}" stroke-width="{SW - 2}" stroke-linejoin="round"/>'
    # one flat light shape across the top left, the way a printed disc is modelled
    b += f'<clipPath id="cf"><path d="{di}"/></clipPath><g clip-path="url(#cf)"><ellipse cx="170" cy="150" rx="170" ry="120" fill="{light}" opacity=".35" transform="rotate(-28 170 150)"/></g>'
    return b + motif


def round_shape(r):
    return f"M{C - r},{C} a{r},{r} 0 1 0 {2 * r},0 a{r},{r} 0 1 0 {-2 * r},0 Z"


def scallop(n, depth=.1, rot=-90):
    def f(r):
        pts = []
        for i in range(n * 2):
            pts.append(pol(C, C, r * (1.04 if i % 2 == 0 else 1.04 - depth * 2), rot + i * 180 / n))
        return smooth(pts, k=.9)
    return f


def polyshape(n, rot=-90, round_=.82):
    def f(r):
        pts = []
        for i in range(n):
            a = rot + i * 360 / n
            p0, p1 = pol(C, C, r * 1.06, a - 9), pol(C, C, r * 1.06, a + 9)
            pts += [p0, p1]
        return smooth(pts, k=round_)
    return f


def L1():   # cherry blossom, pink
    return crest(scallop(5), PINK_D, PINK, WHITE, sakura(C, C + 4, 128, WHITE, RED))


def L2():   # maple leaf, orange
    pts = []
    spikes = [(-90, 1.0), (-62, .5), (-38, .86), (-14, .46), (14, .78), (40, .4), (62, .58), (78, .3)]
    right = [pol(C, C + 18, 136 * r, a) for a, r in spikes]
    left = [(2 * C - x, y) for x, y in reversed(right[1:])]
    pts = right + [(C + 14, C + 112), (C + 9, C + 150), (C - 9, C + 150), (C - 14, C + 112)] + left
    leaf = ol("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z", GOLD_L, SW)
    veins = "".join(line(f"M{C},{C + 84} L{x:.1f},{y:.1f}", 3.5, ORANGE_D) for x, y in [pol(C, C + 18, 136 * r * .72, a) for a, r in ((-90, 1), (-38, .86), (14, .78), (218, .86), (166, .78))])
    return crest(polyshape(6), ORANGE_D, ORANGE, GOLD_L, leaf + veins)


def L3():   # chrysanthemum, yellow
    m = ""
    for ring, (n, r, off) in enumerate(((16, 132, 0), (16, 96, 11.25))):
        for i in range(n):
            a = off + i * 360 / n
            p0, p1 = pol(C, C, r * .25, a), pol(C, C, r, a)
            l, rr = pol(C, C, r * .8, a - 9), pol(C, C, r * .8, a + 9)
            m += ol(f"M{p0[0]:.1f},{p0[1]:.1f} Q{l[0]:.1f},{l[1]:.1f} {p1[0]:.1f},{p1[1]:.1f} Q{rr[0]:.1f},{rr[1]:.1f} {p0[0]:.1f},{p0[1]:.1f} Z", WHITE if ring else PAPER, SW - 2)
    m += circ(C, C, 26, GOLD_D, SW - 2)
    return crest(round_shape, GOLD_D, GOLD, GOLD_L, m)


def L4():   # bellflower, purple
    pts = []
    for i in range(5):
        a = -90 + i * 72
        pts += [pol(C, C + 4, 134, a), pol(C, C + 4, 66, a + 36)]
    star = ol(smooth(pts, k=.25), WHITE, SW)
    veins = "".join(line(f"M{C},{C + 4} L{x:.1f},{y:.1f}", 3.5, PURPLE_D) for x, y in [pol(C, C + 4, 96, -90 + i * 72) for i in range(5)])
    return crest(polyshape(4, -45, .7), PURPLE_D, PURPLE, PURPLE_L, star + veins + circ(C, C + 4, 20, GOLD, SW - 2))


def L5():   # great wave, blue
    w = f'<clipPath id="wv"><circle cx="{C}" cy="{C}" r="150"/></clipPath><g clip-path="url(#wv)">'
    w += ol(f"M96,330 C120,250 170,170 250,160 C320,152 366,196 366,246 C366,280 340,300 312,296 C336,280 340,250 318,232 C290,210 246,222 228,262 C212,300 226,350 270,380 L270,430 L96,430 Z", WHITE, SW)
    w += ol(f"M96,372 C150,330 200,336 236,372 C276,336 330,330 420,372 L420,430 L96,430 Z", BLUE_L, SW)
    for x, y in ((372, 214), (392, 262), (352, 170), (300, 132)):
        w += circ(x, y, 9, WHITE, 4)
    w += '</g>'
    return crest(scallop(8, .05), BLUE_D, BLUE, BLUE_L, w)


for f in (L1, L2, L3, L4, L5):
    sym(f)


# ---- high symbols ----------------------------------------------------------------------------
@sym
def H4():   # daruma doll
    b = ol(smooth([(C, 62), (372, 96), (430, 210), (438, 330), (384, 430), (C, 462), (128, 430), (74, 330), (82, 210), (140, 96)], k=.95), RED, SW + 1)
    b += f'<path d="M150,120 C110,180 96,260 108,330" fill="none" stroke="{RED_L}" stroke-width="16" stroke-linecap="round" opacity=".8"/>'
    b += f'<path d="M384,430 C340,452 300,460 {C},462 C212,460 172,452 128,430 C180,418 330,418 384,430 Z" fill="{RED_D}"/>'
    # the face window
    b += ol(smooth([(C, 118), (336, 132), (372, 196), (356, 262), (C, 288), (156, 262), (140, 196), (176, 132)], k=.9), PAPER, SW)
    for sx in (-1, 1):
        b += ol(f"M{C + sx * 20},150 C{C + sx * 60},122 {C + sx * 104},136 {C + sx * 112},172 C{C + sx * 84},152 {C + sx * 52},152 {C + sx * 22},168 Z", INK, 3)
        b += circ(C + sx * 58, 200, 25, WHITE, SW - 1) + f'<circle cx="{C + sx * 54}" cy="202" r="11" fill="{INK}"/>'
        b += ol(f"M{C + sx * 14},246 C{C + sx * 50},232 {C + sx * 86},240 {C + sx * 104},262 C{C + sx * 70},258 {C + sx * 40},262 {C + sx * 16},270 Z", INK, 3)
    b += f'<path d="M{C - 12},224 Q{C},236 {C + 12},224" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
    b += f'<circle cx="{C - 104}" cy="238" r="16" fill="{PINK}" opacity=".9"/><circle cx="{C + 104}" cy="238" r="16" fill="{PINK}" opacity=".9"/>'
    # gold belly lines
    for k, y in enumerate((322, 356, 390)):
        sp = 118 - k * 16
        b += line(f"M{C - sp},{y} Q{C},{y + 44} {C + sp},{y}", 9, GOLD)
    b += circ(C, 372, 22, GOLD, SW - 1) + f'<circle cx="{C}" cy="372" r="8" fill="{RED_D}"/>'
    return b


@sym
def H3():   # koi in a ring of water
    b = circ(C, C, 204, TEAL_D, SW + 1)
    b += f'<circle cx="{C}" cy="{C}" r="172" fill="{TEAL}" stroke="{INK}" stroke-width="{SW - 2}"/>'
    b += f'<clipPath id="kw"><circle cx="{C}" cy="{C}" r="170"/></clipPath><g clip-path="url(#kw)">'
    for r in (60, 104, 148):
        b += f'<circle cx="150" cy="372" r="{r}" fill="none" stroke="{TEAL_L}" stroke-width="5" opacity=".7"/>'
    b += '</g>'
    # tail, body, fins, head: the fish curls round the centre
    b += ol("M150,300 C96,300 66,340 60,396 C96,372 120,372 140,392 C132,420 140,444 162,462 C176,420 196,388 222,366 Z", ORANGE, SW)
    b += line("M96,362 Q130,346 170,340", 4, ORANGE_D) + line("M156,430 Q170,390 200,366", 4, ORANGE_D)
    b += ol("M356,150 C392,120 430,120 452,140 C430,160 420,184 400,200 Z", ORANGE, SW)
    b += ol("M232,300 C210,340 220,376 250,392 C262,360 280,340 300,324 Z", ORANGE, SW)
    body = "M150,316 C150,220 220,130 320,110 C390,98 430,150 420,220 C410,290 340,350 250,360 C200,366 160,350 150,316 Z"
    b += ol(body, WHITE, SW + 1)
    b += f'<clipPath id="kb"><path d="{body}"/></clipPath><g clip-path="url(#kb)">'
    b += f'<path d="M300,90 C360,80 450,110 440,190 C400,170 350,170 318,200 C300,160 290,120 300,90 Z" fill="{ORANGE}"/>'
    b += f'<path d="M150,250 C190,230 240,250 250,300 C230,350 180,372 140,350 Z" fill="{ORANGE}"/>'
    b += f'<path d="M250,170 C280,180 290,220 270,250 C240,240 230,200 250,170 Z" fill="{RED}"/>'
    for i in range(5):
        for j in range(3):
            x, y = 190 + i * 34 + j * 10, 300 - i * 30 + j * 26
            b += f'<path d="M{x - 13},{y} a13,13 0 0 0 26,0" fill="none" stroke="{INK}" stroke-width="3" opacity=".5" transform="rotate(-42 {x} {y})"/>'
    b += '</g>'
    b += f'<path d="{body}" fill="none" stroke="{INK}" stroke-width="{SW + 1}"/>'
    b += circ(372, 168, 15, WHITE, 5) + f'<circle cx="374" cy="168" r="7" fill="{INK}"/>'
    b += line("M414,214 q18,10 22,30", 5) + line("M404,232 q12,14 10,34", 5)
    return b


@sym
def H2():   # folding fan
    px, py = C, 420
    b = ""
    n = 9
    a0, a1 = -168, -12
    # the bamboo ribs under the leaf
    for i in range(n + 1):
        a = lerp(a0, a1, i / n)
        x, y = pol(px, py, 330, a)
        b += f'<line x1="{px}" y1="{py}" x2="{x:.1f}" y2="{y:.1f}" stroke="{INK}" stroke-width="{SW + 9}" stroke-linecap="round"/><line x1="{px}" y1="{py}" x2="{x:.1f}" y2="{y:.1f}" stroke="{PAPER_DD}" stroke-width="9" stroke-linecap="round"/>'
    # the paper leaf, folded into panels of two tones
    for i in range(n):
        b0, b1 = lerp(a0, a1, i / n), lerp(a0, a1, (i + 1) / n)
        q = [pol(px, py, 150, b0), pol(px, py, 344, b0), pol(px, py, 344, b1), pol(px, py, 150, b1)]
        b += f'<polygon points="{P(q)}" fill="{NIGHT2 if i % 2 else NIGHT3}"/>'
    o0, o1, i0, i1 = pol(px, py, 344, a0), pol(px, py, 344, a1), pol(px, py, 150, a0), pol(px, py, 150, a1)
    leaf = f"M{i0[0]:.1f},{i0[1]:.1f} L{o0[0]:.1f},{o0[1]:.1f} A344,344 0 0 1 {o1[0]:.1f},{o1[1]:.1f} L{i1[0]:.1f},{i1[1]:.1f} A150,150 0 0 0 {i0[0]:.1f},{i0[1]:.1f} Z"
    b += f'<clipPath id="fl"><path d="{leaf}"/></clipPath><g clip-path="url(#fl)">'
    b += f'<circle cx="{C}" cy="170" r="74" fill="{RED}" stroke="{INK}" stroke-width="{SW - 1}"/>'
    b += cloud(70, 226, 190, 40, PAPER, SW - 2) + cloud(300, 150, 170, 36, PAPER, SW - 2) + cloud(250, 262, 150, 30, GOLD, SW - 2)
    for i in range(1, n):
        a = lerp(a0, a1, i / n)
        p0, p1 = pol(px, py, 150, a), pol(px, py, 344, a)
        b += f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="{INK}" stroke-width="2.5" opacity=".45"/>'
    b += f'<path d="M{pol(px, py, 330, a0)[0]:.1f},{pol(px, py, 330, a0)[1]:.1f} A330,330 0 0 1 {pol(px, py, 330, a1)[0]:.1f},{pol(px, py, 330, a1)[1]:.1f}" fill="none" stroke="{GOLD}" stroke-width="12"/>'
    b += '</g>'
    b += f'<path d="{leaf}" fill="none" stroke="{INK}" stroke-width="{SW + 1}" stroke-linejoin="round"/>'
    b += circ(px, py, 17, GOLD, SW - 1)
    # tassel
    b += line(f"M{px},{py + 14} q-26,24 -8,48", 6, RED_D)
    b += ol(f"M{px - 22},{py + 58} l28,0 l8,34 l-44,0 Z", RED, SW - 2)
    return f'<g transform="translate({C},{C + 10}) scale(.72) translate({-C},{-C - 6})">{b}</g>'


# ---- H1: the fox mask, in parts ---------------------------------------------------------------
HEAD_FLAMES = [(C - 146, 44, 84), (C + 146, 44, 84)]      # foxfire over the ear tips: base x, base y, height
MASK_S, MASK_DY = .86, 60                                  # the face is drawn large for the side figure and set into the symbol box at this scale
JAW_HINGE = (C, MASK_DY + 420 * MASK_S)
MASK_FLAMES = [(C + (x - C) * MASK_S, MASK_DY + y * MASK_S, h * MASK_S) for x, y, h in HEAD_FLAMES]


def head_parts():
    """The fox's own face on a 512 box: lean and sharp, tall ears, long slanted eyes, a narrow muzzle. Same parts as the mask."""
    p = {}
    poly = lambda pts, fill, sw=SW + 1: f'<polygon points="{P(pts)}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round"/>'
    h = ""
    for sx in (-1, 1):   # ears: tall and narrow, red inside, dipped in ink at the tip
        ear = [(C + sx * 58, 196), (C + sx * 150, 18), (C + sx * 186, 222)]
        h += poly(ear, WHITE)
        h += f'<polygon points="{P([(C + sx * 96, 190), (C + sx * 148, 74), (C + sx * 166, 206)])}" fill="{RED}"/>'
        h += f'<polygon points="{P([(C + sx * 150, 18), (C + sx * 126, 64), (C + sx * 160, 68)])}" fill="{INK}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
    right = [(C, 150), (C + 84, 158), (C + 150, 208), (C + 172, 262), (C + 226, 306), (C + 164, 322), (C + 184, 372), (C + 112, 366), (C + 56, 412), (C + 34, 432)]
    face = right + [(2 * C - x, y) for x, y in reversed(right[:-0 or None])][:-1]
    face = right + [(2 * C - x, y) for x, y in reversed(right)][:-1]
    h += poly(face, WHITE)
    cid = "fh"
    h += f'<clipPath id="{cid}"><polygon points="{P(face)}"/></clipPath><g clip-path="url(#{cid})">'
    h += f'<polygon points="{P([(C + 70, 140), (C + 240, 300), (C + 190, 380), (C + 60, 440), (C + 120, 330), (C + 110, 220)])}" fill="{PAPER_D}" opacity=".65"/>'
    # red markings: a flame on the brow, a sweep over each eye, two strokes on each cheek
    h += f'<path d="M{C},156 C{C + 20},186 {C + 16},214 {C},240 C{C - 16},214 {C - 20},186 {C},156 Z" fill="{RED}"/><circle cx="{C}" cy="200" r="7" fill="{GOLD}"/>'
    for sx in (-1, 1):
        h += f'<path d="M{C + sx * 34},258 C{C + sx * 70},226 {C + sx * 120},212 {C + sx * 160},222 C{C + sx * 122},228 {C + sx * 84},246 {C + sx * 44},274 Z" fill="{RED}"/>'
        for k in range(2):
            y = 318 + k * 26
            h += f'<path d="M{C + sx * (196 - k * 20)},{y - 8} L{C + sx * (126 - k * 10)},{y + 8}" stroke="{RED}" stroke-width="9" stroke-linecap="round"/>'
    h += '</g>'
    # the muzzle: a slim wedge, the nose at its tip
    h += f'<polygon points="{P([(C - 40, 322), (C, 308), (C + 40, 322), (C + 26, 404), (C, 420), (C - 26, 404)])}" fill="{PAPER}" opacity=".9"/>'
    h += f'<path d="M{C - 19},388 Q{C},380 {C + 19},388 L{C},410 Z" fill="{INK}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
    h += line(f"M{C},410 L{C},424", 5)
    # eye sockets: long, slanted up and out, with a heavy upper lid that flicks past the corner
    for sx in (-1, 1):
        h += f'<path d="M{C + sx * 34},304 C{C + sx * 62},268 {C + sx * 102},254 {C + sx * 140},258 C{C + sx * 118},288 {C + sx * 78},306 {C + sx * 34},304 Z" fill="{INK}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        h += line(f"M{C + sx * 30},306 C{C + sx * 62},266 {C + sx * 104},250 {C + sx * 168},244", 8)
    p["head"] = h
    # the chin: its top edge is the line of the mouth, a slight smirk; it drops to open the mouth
    p["jaw"] = (f'<path d="M{C - 48},418 Q{C - 22},436 {C},424 Q{C + 22},436 {C + 48},418 L{C + 30},452 L{C},468 L{C - 30},452 Z" fill="{WHITE}" stroke="{INK}" stroke-width="{SW + 1}" stroke-linejoin="round"/>')
    m = f'<path d="M{C - 40},424 Q{C},414 {C + 40},424 L{C + 30},452 L{C},462 L{C - 30},452 Z" fill="{INK}"/>'
    m += f'<path d="M{C - 28},428 Q{C},420 {C + 28},428 L{C + 20},448 L{C},454 L{C - 20},448 Z" fill="{TEAL}"/>'
    m += "".join(f'<path d="M{C + x - 6},424 l6,15 l6,-15 Z" fill="{WHITE}"/>' for x in (-24, 24))
    p["mouth"] = m
    e = f = ""
    for sx in (-1, 1):
        eye = f"M{C + sx * 44},300 C{C + sx * 66},274 {C + sx * 100},262 {C + sx * 130},264 C{C + sx * 110},286 {C + sx * 78},300 {C + sx * 44},300 Z"
        e += f'<path d="{eye}" fill="{GOLD}"/><ellipse cx="{C + sx * 88}" cy="282" rx="4.5" ry="13" fill="{INK}" transform="rotate({sx * 18} {C + sx * 88} 282)"/><circle cx="{C + sx * 78}" cy="278" r="3.5" fill="{WHITE}"/>'
        f += f'<ellipse cx="{C + sx * 88}" cy="282" rx="76" ry="40" fill="url(#hot)"/><path d="{eye}" fill="#fff"/>'
        f += f'<path d="M{C + sx * 130},264 L{C + sx * 226},226 L{C + sx * 134},276 Z" fill="{GOLD_L}" opacity=".85"/>'
    p["eyes"] = e
    p["eye_flare"] = f
    cr = rope([(C - 88, 172), (C - 40, 154), (C, 150), (C + 40, 154), (C + 88, 172)], 11)
    cr += circ(C, 146, 20, GOLD, SW - 1) + f'<path d="M{C - 11},150 h22" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/><circle cx="{C - 6}" cy="139" r="4.5" fill="{GOLD_L}"/>'
    p["crown"] = cr
    return p


def mask_parts():
    """The fox symbol: the same face as the fox spirit beside the board, set into the symbol box. Returns (defs, parts)."""
    t = f'translate({C * (1 - MASK_S)},{MASK_DY}) scale({MASK_S})'
    return "", {k: f'<g transform="{t}">{v}</g>' for k, v in head_parts().items()}


@sym
def H1():
    _, p = mask_parts()
    fl = "".join(foxfire(x, y, h * .3, h, .12 if x < C else -.12) for x, y, h in MASK_FLAMES)
    return f'<g transform="translate(0,14)">{fl}{p["head"]}{p["jaw"]}{p["eyes"]}{p["crown"]}</g>'


# ---- S: the festival bell (scatter) -------------------------------------------------------------
S_FLAMES = [(C, 120, 130, 3), (C - 170, 330, 76, 1), (C + 170, 330, 76, 1)]


def bell_parts():
    p = {}
    halo = f'<circle cx="{C}" cy="{C + 10}" r="246" fill="url(#haloGold)"/>'
    for i in range(16):
        a = i * 22.5
        x0, y0 = pol(C, C + 10, 150, a - 5)
        x1, y1 = pol(C, C + 10, 150, a + 5)
        x2, y2 = pol(C, C + 10, 240 if i % 2 == 0 else 206, a)
        halo += f'<polygon points="{x0:.1f},{y0:.1f} {x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f}" fill="{GOLD_L}" opacity=".55"/>'
    p["halo"] = halo
    b = ""
    # the cord and its bow
    b += rope([(C - 10, 70), (C + 6, 110), (C, 150)], 16)
    for sx in (-1, 1):
        b += ol(f"M{C},112 C{C + sx * 40},60 {C + sx * 110},60 {C + sx * 104},110 C{C + sx * 100},146 {C + sx * 40},140 {C},112 Z", RED, SW)
        b += f'<path d="M{C + sx * 20},108 C{C + sx * 50},84 {C + sx * 84},88 {C + sx * 84},108" fill="none" stroke="{RED_D}" stroke-width="6" stroke-linecap="round"/>'
        b += ol(f"M{C + sx * 6},120 L{C + sx * 70},196 L{C + sx * 34},206 Z", RED, SW)
    b += circ(C, 112, 20, RED_D, SW - 1)
    # the round bell
    b += circ(C, 300, 158, GOLD, SW + 1)
    b += f'<clipPath id="bl"><circle cx="{C}" cy="300" r="154"/></clipPath><g clip-path="url(#bl)">'
    b += f'<path d="M{C + 40},140 C{C + 150},190 {C + 190},330 {C + 90},460 L{C + 200},460 L{C + 200},140 Z" fill="{GOLD_D}"/>'
    b += f'<ellipse cx="{C - 70}" cy="220" rx="46" ry="74" fill="{GOLD_L}" transform="rotate(32 {C - 70} 220)"/>'
    b += f'<rect x="{C - 170}" y="282" width="340" height="30" fill="{RED}" stroke="{INK}" stroke-width="{SW - 2}"/>'
    b += '</g>'
    b += line(f"M{C - 96},376 L{C + 96},376", SW + 3) + circ(C - 96, 376, 13, INK, 0) + circ(C + 96, 376, 13, INK, 0)
    b += f'<circle cx="{C}" cy="300" r="158" fill="none" stroke="{INK}" stroke-width="{SW + 1}"/>'
    b += glint(C - 92, 206, 26)
    p["bell"] = b
    p["hot"] = f'<circle cx="{C}" cy="300" r="190" fill="url(#hot)" opacity=".9"/><circle cx="{C}" cy="300" r="150" fill="{GOLD_L}" opacity=".5"/>' + glint(C - 92, 206, 60)
    return p


S_T = f'translate({C},{C}) scale(.9) translate({-C},{-C - 6})'


@sym
def S():
    p = bell_parts()
    return f'<g transform="{S_T}">{p["halo"]}{p["bell"]}</g>'


# ---- W: the wild lantern --------------------------------------------------------------------------
W_FLAMES = [(C, 78, 96, 1)]


def wild_parts():
    p = {}
    p["halo"] = f'<circle cx="{C}" cy="{C + 10}" r="250" fill="url(#haloGold)"/>'
    b = ""
    b += line(f"M{C - 40},70 Q{C},22 {C + 40},70", SW + 2)
    b += ol(f"M{C - 74},66 h148 v38 h-148 Z", INK, 4) + f'<rect x="{C - 66}" y="72" width="132" height="10" fill="{GOLD}"/>'
    body = smooth([(C - 80, 104), (C + 80, 104), (C + 176, 180), (C + 196, 268), (C + 176, 356), (C + 80, 432), (C - 80, 432), (C - 176, 356), (C - 196, 268), (C - 176, 180)], k=.85)
    b += ol(body, RED, SW + 1)
    b += f'<clipPath id="wl"><path d="{body}"/></clipPath><g clip-path="url(#wl)">'
    b += f'<path d="M{C + 60},90 C{C + 200},160 {C + 220},380 {C + 60},450 L{C + 240},450 L{C + 240},90 Z" fill="{RED_D}"/>'
    b += f'<ellipse cx="{C}" cy="268" rx="120" ry="150" fill="{RED_L}" opacity=".55"/>'
    for k in range(1, 8):   # the bamboo hoops
        y = 104 + k * 41
        b += f'<path d="M{C - 210},{y} Q{C},{y + 18} {C + 210},{y}" fill="none" stroke="{INK}" stroke-width="3" opacity=".4"/>'
    b += '</g>'
    b += ol(f"M{C - 74},430 h148 v34 h-148 Z", INK, 4) + f'<rect x="{C - 66}" y="446" width="132" height="10" fill="{GOLD}"/>'
    b += line(f"M{C},464 v20", 6, RED_D) + ol(f"M{C - 14},482 h28 l6,26 h-40 Z", GOLD, SW - 2)
    p["plate"] = b
    band = f'<rect x="{C - 214}" y="212" width="428" height="124" rx="16" fill="{PAPER}" stroke="{INK}" stroke-width="{SW + 1}"/>'
    band += f'<rect x="{C - 200}" y="224" width="400" height="100" rx="9" fill="none" stroke="{RED}" stroke-width="5"/>'
    p["text"] = band + text("WILD", C, 312, 100, GOLD, 15, ls=2)
    p["hot"] = f'<ellipse cx="{C}" cy="274" rx="250" ry="120" fill="url(#hot)" opacity=".8"/>' + text("WILD", C, 312, 100, WHITE, 0, ls=2)
    return "", p


@sym
def W():
    _, p = wild_parts()
    fl = "".join(foxfire(x, y, h * .3, h, .1) for x, y, h, _ in W_FLAMES)
    return f'<g transform="translate(0,-8) translate({C},{C}) scale(.94) translate({-C},{-C})">{p["halo"]}{fl}{p["plate"]}{p["text"]}</g>'


# ---- P: the parade dragon ----------------------------------------------------------------------
def dragon_parts(big=False):
    """Front view of a festival dragon head. Parts: tail (mane and beard), wingL / wingR (the ear fins), body (the head)."""
    p = {}
    # mane behind the head and the beard under it
    t = ""
    for i in range(9):
        a = -200 + i * 27.5
        x0, y0 = pol(C, 250, 120, a - 13)
        x1, y1 = pol(C, 250, 120, a + 13)
        x2, y2 = pol(C, 250, 232 if i % 2 == 0 else 204, a + 5)
        t += ol(f"M{x0:.1f},{y0:.1f} Q{(x0 + x2) / 2 - 10:.1f},{(y0 + y2) / 2 - 12:.1f} {x2:.1f},{y2:.1f} Q{(x1 + x2) / 2 + 12:.1f},{(y1 + y2) / 2 + 6:.1f} {x1:.1f},{y1:.1f} Z", RED if i % 2 == 0 else GOLD, SW)
    for k, (dx, ln) in enumerate(((-56, 96), (-20, 128), (20, 128), (56, 96))):
        t += ol(f"M{C + dx - 20},380 Q{C + dx - 26},{380 + ln * .6} {C + dx},{380 + ln} Q{C + dx + 26},{380 + ln * .6} {C + dx + 20},380 Z", PAPER if k in (1, 2) else GOLD, SW)
    p["tail"] = t
    # ear fins: three webbed spines each
    for sx, name in ((-1, "wingL"), (1, "wingR")):
        w = ""
        root = (C + sx * 110, 236)
        tips = [(C + sx * 246, 96), (C + sx * 260, 190), (C + sx * 240, 280)]
        web = f"M{root[0]},{root[1]} L{tips[0][0]},{tips[0][1]} Q{C + sx * 226},{150} {tips[1][0]},{tips[1][1]} Q{C + sx * 226},{240} {tips[2][0]},{tips[2][1]} Z"
        w += ol(web, TEAL, SW)
        for tx, ty in tips:
            w += line(f"M{root[0]},{root[1]} L{tx},{ty}", SW + 1) + line(f"M{root[0]},{root[1]} L{tx},{ty}", 3, GOLD)
        p[name] = w
    # the head
    h = ""
    for sx in (-1, 1):   # horns
        h += ol(f"M{C + sx * 60},150 C{C + sx * 70},90 {C + sx * 110},50 {C + sx * 150},30 C{C + sx * 130},80 {C + sx * 126},120 {C + sx * 108},168 Z", GOLD, SW)
        h += ol(f"M{C + sx * 104},110 C{C + sx * 140},100 {C + sx * 166},84 {C + sx * 186},60 C{C + sx * 172},110 {C + sx * 146},138 {C + sx * 110},150 Z", GOLD, SW)
    head = smooth([(C, 120), (C + 90, 130), (C + 150, 190), (C + 150, 262), (C + 118, 318), (C + 124, 372), (C + 84, 420), (C, 436),
                   (C - 84, 420), (C - 124, 372), (C - 118, 318), (C - 150, 262), (C - 150, 190), (C - 90, 130)], k=.85)
    h += ol(head, GREEN, SW + 1)
    h += f'<clipPath id="dh"><path d="{head}"/></clipPath><g clip-path="url(#dh)">'
    h += f'<path d="M{C + 50},110 C{C + 150},170 {C + 170},300 {C + 100},440 L{C + 200},440 L{C + 200},110 Z" fill="{GREEN_D}"/>'
    for r in range(3):   # brow scales
        for i in range(-2 + (r % 2), 3):
            x, y = C + i * 44 - (22 if r % 2 else 0), 150 + r * 24
            h += f'<path d="M{x - 20},{y} a20,20 0 0 0 40,0" fill="none" stroke="{INK}" stroke-width="3.5" opacity=".55"/>'
    h += '</g>'
    # brows, eyes, snout
    for sx in (-1, 1):
        h += ol(f"M{C + sx * 20},236 C{C + sx * 60},196 {C + sx * 120},190 {C + sx * 170},214 C{C + sx * 130},222 {C + sx * 90},240 {C + sx * 40},262 Z", GOLD, SW)
        h += ol(f"M{C + sx * 50},268 C{C + sx * 76},246 {C + sx * 108},244 {C + sx * 128},254 C{C + sx * 112},282 {C + sx * 80},292 {C + sx * 50},268 Z", WHITE, SW - 1)
        h += f'<circle cx="{C + sx * 88}" cy="266" r="13" fill="{RED}"/><circle cx="{C + sx * 88}" cy="266" r="6" fill="{INK}"/><circle cx="{C + sx * 83}" cy="261" r="3.5" fill="{WHITE}"/>'
    snout = smooth([(C - 74, 316), (C, 300), (C + 74, 316), (C + 104, 362), (C + 70, 404), (C, 414), (C - 70, 404), (C - 104, 362)], k=.85)
    h += ol(snout, GOLD, SW + 1)
    for sx in (-1, 1):
        h += f'<ellipse cx="{C + sx * 34}" cy="340" rx="13" ry="9" fill="{INK}" transform="rotate({sx * 24} {C + sx * 34} 340)"/>'
        h += line(f"M{C + sx * 98},350 C{C + sx * 170},330 {C + sx * 200},370 {C + sx * 226},340", SW + 1) + line(f"M{C + sx * 98},350 C{C + sx * 170},330 {C + sx * 200},370 {C + sx * 226},340", 3, GOLD_L)
    h += ol(f"M{C - 70},378 Q{C},400 {C + 70},378 Q{C + 50},420 {C},424 Q{C - 50},420 {C - 70},378 Z", RED_D, SW - 1)
    for x in (-46, -18, 18, 46):
        h += ol(f"M{C + x - 11},{384 + abs(x) * -.06 + 4} l11,24 l11,-24 Z", WHITE, 4)
    # the pearl on the brow
    h += circ(C, 204, 24, PINK_L, SW - 1) + f'<circle cx="{C - 7}" cy="197" r="7" fill="{WHITE}"/>'
    p["body"] = h
    return p


P_T = f'translate({C},{C}) scale(.92) translate({-C},{-C + 6})'


@sym
def P_():
    p = dragon_parts()
    return f'<g transform="{P_T}"><circle cx="{C}" cy="250" r="250" fill="url(#haloTeal)"/>{p["tail"]}{p["wingL"]}{p["wingR"]}{p["body"]}</g>'


SYMS["P"] = SYMS.pop("P_")

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "build/svg"
    os.makedirs(out, exist_ok=True)
    for name, fn in SYMS.items():
        open(os.path.join(out, f"{name}.svg"), "w").write(wrap(fn()))
    print("symbols written", len(SYMS))
