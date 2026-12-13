"""The Ash King as a puppet for the side of the board: separate parts on one shared canvas with pivots, plus poses.
Writes part SVGs and pose previews to build/king/ and the rig description to build/king_rig.json."""
import json, math, os, random, sys
from lib import *
import symbols as SY

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/king"
os.makedirs(OUT, exist_ok=True)

# design units match the cover picture: the figure is centred on CX and its base line is at y 2000
CX, BASE = 750, 2000
OX, VW, VH = 500, 2500, 2800          # canvas: x is shifted by OX so the wings fit
FLOOR = 2650                          # where his boots and the foot of the sceptre stand
K = 0.6                               # pixels per design unit in the packed parts
HK, HY = 2.2, 118                     # the 512 head art is drawn at this scale, this far down
HEAD_T = f'translate({CX - 256 * HK},{HY}) scale({HK})'
STAFF_X = CX + 500
WING_S = 3.3
WING_DX = 110                         # how far out from the centre line each wing is hung
hp = lambda x, y: (CX + (x - 256) * HK, HY + y * HK)      # a point of the 512 head art in design units

PIVOT = {   # design units
    "king_wing": (CX + WING_DX + 30 * WING_S, 1010),
    "king_cape": (CX, 1180),
    "king_torso": (CX, FLOOR),
    "king_tabard": (CX, 1836),
    "king_hand": (CX - 610, 1700),
    "king_sleeve": (CX, 1300),
    "king_dais": (CX, FLOOR),
    "king_shoulder_l": (CX - 430, 1330),
    "king_shoulder_r": (CX + 430, 1330),
    "king_chain": (CX, 1190),
    "king_heat": (CX, BASE),
    "king_arm": (STAFF_X, 1600),
    "king_head": (CX, 1120),
    "king_mouth": (CX, 1120),
    "king_jaw": hp(*SY.JAW_HINGE),
    "king_eyes": hp(256, 303),
    "king_eye_flare": hp(256, 303),
    "king_crown": hp(256, 200),
}
HEAD_PIVOT = (CX, 1120)

KDEFS, KP = SY.ashking_parts()
DEFS2 = "".join([
    KDEFS, SY.PHX_DEFS,
    lin("cloak", [(0, "#2A1420"), (.5, "#14090F"), (1, "#060306")]),
    lin("plate", [(0, "#6A5F7C"), (.3, "#2E2638"), (1, "#0B0810")], 0, 0, .6, 1),
    lin("plateR", [(0, "#3E3549"), (.4, "#1D1726"), (1, "#07050A")], 1, 0, .4, 1),
    rad("kHeat", [(0, ORANGE, .55), (.5, PINK, .22), (1, PINK, 0)]),
    lin("capeIn", [(0, "#4A1226"), (.45, "#2A0A18"), (1, "#0E0408")]),
    lin("robe", [(0, "#2E1624"), (.5, "#1A0C14"), (1, "#0A0508")]),
    lin("tab", [(0, "#9A1634"), (.6, "#5E0C20"), (1, "#30060F")]),
    lin("stoneTop", [(0, "#5A4E66"), (1, "#2E2638")]),
    lin("stoneSide", [(0, "#2A2233"), (1, "#0C0911")]),
    '<filter id="c6" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>'
    '<filter id="c16" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="16"/></filter>'
    '<filter id="cSh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#000" flood-opacity=".7"/></filter>',
])


def jag(R, x0, y0, x1, y1, n=6, amp=14):
    pts = [(x0, y0)]
    for i in range(1, n):
        t = i / n
        nx, ny = -(y1 - y0), (x1 - x0)
        d = math.hypot(nx, ny) or 1
        o = R.uniform(-amp, amp)
        pts.append((lerp(x0, x1, t) + nx / d * o, lerp(y0, y1, t) + ny / d * o))
    pts.append((x1, y1))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)



ST = 'stroke="#000" stroke-width="7" stroke-linejoin="round"'


def cape():
    """The cape hanging behind him: crimson lining, a torn hem that still burns. Returns the part and its glow for the heat layer."""
    R = random.Random(11)
    left = [(CX - 150, 1040), (CX - 330, 1120), (CX - 640, 1330), (CX - 700, 1900), (CX - 750, 2380)]
    hem, n = [], 13
    for i in range(n + 1):
        x = lerp(CX - 750, CX + 750, i / n)
        hem.append((x + R.uniform(-16, 16), 2430 + R.uniform(-10, 36)))
        if i < n:
            hem.append((x + 1500 / n * .5 + R.uniform(-22, 22), 2545 + R.uniform(-40, 70)))
    right = [(CX + 750, 2380), (CX + 700, 1900), (CX + 640, 1330), (CX + 330, 1120), (CX + 150, 1040)]
    c = f'<g filter="url(#cSh)"><polygon points="{P(left + hem + right)}" fill="url(#capeIn)" {ST}/></g>'
    for sx in (-1, 1):
        for fx, top in ((430, 1500), (560, 1420), (660, 1560)):
            c += f'<path d="M{CX + sx * fx},{top} Q{CX + sx * (fx + 30)},{(top + 2400) / 2} {CX + sx * (fx + 16)},2420" fill="none" stroke="#000" stroke-width="10" opacity=".5"/>'
            c += f'<path d="M{CX + sx * (fx + 14)},{top + 20} Q{CX + sx * (fx + 44)},{(top + 2400) / 2} {CX + sx * (fx + 30)},2410" fill="none" stroke="#8A2A44" stroke-width="4" opacity=".45"/>'
    hp_ = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in hem)
    c += f'<path d="{hp_}" fill="none" stroke="{ORANGE}" stroke-width="26" opacity=".55" filter="url(#c16)"/>'
    c += f'<path d="{hp_}" fill="none" stroke="url(#fireD)" stroke-width="8" stroke-linejoin="round"/><path d="{hp_}" fill="none" stroke="{PALE}" stroke-width="2.5" stroke-linejoin="round"/>'
    glow = f'<path d="{hp_}" fill="none" stroke="{AMBER}" stroke-width="34" opacity=".8" filter="url(#c16)"/>'
    return c, glow


