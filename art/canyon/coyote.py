"""The coyote outlaw as a puppet for the side of the board: separate parts on one shared canvas with pivots, plus poses.
The part names and the rig file follow the first theme's figure (king_*), so the game plays every theme with the same code:
  king_wing = the showdown poncho that flares out behind him (one side, mirrored)   king_arm = the paw and the dynamite pole
  king_cape = the tail   king_torso = shirt, vest, jeans and boots   king_tabard = the loot pouch on the belt
  king_hand = the free paw   king_dais = the boardwalk   king_chain = the bandana   king_crown = the hat and brows
Writes part SVGs and pose previews to build/king/ and the rig description to build/king_rig.json."""
import json, math, os, sys
from lib import *
import symbols as SY
from poses import REST, POSES

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/king"
os.makedirs(OUT, exist_ok=True)

CX, BASE = 750, 2000
OX, VW, VH = 500, 2500, 2800
FLOOR = 2650                          # where the boots and the foot of the pole stand
K = 0.6
HK, HY = 1.75, 300                    # the 512 head art is drawn at this scale, this far down
HEAD_T = f'translate({CX - 256 * HK},{HY}) scale({HK})'
STAFF_X = CX + 520
hp = lambda x, y: (CX + (x - 256) * HK, HY + y * HK)
W = 20      # outline at this size

PIVOT = {
    "king_wing": (CX + 120, 1700),
    "king_cape": (CX, 1180),
    "king_torso": (CX, FLOOR),
    "king_tabard": (CX + 150, 1850),
    "king_hand": (CX - 610, 1700),
    "king_sleeve": (CX, 1300),
    "king_dais": (CX, FLOOR),
    "king_shoulder_l": (CX - 400, 1330),
    "king_shoulder_r": (CX + 400, 1330),
    "king_chain": (CX, 1190),
    "king_heat": (CX, BASE),
    "king_arm": (STAFF_X, 1600),
    "king_head": (CX, 1120),
    "king_mouth": (CX, 1120),
    "king_jaw": hp(256, 420),
    "king_eyes": hp(256, 268),
    "king_eye_flare": hp(256, 268),
    "king_crown": hp(256, 150),
}
HEAD_PIVOT = (CX, 1120)
HEAD_FLAMES = []

KP = SY.head_parts()
DEFS2 = "".join([
    rad("kHeat", [(0, GOLD_L, .6), (.5, "#FF7A2A", .24), (1, RED, 0)]),
    '<filter id="c16" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="16"/></filter>'
    '<filter id="cSh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="16" stdDeviation="5" flood-color="#2A0F0C" flood-opacity=".4"/></filter>',
])
c_ = lambda d, base, dark, light=None, sw=W, dx=-40, dy=-30, inside="": cel(d, base, dark, light, sw, dx, dy, inside)
DENIM, DENIM_D, DENIM_L = "#3F6FC4", "#294C92", "#7FA6E8"
LEATHER, LEATHER_D, LEATHER_L = "#7A4326", "#532A18", "#A66A3E"

HAND_E, HAND_W = (CX - 610, 1700), (CX - 586, 1960)
SLEEVE_LEN = 420
SHOULDER_L, SHOULDER_R = (CX - 470, 1400), (CX + 470, 1400)
ARM_ELBOW = (STAFF_X + 190, 1850)
BUNDLE_S = 1.0
BUNDLE = (STAFF_X, 880)              # centre of the dynamite tied to the top of the pole


def paw(x, y, s=1.0, grip=False):
    """A three-fingered paw, pads dark. (x, y) is the wrist centre."""
    b = c_(smooth([(x - 84 * s, y), (x + 84 * s, y), (x + 104 * s, y + 120 * s), (x + 56 * s, y + 214 * s), (x, y + 228 * s), (x - 56 * s, y + 214 * s), (x - 104 * s, y + 120 * s)], k=.8),
           FUR, FUR_D, FUR_L, W - 2, dx=-22, dy=-12)
    for dx in (-34, 34):
        b += line(f"M{x + dx * s},{y + 140 * s} v{70 * s}", 11)
    return b


