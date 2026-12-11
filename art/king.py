"""The Ash King as a puppet for the side of the board: separate parts on one shared canvas with pivots, plus poses.
Writes part SVGs and pose previews to build/king/ and the rig description to build/king_rig.json."""
import json, math, os, random, sys
from lib import *
import symbols as SY

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/king"
os.makedirs(OUT, exist_ok=True)

# design units match the cover picture: the figure is centred on CX and its base line is at y 2000
CX, BASE = 750, 2000
OX, VW, VH = 500, 2500, 2200          # canvas: x is shifted by OX so the wings fit
K = 0.6                               # pixels per design unit in the packed parts
HK, HY = 2.2, 118                     # the 512 head art is drawn at this scale, this far down
HEAD_T = f'translate({CX - 256 * HK},{HY}) scale({HK})'
STAFF_X = CX + 500
WING_S = 3.3
WING_DX = 110                         # how far out from the centre line each wing is hung
hp = lambda x, y: (CX + (x - 256) * HK, HY + y * HK)      # a point of the 512 head art in design units

PIVOT = {   # design units
    "king_wing": (CX + WING_DX + 30 * WING_S, 1010),
    "king_body": (CX, BASE),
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


def build_parts():
    R = random.Random(4)
    p = {}
    heat = f'<ellipse cx="{CX}" cy="1330" rx="620" ry="330" fill="url(#kHeat)"/>'
    # wing of fire (the right one; the left is the same picture mirrored)
    w = SY.wing(1, (30, 262), (176, 104), 1.0, (11, 9, 7), arm=False)
    p["king_wing"] = f'<g transform="translate({CX + WING_DX - 256 * WING_S},{1010 - 262 * WING_S}) scale({WING_S})"><g filter="url(#glow)">{w}</g></g>'
    # cloak and high collar; the cloak runs 200 units past the base line so its bottom edge is never seen
    b = '<g filter="url(#cSh)">'
    b += (f'<path d="M{CX - 150},1040 L{CX - 330},1120 L{CX - 640},1330 L{CX - 770},{VH} L{CX + 770},{VH} L{CX + 640},1330 L{CX + 330},1120 L{CX + 150},1040 Z" '
          f'fill="url(#cloak)" stroke="#000" stroke-width="8" stroke-linejoin="round"/>')
    for sx in (-1, 1):   # folds
        for fx, top in ((120, 1420), (330, 1520), (520, 1640)):
            b += f'<path d="M{CX + sx * fx},{top} Q{CX + sx * (fx + 26)},{(top + VH) / 2} {CX + sx * (fx + 10)},{VH}" fill="none" stroke="#000" stroke-width="10" opacity=".55"/>'
            b += f'<path d="M{CX + sx * (fx + 12)},{top + 20} Q{CX + sx * (fx + 38)},{(top + VH) / 2} {CX + sx * (fx + 24)},{VH}" fill="none" stroke="#5A3040" stroke-width="4" opacity=".5"/>'
    for sx in (-1, 1):
        b += (f'<path d="M{CX + sx * 120},1180 L{CX + sx * 330},800 L{CX + sx * 372},1010 L{CX + sx * 300},1230 Z" fill="url(#{"plate" if sx < 0 else "plateR"})" stroke="#000" stroke-width="7" stroke-linejoin="round"/>'
              f'<path d="M{CX + sx * 330},800 L{CX + sx * 372},1010 L{CX + sx * 300},1230" fill="none" stroke="url(#goldD)" stroke-width="9" stroke-linejoin="round"/>')
        heat += f'<path d="M{CX + sx * 330},800 L{CX + sx * 372},1010 L{CX + sx * 300},1230" fill="none" stroke="{ORANGE}" stroke-width="22" opacity=".7" filter="url(#c16)"/>'
    p["king_body"] = b + '</g>'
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
    a += f'<rect x="{X - 19}" y="700" width="38" height="{VH - 700}" rx="10" fill="{GOLD_INK}"/><rect x="{X - 13}" y="700" width="26" height="{VH - 700}" fill="url(#goldH)"/>'
    for y in (860, 1180, 1420, 1790, 2040):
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


STAFF_FLAME = (STAFF_X, 712 - 220 * 1.7 + 150 * 1.7)       # where the sceptre's fire sits (base of the flame)
ORDER = ["king_wing_l", "king_wing_r", "king_body", "king_shoulder_l", "king_shoulder_r", "king_chain", "king_heat",
         "crown_flames", "king_head", "king_mouth", "king_jaw", "king_eyes", "king_eye_flare", "king_crown", "king_arm", "staff_flame"]
HEAD_GROUP = ["crown_flames", "king_head", "king_mouth", "king_jaw", "king_eyes", "king_eye_flare", "king_crown"]

REST = {"root.x": 0, "root.y": 0, "root.rotation": 0, "root.scale": 1, "head.rotation": 0, "head.y": 0, "jaw.y": 0, "crown.y": 0,
        "shoulders.y": 0, "arm.rotation": 0, "arm.y": 0, "wings.alpha": 0, "wings.rotation": 0, "eyes.alpha": 1, "flare.alpha": 0,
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
    g["king_body"] = parts["king_body"]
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
    arm_t = f'translate(0,{v["arm.y"]}) {rot(v["arm.rotation"], PIVOT["king_arm"])}'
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
        write("pose_" + n, pose_svg(parts, pz["peak"]), (-OX, -200, VW, VH + 200))
    write("pose_rest", pose_svg(parts, {}), (-OX, -200, VW, VH + 200))
    px = lambda x, y: {"x": round((x + OX) * K, 1), "y": round(y * K, 1)}
    fl = [dict(px(*hp(x, y)), height=round(h * HK * K)) for x, y, h in SY.CROWN_FLAMES]
    rig = {
        "scale": K, "canvas": {"w": round(VW * K), "h": round(VH * K)}, "origin": px(CX, BASE),
        "pivots": {n: px(*pv) for n, pv in PIVOT.items()},
        "head_pivot": px(*HEAD_PIVOT), "crown_flames": fl, "staff_flame": dict(px(*STAFF_FLAME), height=round(150 * K)),
        "order": ORDER, "head_group": HEAD_GROUP, "rest": REST, "poses": POSES,
    }
    json.dump(rig, open(os.path.join(os.path.dirname(OUT.rstrip("/")), "king_rig.json"), "w"), indent=1)
    print("king written")