def torso(R):
    """Breastplate, high collar, belt, hanging plates, robe and boots: everything between the neck and the floor."""
    heat = ""
    t = '<g filter="url(#cSh)">'
    # boots first, the robe's hem falls over them
    for sx in (-1, 1):
        boot = [(CX + sx * 50, 2540), (CX + sx * 250, 2540), (CX + sx * 345, 2618), (CX + sx * 338, FLOOR + 2), (CX + sx * 44, FLOOR + 2)]
        t += f'<polygon points="{P(boot)}" fill="url(#{"plate" if sx < 0 else "plateR"})" {ST}/>'
        t += f'<polygon points="{P([(CX + sx * 262, 2566), (CX + sx * 345, 2618), (CX + sx * 338, FLOOR + 2), (CX + sx * 236, FLOOR + 2)])}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="6" stroke-linejoin="round"/>'
    skirt = [(CX - 250, 1800), (CX - 300, 2100), (CX - 356, 2590), (CX + 356, 2590), (CX + 300, 2100), (CX + 250, 1800)]
    t += f'<polygon points="{P(skirt)}" fill="url(#robe)" {ST}/>'
    for fx in (-210, -80, 70, 200):
        t += f'<path d="M{CX + fx * .8},1860 Q{CX + fx * 1.02},2200 {CX + fx * 1.18},2560" fill="none" stroke="#000" stroke-width="9" opacity=".55"/>'
        t += f'<path d="M{CX + fx * .8 + 12},1880 Q{CX + fx * 1.02 + 14},2200 {CX + fx * 1.18 + 14},2550" fill="none" stroke="#5A3040" stroke-width="4" opacity=".5"/>'
    t += f'<line x1="{CX - 350}" y1="2548" x2="{CX + 350}" y2="2548" stroke="{GOLD_INK}" stroke-width="34"/><line x1="{CX - 348}" y1="2548" x2="{CX + 348}" y2="2548" stroke="url(#goldH)" stroke-width="22"/>'
    for i in range(-5, 6):
        t += f'<polygon points="{P([(CX + i * 62 - 20, 2518), (CX + i * 62 + 20, 2518), (CX + i * 62, 2488)])}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="4" stroke-linejoin="round"/>'
    # plates hanging from the belt
    for sx in (-1, 1):
        for ox, oy, sc in ((286, 1930, 1.0), (176, 1962, 1.05)):
            x, y = CX + sx * ox, oy
            pts = [(x - 84 * sc, y - 120 * sc), (x + 84 * sc, y - 120 * sc), (x + 92 * sc, y + 50 * sc), (x, y + 150 * sc), (x - 92 * sc, y + 50 * sc)]
            t += f'<polygon points="{P(pts)}" fill="url(#{"plate" if sx < 0 else "plateR"})" {ST}/>'
            t += f'<polyline points="{P([pts[2], pts[3], pts[4]])}" fill="none" stroke="url(#goldD)" stroke-width="11" stroke-linejoin="round" stroke-linecap="round"/>'
            t += f'<polygon points="{P([pts[0], (x, y - 120 * sc), (x - 10 * sc, y + 120 * sc), pts[4]])}" fill="#fff" opacity="{.09 if sx < 0 else .03}"/>'
    # breastplate in two halves so the light falls from the left
    for sx in (-1, 1):
        half = [(CX, 1140), (CX + sx * 300, 1185), (CX + sx * 392, 1420), (CX + sx * 330, 1640), (CX + sx * 252, 1792), (CX, 1806)]
        t += f'<polygon points="{P(half)}" fill="url(#{"plate" if sx < 0 else "plateR"})" {ST}/>'
        t += f'<polygon points="{P([(CX + sx * 40, 1420), (CX + sx * 330, 1400), (CX + sx * 300, 1560), (CX + sx * 60, 1600)])}" fill="#fff" opacity="{.10 if sx < 0 else .035}"/>'
        for y, w in ((1620, 318), (1712, 282)):
            t += f'<path d="M{CX},{y + 26} L{CX + sx * w},{y}" stroke="#000" stroke-width="7" opacity=".8"/><path d="M{CX},{y + 34} L{CX + sx * (w - 6)},{y + 8}" stroke="#8C84A0" stroke-width="3" opacity=".35"/>'
        t += f'<polyline points="{P([(CX + sx * 392, 1420), (CX + sx * 330, 1640), (CX + sx * 252, 1792)])}" fill="none" stroke="url(#goldD)" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/>'
        cr = jag(R, CX + sx * 120, 1450, CX + sx * 280, 1590, 5, 20)
        t += f'<path d="{cr}" fill="none" stroke="{ORANGE}" stroke-width="14" opacity=".6" filter="url(#c6)"/><path d="{cr}" fill="none" stroke="url(#fireD)" stroke-width="4.5" stroke-linejoin="round"/><path d="{cr}" fill="none" stroke="{PALE}" stroke-width="1.5"/>'
        heat += f'<path d="{cr}" fill="none" stroke="{AMBER}" stroke-width="26" opacity=".85" filter="url(#c16)"/><path d="{cr}" fill="none" stroke="{WHITEHOT}" stroke-width="5" filter="url(#c6)"/>'
    t += f'<line x1="{CX}" y1="1150" x2="{CX}" y2="1800" stroke="#000" stroke-width="7"/><line x1="{CX - 7}" y1="1400" x2="{CX - 7}" y2="1780" stroke="#B0A8C4" stroke-width="3" opacity=".4"/>'
    # belt and buckle
    t += f'<rect x="{CX - 272}" y="1772" width="544" height="68" rx="12" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="7"/>'
    for i in (-3, -2, 2, 3):
        t += f'<circle cx="{CX + i * 70}" cy="1806" r="11" fill="{GOLD_INK}"/><circle cx="{CX + i * 70 - 3}" cy="1803" r="6" fill="#FFE9A0"/>'
    t += f'<polygon points="{P(ngon(6, 70, -90, 1.0, .92, CX, 1806))}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="7" stroke-linejoin="round"/>'
    t += f'<g transform="translate({CX - 256 * .5},{1806 - 256 * .5}) scale(.5)">{gem(ngon(6, 84, -90, 1.0, .92), ("#5A0618", "#C22A1C", ORANGE, AMBER, PALE), seed=27, table=.5)}</g>'
    heat += f'<circle cx="{CX}" cy="1806" r="90" fill="url(#hot)" opacity=".7"/>'
    # high collar
    for sx in (-1, 1):
        t += (f'<path d="M{CX + sx * 120},1180 L{CX + sx * 330},800 L{CX + sx * 372},1010 L{CX + sx * 300},1230 Z" fill="url(#{"plate" if sx < 0 else "plateR"})" stroke="#000" stroke-width="7" stroke-linejoin="round"/>'
              f'<path d="M{CX + sx * 330},800 L{CX + sx * 372},1010 L{CX + sx * 300},1230" fill="none" stroke="url(#goldD)" stroke-width="9" stroke-linejoin="round"/>')
        heat += f'<path d="M{CX + sx * 330},800 L{CX + sx * 372},1010 L{CX + sx * 300},1230" fill="none" stroke="{ORANGE}" stroke-width="22" opacity=".7" filter="url(#c16)"/>'
    return t + '</g>', heat