def build_parts():
    p = {}
    heat = f'<ellipse cx="{CX}" cy="1400" rx="640" ry="400" fill="url(#kHeat)"/>'
    # ---- the showdown poncho: a red blanket thrown wide behind him, gold stars along the hem ----
    px, py = PIVOT["king_wing"]
    pts = [(CX + 60, 1200), (CX + 520, 1220), (CX + 980, 1420), (CX + 1200, 1860), (CX + 1180, 2260), (CX + 1010, 2160), (CX + 900, 2400), (CX + 730, 2230),
           (CX + 600, 2460), (CX + 430, 2270), (CX + 290, 2440), (CX + 140, 2240)]
    ins = ""
    for k in range(3):
        off = 110 + k * 130
        ins += line(smooth([(CX + 100, 1200 + off), (CX + 520, 1240 + off), (CX + 900, 1440 + off), (CX + 1120 - k * 20, 1900 + off * .6)], closed=False), 46, GOLD if k % 2 == 0 else CREAM)
    t = c_(poly_d(pts), RED, RED_D, None, W, dx=-50, dy=-10, inside=ins)
    for x, y in ((CX + 1010, 2090), (CX + 730, 2150), (CX + 430, 2190)):
        t += badge(x, y, 54, sw=9, balls=False)
        heat += f'<circle cx="{x}" cy="{y}" r="150" fill="url(#hot)" opacity=".6"/>'
    p["king_wing"] = f'<g filter="url(#cSh)">{t}</g>'
    # ---- the tail: bushy, cream at the tip; it hangs behind his legs and swings from the neck pivot ----
    tail = smooth([(CX - 120, 1960), (CX - 420, 2060), (CX - 700, 1960), (CX - 880, 1700), (CX - 900, 1440), (CX - 780, 1560), (CX - 640, 1740), (CX - 380, 1800), (CX - 160, 1760)], k=.85)
    c = c_(tail, FUR, FUR_D, FUR_L, W, dx=-30, dy=-36, inside=f'<circle cx="{CX - 900}" cy="1480" r="250" fill="{CREAM}"/>'
           + "".join(line(f"M{x},{y} l-60,-50", 12, FUR_D) for x, y in ((CX - 380, 1960), (CX - 560, 1930), (CX - 700, 1820))))
    p["king_cape"] = f'<g filter="url(#cSh)">{c}</g>'
    # ---- everything between the neck and the floor ----
    b = '<g filter="url(#cSh)">'
    for sx in (-1, 1):
        X = lambda v: CX + sx * v
        boot = (f"M{X(60)},2360 L{X(316)},2360 L{X(322)},2520 Q{X(450)},2546 {X(470)},2612 L{X(470)},{FLOOR} L{X(50)},{FLOOR} Z")
        ins = flat(f"M{X(40)},2340 H{X(340)} V2420 H{X(40)} Z", CREAM) + line(f"M{X(60)},2420 H{X(320)}", 9, INK_S)
        ins += flat(f"M{X(30)},{FLOOR - 36} H{X(480)} V{FLOOR + 10} H{X(30)} Z", LEATHER_D)
        b += c_(boot, CLAY, CLAY_D, CLAY_L, W, dx=-26, dy=-10, inside=ins) + line(f"M{X(56)},{FLOOR - 36} H{X(466)}", 10)
        b += badge(X(190), 2500, 50, sw=8, balls=False)
        leg = poly_d([(X(20), 1800), (X(336), 1800), (X(312), 2380), (X(66), 2380)])
        b += c_(leg, DENIM, DENIM_D, DENIM_L, W, dx=-30, dy=0, inside=line(f"M{X(280)},1840 L{X(262)},2380", 9, DENIM_D) + flat(f"M{X(40)},2310 H{X(340)} V2390 H{X(40)} Z", DENIM_L))
    # the shirt, with the vest over it
    shirt = smooth([(CX - 150, 1050), (CX - 350, 1150), (CX - 400, 1480), (CX - 350, 1860), (CX + 350, 1860), (CX + 400, 1480), (CX + 350, 1150), (CX + 150, 1050)], k=.7)
    ins = "".join(f'<circle cx="{CX}" cy="{y}" r="17" fill="{CREAM_D}" stroke="{INK}" stroke-width="8"/>' for y in (1420, 1540, 1660))
    ins += line(f"M{CX},1240 V1800", 8, CREAM_D)
    b += c_(shirt, CREAM, CREAM_D, None, W, dx=-30, dy=-20, inside=ins)
    for sx in (-1, 1):
        X = lambda v: CX + sx * v
        vest = poly_d([(X(170), 1056), (X(356), 1150), (X(408), 1480), (X(356), 1800), (X(170), 1800), (X(110), 1480)])
        ins = line(f"M{X(190)},1100 L{X(140)},1480 L{X(196)},1790", 9, LEATHER_L)
        ins += "".join(line(f"M{X(250 + k * 46)},1720 v70", 12, LEATHER_L) for k in range(3))
        b += c_(vest, LEATHER, LEATHER_D, None, W, dx=-30 if sx < 0 else -16, dy=-10, inside=ins)
    b += badge(CX - 256, 1340, 62, sw=9)
    # belt and buckle
    b += c_(rrect_d(CX - 362, 1770, 724, 96, 14), LEATHER_D, "#3A1A10", None, W, dx=0, dy=-22)
    for x in (-270, -190, 190, 270):
        b += f'<circle cx="{CX + x}" cy="1818" r="10" fill="{GOLD}"/>'
    b += c_(rrect_d(CX - 92, 1750, 184, 136, 30), GOLD, GOLD_D, GOLD_L, W - 4, dx=-14, dy=-12) + f'<path d="{star_d(CX, 1818, 44)}" fill="{GOLD_D}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
    p["king_torso"] = b + '</g>'
    # ---- the loot pouch that hangs from the belt and swings ----
    tx, ty = PIVOT["king_tabard"]
    t2 = '<g filter="url(#cSh)">' + line(f"M{tx},{ty} v80", 26) + line(f"M{tx},{ty} v80", 10, SAND_D)
    sack = smooth([(tx - 40, ty + 80), (tx + 40, ty + 80), (tx + 130, ty + 200), (tx + 120, ty + 330), (tx, ty + 380), (tx - 120, ty + 330), (tx - 130, ty + 200)], k=.9)
    t2 += c_(sack, SAND, SAND_D, SAND_L, W - 2, dx=-24, dy=-16)
    t2 += text("$", tx, ty + 318, 190, GREEN_D, 0) + '</g>'
    p["king_tabard"] = t2
    # ---- the free arm: rolled cuff, fur forearm, paw; it turns about the elbow ----
    E, Wr = HAND_E, HAND_W
    h = '<g filter="url(#cSh)">'
    h += c_(poly_d([(E[0] - 96, E[1] - 20), (E[0] + 96, E[1] - 20), (Wr[0] + 84, Wr[1] + 10), (Wr[0] - 84, Wr[1] + 10)]), FUR, FUR_D, None, W, dx=-24, dy=0)
    h += c_(rrect_d(E[0] - 124, E[1] - 60, 248, 84, 26), CREAM, CREAM_D, None, W - 2, dx=0, dy=-18)
    h += paw(Wr[0], Wr[1])
    p["king_hand"] = h + '</g>'
    # ---- one shirt sleeve, hanging straight down from the top centre; the game stretches a copy to each elbow ----
    sx_, sy_ = PIVOT["king_sleeve"]
    sl = f"M{sx_ - 104},{sy_} Q{sx_ - 124},{sy_ + SLEEVE_LEN * .5} {sx_ - 100},{sy_ + SLEEVE_LEN} L{sx_ + 100},{sy_ + SLEEVE_LEN} Q{sx_ + 124},{sy_ + SLEEVE_LEN * .5} {sx_ + 104},{sy_} Z"
    p["king_sleeve"] = c_(sl, CREAM, CREAM_D, None, W, dx=-34, dy=0)
    # ---- the boardwalk he stands on, with his shadow; it does not move with him ----
    d = f'<ellipse cx="{CX}" cy="{FLOOR + 130}" rx="800" ry="60" fill="#2A0F0C" opacity=".45" filter="url(#c16)"/>'
    d += plank(CX - 700, FLOOR - 6, 1400, 70, WOOD_L, WOOD, "#DDA36A", sw=W, seed=4, r=14, nails=False)
    d += plank(CX - 640, FLOOR + 60, 1280, 60, WOOD, WOOD_D, WOOD_L, sw=W, seed=7, r=10, nails=False)
    for x in (-560, -200, 200, 560):
        d += f'<circle cx="{CX + x}" cy="{FLOOR + 30}" r="12" fill="{INK}"/>'
    d += f'<ellipse cx="{CX}" cy="{FLOOR + 4}" rx="460" ry="26" fill="#2A0F0C" opacity=".3" filter="url(#c16)"/>'
    p["king_dais"] = d
    # ---- shoulders: the puffed tops of the shirt sleeves ----
    for sx, name in ((-1, "king_shoulder_l"), (1, "king_shoulder_r")):
        x = CX + sx * 400
        sl = smooth([(x - sx * 190, 1150), (x + sx * 20, 1120), (x + sx * 200, 1230), (x + sx * 230, 1470), (x + sx * 90, 1560), (x - sx * 120, 1520), (x - sx * 200, 1340)], k=.85)
        c = '<g filter="url(#cSh)">' + c_(sl, CREAM, CREAM_D, None, W, dx=-30, dy=-24,
                                           inside=line(f"M{x - sx * 120},1500 Q{x + sx * 60},1560 {x + sx * 230},1440", 34, RED) + line(f"M{x - sx * 120},1530 Q{x + sx * 60},1590 {x + sx * 230},1470", 9, INK_S))
        p[name] = c + '</g>'
    # ---- the bandana at the throat, and the shadow of the head on the chest ----
    ch = f'<ellipse cx="{CX}" cy="1150" rx="250" ry="70" fill="#2A0F0C" opacity=".35" filter="url(#c16)"/><g filter="url(#cSh)">'
    ban = poly_d([(CX - 290, 1090), (CX + 290, 1090), (CX + 200, 1240), (CX, 1420), (CX - 200, 1240)])
    dots = "".join(f'<circle cx="{CX + x}" cy="{y}" r="17" fill="{CREAM}"/>' for x, y in ((-170, 1150), (-60, 1180), (60, 1150), (170, 1180), (-100, 1260), (20, 1280), (110, 1250), (0, 1360)))
    ch += c_(ban, RED, RED_D, RED_L, W, dx=-30, dy=-20, inside=dots)
    ch += c_(poly_d([(CX + 250, 1100), (CX + 400, 1060), (CX + 380, 1180)]), RED, RED_D, None, W - 4, dx=-10, dy=-10)
    ch += c_(poly_d([(CX + 250, 1110), (CX + 420, 1200), (CX + 300, 1250)]), RED, RED_D, None, W - 4, dx=-10, dy=-10) + circ(CX + 256, 1120, 34, RED_D, W - 6)
    p["king_chain"] = ch + '</g>'
    heat += f'<circle cx="{CX}" cy="1340" r="190" fill="url(#hot)" opacity=".7"/>'
    p["king_heat"] = heat
    p["king_arm"] = arm()
    hw = lambda inner, f=None: f'<g transform="{HEAD_T}">' + (f'<g filter="url(#{f})">{inner}</g>' if f else inner) + '</g>'
    p["king_head"] = hw(KP["head"], "shadow")
    p["king_mouth"] = hw(KP["mouth"])
    p["king_jaw"] = hw(KP["jaw"], "shadow")
    p["king_eyes"] = hw(KP["eyes"])
    p["king_eye_flare"] = hw(KP["eye_flare"])
    p["king_crown"] = hw(KP["crown"], "shadow")
    return p