def tabard():
    """The cloth that hangs from his belt, with the crown on it. It swings from the belt."""
    pts = [(CX - 124, 1830), (CX + 124, 1830), (CX + 146, 2350), (CX, 2476), (CX - 146, 2350)]
    c = f'<g filter="url(#cSh)"><polygon points="{P(pts)}" fill="url(#tab)" {ST}/></g>'
    inner = [(CX - 96, 1856), (CX + 96, 1856), (CX + 116, 2336), (CX, 2436), (CX - 116, 2336)]
    c += f'<polygon points="{P(inner)}" fill="none" stroke="url(#goldD)" stroke-width="8" stroke-linejoin="round"/>'
    cy = 2120
    cr = [(CX - 72, cy + 44), (CX - 84, cy - 40), (CX - 40, cy + 2), (CX, cy - 62), (CX + 40, cy + 2), (CX + 84, cy - 40), (CX + 72, cy + 44)]
    c += f'<polygon points="{P(cr)}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="6" stroke-linejoin="round" filter="url(#bevel)"/>'
    c += f'<rect x="{CX - 76}" y="{cy + 52}" width="152" height="20" rx="6" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="5"/>'
    c += f'<path d="M{CX - 60},1870 Q{CX - 40},2100 {CX - 70},2330" fill="none" stroke="#000" stroke-width="7" opacity=".35"/>'
    c += f'<circle cx="{CX}" cy="2476" r="16" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="5"/>'
    return c


HAND_E, HAND_W = (CX - 610, 1700), (CX - 586, 1960)


def hand():
    """His free arm: an armoured forearm and a clawed gauntlet, hanging at his side. It turns about the elbow to point."""
    E, Wr = HAND_E, HAND_W
    dx, dy = Wr[0] - E[0], Wr[1] - E[1]
    d = math.hypot(dx, dy); nx, ny = -dy / d, dx / d
    a = '<g filter="url(#cSh)">'
    quad = [(E[0] + nx * 96, E[1] + ny * 96), (Wr[0] + nx * 64, Wr[1] + ny * 64), (Wr[0] - nx * 64, Wr[1] - ny * 64), (E[0] - nx * 96, E[1] - ny * 96)]
    a += f'<polygon points="{P(quad)}" fill="url(#plate)" {ST}/>'
    a += f'<polygon points="{P([quad[3], quad[2], ((quad[1][0] + quad[2][0]) / 2, (quad[1][1] + quad[2][1]) / 2), ((quad[0][0] + quad[3][0]) / 2, (quad[0][1] + quad[3][1]) / 2)])}" fill="#fff" opacity=".10"/>'
    for t, wd in ((.05, 94), (.5, 80), (.94, 66)):
        mx, my = lerp(E[0], Wr[0], t), lerp(E[1], Wr[1], t)
        a += f'<line x1="{mx + nx * wd}" y1="{my + ny * wd}" x2="{mx - nx * wd}" y2="{my - ny * wd}" stroke="{GOLD_INK}" stroke-width="20" stroke-linecap="round"/>'
        a += f'<line x1="{mx + nx * wd}" y1="{my + ny * wd}" x2="{mx - nx * wd}" y2="{my - ny * wd}" stroke="url(#goldD)" stroke-width="12" stroke-linecap="round"/>'
    # elbow guard with a spike
    a += f'<polygon points="{P([(E[0] - 110, E[1] - 30), (E[0] - 30, E[1] - 96), (E[0] + 70, E[1] - 70), (E[0] + 104, E[1] + 20), (E[0], E[1] + 70), (E[0] - 96, E[1] + 50)])}" fill="url(#plate)" {ST}/>'
    a += f'<polygon points="{P([(E[0] - 96, E[1] - 20), (E[0] - 190, E[1] - 110), (E[0] - 60, E[1] - 74)])}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="6" stroke-linejoin="round"/>'
    hx, hy = Wr[0], Wr[1] + 14
    # fingers behind the back of the hand
    for i, (ox, ln, lean) in enumerate(((-58, 150, -16), (-20, 176, -6), (18, 170, 6), (54, 140, 16))):
        bx = hx + ox
        f = [(bx - 17, hy + 70), (bx + 17, hy + 70), (bx + 15 + lean * .4, hy + 70 + ln * .55), (bx + lean, hy + 70 + ln), (bx - 15 + lean * .4, hy + 70 + ln * .55)]
        a += f'<polygon points="{P(f)}" fill="url(#plate)" {ST}/>'
        a += f'<line x1="{bx - 15 + lean * .3}" y1="{hy + 70 + ln * .5}" x2="{bx + 15 + lean * .3}" y2="{hy + 70 + ln * .5}" stroke="url(#goldD)" stroke-width="7"/>'
    a += f'<polygon points="{P([(hx + 60, hy + 6), (hx + 112, hy + 60), (hx + 100, hy + 128), (hx + 76, hy + 150), (hx + 58, hy + 84)])}" fill="url(#plate)" {ST}/>'
    back = [(hx - 70, hy - 14), (hx + 70, hy - 14), (hx + 84, hy + 80), (hx, hy + 104), (hx - 84, hy + 80)]
    a += f'<polygon points="{P(back)}" fill="url(#plate)" {ST}/>'
    a += f'<polyline points="{P([back[4], back[3], back[2]])}" fill="none" stroke="url(#goldD)" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/>'
    a += f'<polygon points="{P([(hx - 60, hy - 6), (hx, hy - 6), (hx - 10, hy + 80), (hx - 74, hy + 66)])}" fill="#fff" opacity=".10"/>'
    return a + '</g>'


SLEEVE_LEN = 420


def sleeve():
    """One dark sleeve, drawn hanging straight down from the top centre. The game stretches a copy from each shoulder to its elbow."""
    x, y = PIVOT["king_sleeve"]
    c = f'<path d="M{x - 96},{y} Q{x - 110},{y + SLEEVE_LEN * .5} {x - 84},{y + SLEEVE_LEN} L{x + 84},{y + SLEEVE_LEN} Q{x + 110},{y + SLEEVE_LEN * .5} {x + 96},{y} Z" fill="url(#robe)" {ST}/>'
    for fx in (-40, 20):
        c += f'<path d="M{x + fx},{y + 30} Q{x + fx + 18},{y + SLEEVE_LEN * .5} {x + fx + 4},{y + SLEEVE_LEN - 20}" fill="none" stroke="#000" stroke-width="8" opacity=".5"/>'
        c += f'<path d="M{x + fx + 12},{y + 40} Q{x + fx + 30},{y + SLEEVE_LEN * .5} {x + fx + 16},{y + SLEEVE_LEN - 30}" fill="none" stroke="#5A3040" stroke-width="4" opacity=".5"/>'
    return c


def dais(R):
    """The low stone step he stands on, with his shadow. It does not move with him."""
    y = FLOOR
    c = f'<ellipse cx="{CX}" cy="{y + 96}" rx="760" ry="70" fill="#000" opacity=".55" filter="url(#c16)"/>'
    c += f'<path d="M{CX - 660},{y} L{CX - 660},{y + 70} A660,78 0 0 0 {CX + 660},{y + 70} L{CX + 660},{y} Z" fill="url(#stoneSide)" stroke="#000" stroke-width="7" stroke-linejoin="round"/>'
    c += f'<ellipse cx="{CX}" cy="{y}" rx="660" ry="78" fill="url(#stoneTop)" stroke="#000" stroke-width="7"/>'
    c += f'<ellipse cx="{CX}" cy="{y}" rx="610" ry="64" fill="none" stroke="url(#goldH)" stroke-width="8" opacity=".9"/>'
    c += f'<ellipse cx="{CX}" cy="{y + 6}" rx="430" ry="44" fill="#000" opacity=".45" filter="url(#c16)"/>'
    for sx, x0 in ((-1, 420), (1, 300), (-1, 120), (1, 520)):
        cr = jag(R, CX + sx * x0, y + 84 + (60 - abs(x0) * .08), CX + sx * (x0 + 90), y + 150 - abs(x0) * .1, 4, 12)
        c += f'<path d="{cr}" fill="none" stroke="{ORANGE}" stroke-width="12" opacity=".6" filter="url(#c6)"/><path d="{cr}" fill="none" stroke="url(#fireD)" stroke-width="4" stroke-linejoin="round"/>'
    return c