def arm():
    """Right paw gripping a pole with a bundle of dynamite lashed to the top. One part, it turns about the paw."""
    X, FY = STAFF_X, 1600
    a = '<g filter="url(#cSh)">'
    a += c_(poly_d([(X + 270, 1900), (X + 50, 1640), (X + 130, 1560), (X + 370, 1790)]), FUR, FUR_D, None, W, dx=-20, dy=-20)
    a += c_(poly_d([(X + 330, 1940), (X + 190, 1800), (X + 300, 1720), (X + 420, 1850)]), CREAM, CREAM_D, None, W - 2, dx=-14, dy=-14)
    a += c_(rrect_d(X - 26, 960, 52, FLOOR - 40 - 960, 14), WOOD, WOOD_D, WOOD_L, W - 4, dx=-14, dy=0)
    a += c_(rrect_d(X - 40, FLOOR - 110, 80, 74, 10), STEEL, STEEL_D, STEEL_L, W - 6, dx=-12, dy=0)
    bx, by = BUNDLE
    a += f'<g transform="translate({bx - 256 * BUNDLE_S},{by - 290 * BUNDLE_S}) scale({BUNDLE_S})">{SY.dynamite_parts()["bell"]}</g>'
    a += rope([(X - 150, by + 150), (X, by + 176), (X + 150, by + 150)], 24)
    # the paw over the pole
    a += c_(smooth([(X - 74, FY - 74), (X + 74, FY - 88), (X + 126, FY - 10), (X + 100, FY + 84), (X - 44, FY + 100), (X - 90, FY + 20)], k=.8), FUR, FUR_D, FUR_L, W - 2, dx=-18, dy=-14)
    for i in range(3):
        y = FY - 54 + i * 48
        a += ol(f"M{X - 82},{y} Q{X - 20},{y - 22} {X + 46},{y - 4} Q{X + 62},{y + 20} {X + 42},{y + 38} Q{X - 20},{y + 46} {X - 82},{y + 36} Q{X - 100},{y + 16} {X - 82},{y} Z", FUR_L, W - 6)
    return a + '</g>'