def build_parts():
    R = random.Random(4)
    p = {}
    heat = f'<ellipse cx="{CX}" cy="1330" rx="620" ry="330" fill="url(#kHeat)"/>'
    # wing of fire (the right one; the left is the same picture mirrored)
    w = SY.wing(1, (30, 262), (176, 104), 1.0, (11, 9, 7), arm=False)
    p["king_wing"] = f'<g transform="translate({CX + WING_DX - 256 * WING_S},{1010 - 262 * WING_S}) scale({WING_S})"><g filter="url(#glow)">{w}</g></g>'
    p["king_cape"], hem_glow = cape()
    heat += hem_glow
    tor, tor_heat = torso(R)
    p["king_torso"] = tor
    heat += tor_heat
    p["king_tabard"] = tabard()
    p["king_hand"] = hand()
    p["king_sleeve"] = sleeve()
    p["king_dais"] = dais(R)
    # three overlapping shoulder plates on each side, each with a gold rim; the outer one carries a spike
    for sx, name in ((-1, "king_shoulder_l"), (1, "king_shoulder_r")):
        c = '<g filter="url(#cSh)">'
        for k, (ox, oy, sc) in enumerate(((520, 1330, 1.0), (430, 1250, .86), (340, 1180, .72))):
            x, y = CX + sx * ox, oy
            pts = [(x - sx * 190 * sc, y + 40 * sc), (x - sx * 120 * sc, y - 120 * sc), (x + sx * 40 * sc, y - 200 * sc), (x + sx * 200 * sc, y - 60 * sc), (x + sx * 230 * sc, y + 150 * sc), (x - sx * 40 * sc, y + 200 * sc)]
            c += f'<polygon points="{P(pts)}" fill="url(#{"plate" if sx < 0 else "plateR"})" stroke="#000" stroke-width="7" stroke-linejoin="round"/>'
            c += f'<polyline points="{P([pts[0], pts[1], pts[2], pts[3]])}" fill="none" stroke="url(#goldD)" stroke-width="{11 * sc + 3}" stroke-linejoin="round" stroke-linecap="round"/>'
            c += f'<polygon points="{P([pts[1], pts[2], (x + sx * 20 * sc, y - 60 * sc), (x - sx * 80 * sc, y - 20 * sc)])}" fill="#fff" opacity="{.10 if sx < 0 else .04}"/>'
            cr = jag(R, x - sx * 60 * sc, y - 60 * sc, x + sx * 120 * sc, y + 100 * sc, 5, 22 * sc)
            c += f'<path d="{cr}" fill="none" stroke="{ORANGE}" stroke-width="14" opacity=".6" filter="url(#c6)"/><path d="{cr}" fill="none" stroke="url(#fireD)" stroke-width="4.5" stroke-linejoin="round"/><path d="{cr}" fill="none" stroke="{PALE}" stroke-width="1.5"/>'
            heat += f'<path d="{cr}" fill="none" stroke="{AMBER}" stroke-width="26" opacity=".85" filter="url(#c16)"/><path d="{cr}" fill="none" stroke="{WHITEHOT}" stroke-width="5" filter="url(#c6)"/>'
            if k == 0:
                sp = [(x + sx * 60 * sc, y - 190 * sc), (x + sx * 250 * sc, y - 330 * sc), (x + sx * 170 * sc, y - 90 * sc)]
                c += f'<polygon points="{P(sp)}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="6" stroke-linejoin="round"/><polygon points="{P([sp[1], sp[2], ((sp[0][0] + sp[2][0]) / 2, (sp[0][1] + sp[2][1]) / 2)])}" fill="#6E3A05" opacity=".4"/>'
        p[name] = c + '</g>'
    # chain of office with an ember stone, and the shadow the head casts on the chest
    ch = f'<ellipse cx="{CX}" cy="1150" rx="210" ry="90" fill="#000" opacity=".6" filter="url(#c16)"/>'
    ch += f'<g filter="url(#cSh)"><path d="M{CX - 300},1190 Q{CX},1400 {CX + 300},1190" fill="none" stroke="{GOLD_INK}" stroke-width="34"/><path d="M{CX - 300},1190 Q{CX},1400 {CX + 300},1190" fill="none" stroke="url(#goldH)" stroke-width="24"/></g>'
    ch += f'<g transform="translate({CX - 256 * .8},{1292 - 136 * .8}) scale(.8)">{gem([(256, 44), (326, 96), (340, 170), (256, 222), (172, 170), (186, 96)], ("#5A0618", "#C22A1C", ORANGE, AMBER, PALE), cx=256, cy=136, seed=21, table=.5)}</g>'
    p["king_chain"] = ch
    heat += f'<circle cx="{CX}" cy="1292" r="130" fill="url(#hot)" opacity=".8"/>'
    p["king_heat"] = heat
    p["king_arm"] = arm()
    # the head layers
    hw = lambda inner, f=None: f'<g transform="{HEAD_T}">' + (f'<g filter="url(#{f})">{inner}</g>' if f else inner) + '</g>'
    p["king_head"] = hw(KP["head"], "shadow") + hw(KP["cracks"])
    p["king_mouth"] = hw(KP["mouth"])
    p["king_jaw"] = hw(KP["jaw"], "shadow")
    p["king_eyes"] = hw(KP["eyes"])
    p["king_eye_flare"] = hw(KP["eye_flare"])
    p["king_crown"] = hw(KP["crown"])
    return p


def arm():
    """Right arm: a gauntlet gripping a tall sceptre. One part, it turns about the fist."""
    X, FY = STAFF_X, 1600
    st = 'stroke="#000" stroke-width="7" stroke-linejoin="round"'
    a = '<g filter="url(#cSh)">'
    # forearm from the elbow up to the wrist
    E, Wr = (X + 190, 1850), (X + 52, 1668)
    dx, dy = Wr[0] - E[0], Wr[1] - E[1]
    d = math.hypot(dx, dy); nx, ny = -dy / d, dx / d
    quad = [(E[0] + nx * 92, E[1] + ny * 92), (Wr[0] + nx * 62, Wr[1] + ny * 62), (Wr[0] - nx * 62, Wr[1] - ny * 62), (E[0] - nx * 92, E[1] - ny * 92)]
    a += f'<polygon points="{P(quad)}" fill="url(#plateR)" {st}/>'
    a += f'<polygon points="{P([quad[0], quad[1], ((quad[1][0] + quad[2][0]) / 2, (quad[1][1] + quad[2][1]) / 2), ((quad[0][0] + quad[3][0]) / 2, (quad[0][1] + quad[3][1]) / 2)])}" fill="#fff" opacity=".07"/>'
    for t, wd in ((.04, 90), (.5, 76), (.93, 64)):
        mx, my = lerp(E[0], Wr[0], t), lerp(E[1], Wr[1], t)
        a += f'<line x1="{mx + nx * wd}" y1="{my + ny * wd}" x2="{mx - nx * wd}" y2="{my - ny * wd}" stroke="{GOLD_INK}" stroke-width="20" stroke-linecap="round"/>'
        a += f'<line x1="{mx + nx * wd}" y1="{my + ny * wd}" x2="{mx - nx * wd}" y2="{my - ny * wd}" stroke="url(#goldD)" stroke-width="12" stroke-linecap="round"/>'
    # staff
    a += f'<rect x="{X - 19}" y="700" width="38" height="{FLOOR - 40 - 700}" rx="10" fill="{GOLD_INK}"/><rect x="{X - 13}" y="700" width="26" height="{FLOOR - 40 - 700}" fill="url(#goldH)"/>'
    a += f'<polygon points="{P([(X - 26, FLOOR - 70), (X + 26, FLOOR - 70), (X + 12, FLOOR - 18), (X, FLOOR), (X - 12, FLOOR - 18)])}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="6" stroke-linejoin="round"/>'
    for y in (860, 1180, 1420, 1790, 2040, 2300, FLOOR - 96):
        a += f'<rect x="{X - 30}" y="{y}" width="60" height="26" rx="10" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="6"/>'
    a += f'<rect x="{X - 22}" y="1446" width="44" height="344" rx="8" fill="url(#obsV)" stroke="{INK}" stroke-width="6"/>'
    for y in range(1460, 1780, 30):
        a += f'<path d="M{X - 22},{y + 14} L{X + 22},{y}" stroke="url(#goldH)" stroke-width="6"/>'
    # back of the hand and the thumb, then four finger plates wrapped over the staff
    a += f'<polygon points="{P([(X + 30, FY - 84), (X + 104, FY - 50), (X + 122, FY + 66), (X + 50, FY + 96), (X + 10, FY + 70)])}" fill="url(#plateR)" {st}/>'
    for i in range(4):
        y = FY - 78 + i * 40
        f = [(X - 66 + i * 3, y + 4), (X - 40, y - 6), (X + 52, y - 2), (X + 62, y + 30), (X - 44, y + 36), (X - 64 + i * 3, y + 28)]
        a += f'<polygon points="{P(f)}" fill="url(#plate)" {st}/>'
        a += f'<polygon points="{P([f[0], f[1], (X - 4, y - 4), (X - 8, y + 12), (X - 60, y + 14)])}" fill="#fff" opacity=".12"/>'
        a += f'<line x1="{X - 34}" y1="{y - 2}" x2="{X - 38}" y2="{y + 34}" stroke="url(#goldD)" stroke-width="7"/>'
    a += f'<polygon points="{P([(X + 70, FY - 20), (X + 30, FY - 96), (X - 30, FY - 108), (X - 44, FY - 84), (X + 6, FY - 66), (X + 40, FY + 4)])}" fill="url(#plate)" {st}/>'
    a += f'<polyline points="{P([(X + 30, FY - 84), (X + 104, FY - 50), (X + 122, FY + 66)])}" fill="none" stroke="url(#goldD)" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/>'
    a += '</g>'
    # head of the sceptre: four prongs cradle a burning stone (the live flame is added by the game)
    s = 1.7
    h = '<g filter="url(#shadow)">'
    h += f'<path d="M216,178 Q256,196 296,178 L286,214 Q256,226 226,214 Z" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round" filter="url(#bevel)"/>'
    for sx in (-1, 1):
        h += (f'<path d="M{256 + sx * 30},186 C{256 + sx * 92},168 {256 + sx * 100},96 {256 + sx * 56},52 C{256 + sx * 70},104 {256 + sx * 58},140 {256 + sx * 14},180 Z" '
              f'fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round" filter="url(#bevel)"/>')
    h += '</g>' + gem(ngon(6, 50, -90, .86, 1.0, 256, 128), ("#5A0618", "#C22A1C", ORANGE, AMBER, PALE), cx=256, cy=128, seed=31, table=.5)
    a += f'<g transform="translate({X - 256 * s},{712 - 220 * s}) scale({s})">{h}</g>'
    return a


ARM_ELBOW = (STAFF_X + 190, 1850)
SHOULDER_L, SHOULDER_R = (CX - 470, 1400), (CX + 470, 1400)
STAFF_FLAME = (STAFF_X, 712 - 220 * 1.7 + 150 * 1.7)       # where the sceptre's fire sits (base of the flame)
ORDER = ["king_dais", "king_wing_l", "king_wing_r", "king_cape", "king_sleeve_l", "king_sleeve_r", "king_torso", "king_tabard", "king_hand", "king_shoulder_l", "king_shoulder_r", "king_chain", "king_heat",
         "crown_flames", "king_head", "king_mouth", "king_jaw", "king_eyes", "king_eye_flare", "king_crown", "king_arm", "staff_flame"]
HEAD_GROUP = ["crown_flames", "king_head", "king_mouth", "king_jaw", "king_eyes", "king_eye_flare", "king_crown"]

REST = {"root.x": 0, "root.y": 0, "root.rotation": 0, "root.scale": 1, "head.rotation": 0, "head.x": 0, "head.y": 0, "jaw.y": 0, "crown.y": 0,
        "shoulders.y": 0, "arm.rotation": 0, "arm.x": 0, "arm.y": 0, "hand.rotation": 0, "hand.x": 0, "hand.y": 0, "cape.skew": 0, "tabard.rotation": 0, "torso.scale": 1, "wings.alpha": 0, "wings.rotation": 0, "eyes.alpha": 1, "flare.alpha": 0,
        "heat.alpha": 0, "flames.scale": 1}