STAFF_FLAME = (BUNDLE[0] + (SY.FUSE_TIP[0] - 256) * BUNDLE_S, BUNDLE[1] + (SY.FUSE_TIP[1] - 290) * BUNDLE_S + 20)       # the lit fuse
CROWN_FLAMES = HEAD_FLAMES
ORDER = ["king_dais", "king_wing_l", "king_wing_r", "king_cape", "king_sleeve_l", "king_sleeve_r", "king_torso", "king_tabard", "king_hand", "king_shoulder_l", "king_shoulder_r", "king_chain", "king_heat",
         "crown_flames", "king_head", "king_mouth", "king_jaw", "king_eyes", "king_eye_flare", "king_crown", "king_arm", "staff_flame"]
HEAD_GROUP = ["crown_flames", "king_head", "king_mouth", "king_jaw", "king_eyes", "king_eye_flare", "king_crown"]


def pose_svg(parts, ch):
    v = dict(REST); v.update(ch)
    rot = lambda a, pv: f'rotate({a} {pv[0]} {pv[1]})'
    g = {}
    g["king_wing_r"] = f'<g opacity="{v["wings.alpha"]}" transform="{rot(v["wings.rotation"], PIVOT["king_wing"])}">{parts["king_wing"]}</g>'
    g["king_wing_l"] = f'<g transform="translate({2 * CX},0) scale(-1,1)">{g["king_wing_r"]}</g>'
    g["king_dais"] = parts["king_dais"]
    g["king_cape"] = f'<g transform="translate({CX},1180) skewX({-v["cape.skew"]}) translate({-CX},-1180)">{parts["king_cape"]}</g>'
    g["king_torso"] = f'<g transform="translate(0,{FLOOR}) scale(1,{v["torso.scale"]}) translate(0,{-FLOOR})">{parts["king_torso"]}</g>'
    g["king_tabard"] = f'<g transform="{rot(v["tabard.rotation"], PIVOT["king_tabard"])}">{parts["king_tabard"]}</g>'
    g["king_hand"] = f'<g transform="translate({v["hand.x"]},{v["hand.y"]}) {rot(v["hand.rotation"], HAND_E)}">{parts["king_hand"]}</g>'
    def sl(sh, el):
        dd = math.hypot(el[0] - sh[0], el[1] - sh[1])
        ang = math.degrees(math.atan2(el[1] - sh[1], el[0] - sh[0])) - 90
        return f'<g transform="translate({sh[0]},{sh[1] + v["shoulders.y"]}) rotate({ang}) scale(1,{(dd + 40) / SLEEVE_LEN}) translate({-PIVOT["king_sleeve"][0]},{-PIVOT["king_sleeve"][1]})">{parts["king_sleeve"]}</g>'
    g["king_sleeve_l"] = sl(SHOULDER_L, (HAND_E[0] + v["hand.x"], HAND_E[1] + v["hand.y"]))
    g["king_sleeve_r"] = sl(SHOULDER_R, (ARM_ELBOW[0] + v["arm.x"], ARM_ELBOW[1] + v["arm.y"]))
    for n in ("king_shoulder_l", "king_shoulder_r"):
        g[n] = f'<g transform="translate(0,{v["shoulders.y"]})">{parts[n]}</g>'
    g["king_chain"] = f'<g transform="translate(0,{v["shoulders.y"] * .5})">{parts["king_chain"]}</g>'
    g["king_heat"] = f'<g opacity="{v["heat.alpha"]}" style="mix-blend-mode:screen">{parts["king_heat"]}</g>'
    fs = v["flames.scale"]
    g["crown_flames"] = "".join(flame(*hp(x, y), h * HK * .3, h * HK * fs, .1, sw=0, outline=False) for x, y, h in CROWN_FLAMES)
    g["king_head"] = parts["king_head"]
    g["king_mouth"] = f'<g transform="translate(0,{v["jaw.y"] * .5})">{parts["king_mouth"]}</g>'
    g["king_jaw"] = f'<g transform="translate(0,{v["jaw.y"]})">{parts["king_jaw"]}</g>'
    g["king_eyes"] = f'<g opacity="{v["eyes.alpha"]}">{parts["king_eyes"]}</g>'
    g["king_eye_flare"] = f'<g opacity="{v["flare.alpha"]}" style="mix-blend-mode:screen">{parts["king_eye_flare"]}</g>'
    g["king_crown"] = f'<g transform="translate(0,{v["crown.y"]})">{parts["king_crown"]}</g>'
    arm_t = f'translate({v["arm.x"]},{v["arm.y"]}) {rot(v["arm.rotation"], PIVOT["king_arm"])}'
    g["king_arm"] = f'<g transform="{arm_t}">{parts["king_arm"]}</g>'
    g["staff_flame"] = f'<g transform="{arm_t}">{flame(STAFF_FLAME[0], STAFF_FLAME[1], 45, 150 * fs, .1, ("#FF5A2A", GOLD, GOLD_L, WHITE), 0, False)}</g>'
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


def write(name, body, vb=None, grain=False):
    x0, y0, w, h = vb or (-OX, 0, VW, VH)
    gk = ('<filter id="grainK" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".5" numOctaves="2" seed="3" result="n"/>'
          '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 .05  0 0 0 -1.6 .7" result="d"/><feComposite in="d" in2="SourceAlpha" operator="in" result="dd"/>'
          '<feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="dd"/></feMerge></filter>')
    open(os.path.join(OUT, name + ".svg"), "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" width="{round(w * K)}" height="{round(h * K)}"><defs>{DEFS}{DEFS2}{gk}</defs>{body}</svg>')


if __name__ == "__main__":
    parts = build_parts()
    for n, body in parts.items():
        write(n, body)
    for n, pz in POSES.items():
        write("pose_" + n, pose_svg(parts, pz["peak"]), (-OX, -200, VW, VH + 300), grain=False)
    write("pose_rest", pose_svg(parts, {}), (-OX, -200, VW, VH + 300), grain=False)
    px = lambda x, y: {"x": round((x + OX) * K, 1), "y": round(y * K, 1)}
    fl = [dict(px(*hp(x, y)), height=round(h * HK * K)) for x, y, h in CROWN_FLAMES]
    rig = {
        "scale": K, "canvas": {"w": round(VW * K), "h": round(VH * K)}, "origin": px(CX, BASE),
        "pivots": {n: px(*pv) for n, pv in PIVOT.items()},
        "head_pivot": px(*HEAD_PIVOT), "crown_flames": fl, "staff_flame": dict(px(*STAFF_FLAME), height=round(150 * K)),
        "order": ORDER, "head_group": HEAD_GROUP, "rest": REST, "poses": POSES, "crown_fire": False,
        "sleeve": {"length": round(SLEEVE_LEN * K), "shoulder_l": px(*SHOULDER_L), "shoulder_r": px(*SHOULDER_R), "elbow_l": px(*HAND_E), "elbow_r": px(*ARM_ELBOW)},
        "floor": px(CX, FLOOR), "staff_foot": px(STAFF_X, FLOOR), "hand_tip": px(HAND_W[0], HAND_W[1] + 200),
    }
    json.dump(rig, open(os.path.join(os.path.dirname(OUT.rstrip("/")), "king_rig.json"), "w"), indent=1)
    print("coyote written")