# Poses. "peak" is the pose at its strongest (design units and degrees; a positive angle turns clockwise).
# "loop" entries swing about the rest value: [amount, period in ms]. "keys" entries are [ms, value] and end back at rest.
POSES = {
    "idle": {
        "note": "Always running in the base game: slow breathing, a slight sway of the sceptre, eyes and crown flames flickering.",
        "peak": {"shoulders.y": -8, "head.y": -4, "flames.scale": 1.1},
        "loop": {"shoulders.y": [8, 3800], "head.y": [4, 3800], "arm.rotation": [0.8, 5600], "eyes.alpha": [0.12, 1300], "flames.scale": [0.12, 420]},
    },
    "win_small": {
        "note": "A nod: the head dips, the eyes flare once.",
        "peak": {"head.rotation": 0, "head.y": 16, "flare.alpha": 0.7, "flames.scale": 1.35, "shoulders.y": 6},
        "keys": {"head.y": [[0, 0], [160, 16], [520, 0]], "flare.alpha": [[0, 0], [160, 0.7], [700, 0]], "flames.scale": [[0, 1], [200, 1.35], [800, 1]], "shoulders.y": [[0, 0], [200, 6], [600, 0]]},
    },
    "win_big": {
        "note": "He rears up, throws the head back and roars: jaw open on the fire inside, wings out, sceptre raised and brought down.",
        "peak": {"root.y": -40, "root.scale": 1.05, "head.rotation": -5, "head.y": -26, "jaw.y": 40, "flare.alpha": 1, "heat.alpha": 1, "wings.alpha": 1,
                 "wings.rotation": -10, "flames.scale": 1.9, "shoulders.y": -22, "arm.y": -110, "arm.rotation": -7},
        "keys": {"root.y": [[0, 0], [350, -40], [1900, -40], [2400, 0]], "root.scale": [[0, 1], [350, 1.05], [1900, 1.05], [2400, 1]],
                 "head.rotation": [[0, 0], [350, -5], [1900, -5], [2300, 0]], "head.y": [[0, 0], [350, -26], [1900, -26], [2300, 0]],
                 "jaw.y": [[0, 0], [300, 0], [480, 40], [1800, 34], [2100, 0]], "flare.alpha": [[0, 0], [350, 1], [1900, 1], [2600, 0]],
                 "heat.alpha": [[0, 0], [400, 1], [1900, 1], [2800, 0]], "wings.alpha": [[0, 0], [300, 1], [1900, 1], [2600, 0]],
                 "wings.rotation": [[0, 14], [450, -10], [1900, -6], [2600, 10]], "flames.scale": [[0, 1], [400, 1.9], [1900, 1.7], [2600, 1]],
                 "shoulders.y": [[0, 0], [350, -22], [1900, -22], [2400, 0]], "arm.y": [[0, 0], [400, -110], [1700, -110], [1850, 14], [2100, 0]],
                 "arm.rotation": [[0, 0], [400, -7], [1700, -7], [1850, 0]]},
    },
    "near_miss": {
        "note": "Two bonus symbols are in and a reel is still turning: he leans toward the board and stares, eyes narrowing to a hot line.",
        "peak": {"root.rotation": -7, "root.x": -30, "head.rotation": -9, "head.y": 10, "flare.alpha": 0.55, "flames.scale": 1.3, "arm.rotation": 3},
        "keys": {"root.rotation": [[0, 0], [500, -7]], "root.x": [[0, 0], [500, -30]], "head.rotation": [[0, 0], [600, -9]], "head.y": [[0, 0], [600, 10]],
                 "flare.alpha": [[0, 0], [600, 0.55]], "flames.scale": [[0, 1], [600, 1.3]], "arm.rotation": [[0, 0], [500, 3]]},
        "release": "Hold until the reel stops, then go back to rest over 500 ms (a miss), or straight into 'trigger'.",
    },
    "trigger": {
        "note": "Free spins are won: he strikes the sceptre on the ground, the body heats up and the wings burst out and stay.",
        "peak": {"root.y": -20, "head.rotation": 0, "head.y": -14, "jaw.y": 26, "flare.alpha": 1, "heat.alpha": 1, "wings.alpha": 1, "wings.rotation": -6,
                 "flames.scale": 2.1, "arm.y": 16, "shoulders.y": -14},
        "keys": {"arm.y": [[0, 0], [300, -120], [420, 16], [700, 0]], "root.y": [[0, 0], [300, -20], [460, 6], [800, 0]], "jaw.y": [[0, 0], [420, 26], [1500, 26], [1900, 0]],
                 "flare.alpha": [[0, 0], [420, 1], [1600, 1], [2200, 0.35]], "heat.alpha": [[0, 0], [420, 1], [2200, 0.6]], "wings.alpha": [[0, 0], [420, 0], [700, 1]],
                 "wings.rotation": [[0, 18], [420, 18], [800, -6], [1400, 0]], "flames.scale": [[0, 1], [420, 2.1], [2200, 1.4]]},
    },
    "free_spins": {
        "note": "His standing look for the whole of free spins: wings out and beating slowly, body glowing, hotter eyes, taller crown flames.",
        "peak": {"wings.alpha": 1, "wings.rotation": -4, "heat.alpha": 0.6, "flare.alpha": 0.35, "flames.scale": 1.45, "shoulders.y": -8, "head.y": -4},
        "rest": {"wings.alpha": 1, "heat.alpha": 0.6, "flare.alpha": 0.35, "flames.scale": 1.4},
        "loop": {"wings.rotation": [4, 2600], "shoulders.y": [8, 3000], "head.y": [4, 3000], "heat.alpha": [0.15, 1900], "flames.scale": [0.15, 380], "arm.rotation": [0.8, 5600]},
    },
}


def pose_svg(parts, ch):
    """The whole figure in design units with the given channel values. Mirrors what the game does with the rig."""
    v = dict(REST); v.update(ch)
    rot = lambda a, pv: f'rotate({a} {pv[0]} {pv[1]})'
    g = {}
    wr = PIVOT["king_wing"]
    g["king_wing_r"] = f'<g opacity="{v["wings.alpha"]}" transform="{rot(v["wings.rotation"], wr)}">{parts["king_wing"]}</g>'
    g["king_wing_l"] = f'<g transform="translate({2 * CX},0) scale(-1,1)">{g["king_wing_r"]}</g>'
    g["king_dais"] = parts["king_dais"]
    g["king_cape"] = f'<g transform="translate({PIVOT["king_cape"][0]},{PIVOT["king_cape"][1]}) skewX({v["cape.skew"]}) translate({-PIVOT["king_cape"][0]},{-PIVOT["king_cape"][1]})">{parts["king_cape"]}</g>'
    g["king_torso"] = f'<g transform="translate(0,{FLOOR}) scale(1,{v["torso.scale"]}) translate(0,{-FLOOR})">{parts["king_torso"]}</g>'
    g["king_tabard"] = f'<g transform="{rot(v["tabard.rotation"], PIVOT["king_tabard"])}">{parts["king_tabard"]}</g>'
    he = (HAND_E[0] + v["hand.x"], HAND_E[1] + v["hand.y"])
    g["king_hand"] = f'<g transform="translate({v["hand.x"]},{v["hand.y"]}) {rot(v["hand.rotation"], HAND_E)}">{parts["king_hand"]}</g>'
    a = math.radians(v["arm.rotation"])
    ex, ey = ARM_ELBOW[0] - PIVOT["king_arm"][0], ARM_ELBOW[1] - PIVOT["king_arm"][1]
    re = (PIVOT["king_arm"][0] + v["arm.x"] + ex * math.cos(a) - ey * math.sin(a), PIVOT["king_arm"][1] + v["arm.y"] + ex * math.sin(a) + ey * math.cos(a))
    def sl(sh, el):
        sh = (sh[0], sh[1] + v["shoulders.y"])
        d = math.hypot(el[0] - sh[0], el[1] - sh[1])
        ang = math.degrees(math.atan2(el[1] - sh[1], el[0] - sh[0])) - 90
        px_, py_ = PIVOT["king_sleeve"]
        return f'<g transform="translate({sh[0]},{sh[1]}) rotate({ang}) scale(1,{(d + 40) / SLEEVE_LEN}) translate({-px_},{-py_})">{parts["king_sleeve"]}</g>'
    g["king_sleeve_l"] = sl(SHOULDER_L, he)
    g["king_sleeve_r"] = sl(SHOULDER_R, re)
    for n in ("king_shoulder_l", "king_shoulder_r"):
        g[n] = f'<g transform="translate(0,{v["shoulders.y"]})">{parts[n]}</g>'
    g["king_chain"] = f'<g transform="translate(0,{v["shoulders.y"] * .5})">{parts["king_chain"]}</g>'
    g["king_heat"] = f'<g opacity="{v["heat.alpha"]}" style="mix-blend-mode:screen">{parts["king_heat"]}</g>'
    fs = v["flames.scale"]
    fb = hp(256, 140)
    g["crown_flames"] = f'<g transform="translate(0,{v["crown.y"]}) translate({fb[0]},{fb[1]}) scale({1 + (fs - 1) * .4},{fs}) translate({-fb[0]},{-fb[1]})"><g transform="{HEAD_T}">{KP["flames"]}</g></g>'
    g["king_head"] = parts["king_head"]
    g["king_mouth"] = f'<g transform="translate(0,{v["jaw.y"] * .5})">{parts["king_mouth"]}</g>'
    g["king_jaw"] = f'<g transform="translate(0,{v["jaw.y"]})">{parts["king_jaw"]}</g>'
    g["king_eyes"] = f'<g opacity="{v["eyes.alpha"]}">{parts["king_eyes"]}</g>'
    g["king_eye_flare"] = f'<g opacity="{v["flare.alpha"]}" style="mix-blend-mode:screen">{parts["king_eye_flare"]}</g>'
    g["king_crown"] = f'<g transform="translate(0,{v["crown.y"]})">{parts["king_crown"]}</g>'
    arm_t = f'translate({v["arm.x"]},{v["arm.y"]}) {rot(v["arm.rotation"], PIVOT["king_arm"])}'
    g["king_arm"] = f'<g transform="{arm_t}">{parts["king_arm"]}</g>'
    g["staff_flame"] = f'<g transform="{arm_t}">{flames(STAFF_FLAME[0], STAFF_FLAME[1], 60, 150 * fs, seed=7, licks=3)}</g>'
    out = ""
    head = "".join(g[n] for n in HEAD_GROUP)
    done = False
    for n in ORDER:
        if n in HEAD_GROUP:
            if not done:
                out += f'<g transform="translate(0,{v["head.y"]}) {rot(v["head.rotation"], HEAD_PIVOT)}">{head}</g>'
                done = True
        else:
            out += g[n]
    return (f'<g transform="translate({v["root.x"]},{v["root.y"]}) rotate({v["root.rotation"]} {CX} {BASE}) '
            f'translate({CX},{BASE}) scale({v["root.scale"]}) translate({-CX},{-BASE})">{out}</g>')


def write(name, body, vb=None, px=None):
    x0, y0, w, h = vb or (-OX, 0, VW, VH)
    pw, ph = px or (round(w * K), round(h * K))
    open(os.path.join(OUT, name + ".svg"), "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" width="{pw}" height="{ph}"><defs>{DEFS}{DEFS2}</defs>{body}</svg>')


if __name__ == "__main__":
    parts = build_parts()
    for n, body in parts.items():
        write(n, body)
    for n, pz in POSES.items():
        write("pose_" + n, pose_svg(parts, pz["peak"]), (-OX, -200, VW, VH + 300))
    write("pose_rest", pose_svg(parts, {}), (-OX, -200, VW, VH + 300))
    px = lambda x, y: {"x": round((x + OX) * K, 1), "y": round(y * K, 1)}
    fl = [dict(px(*hp(x, y)), height=round(h * HK * K)) for x, y, h in SY.CROWN_FLAMES]
    rig = {
        "scale": K, "canvas": {"w": round(VW * K), "h": round(VH * K)}, "origin": px(CX, BASE),
        "pivots": {n: px(*pv) for n, pv in PIVOT.items()},
        "head_pivot": px(*HEAD_PIVOT), "crown_flames": fl, "staff_flame": dict(px(*STAFF_FLAME), height=round(150 * K)),
        "order": ORDER, "head_group": HEAD_GROUP, "rest": REST, "poses": POSES,
        "sleeve": {"length": round(SLEEVE_LEN * K), "shoulder_l": px(*SHOULDER_L), "shoulder_r": px(*SHOULDER_R), "elbow_l": px(*HAND_E), "elbow_r": px(*ARM_ELBOW)},
        "floor": px(CX, FLOOR), "staff_foot": px(STAFF_X, FLOOR), "hand_tip": px(HAND_W[0], HAND_W[1] + 200),
    }
    json.dump(rig, open(os.path.join(os.path.dirname(OUT.rstrip("/")), "king_rig.json"), "w"), indent=1)
    print("king written")
