"""The fox spirit as a puppet for the side of the board: separate parts on one shared canvas with pivots, plus poses.
The part names and the rig file follow the first theme's figure (king_*), so the game plays both with the same code:
  king_wing = the fan of tails (one side, mirrored for the other)   king_arm = the paw and the lantern pole
  king_chain = the cord and bell at the throat                      king_crown = the brow cord
Writes part SVGs and pose previews to build/king/ and the rig description to build/king_rig.json."""
import json, math, os, sys
from lib import *
import symbols as SY
from poses import REST, POSES

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/king"
os.makedirs(OUT, exist_ok=True)

CX, BASE = 750, 2000
OX, VW, VH = 500, 2500, 2200
K = 0.6
HK, HY = 2.2, 150
HEAD_T = f'translate({CX - 256 * HK},{HY}) scale({HK})'
STAFF_X = CX + 520
hp = lambda x, y: (CX + (x - 256) * HK, HY + y * HK)
W = 16      # ink line at this size

PIVOT = {
    "king_wing": (CX + 120, 1700),
    "king_body": (CX, BASE),
    "king_shoulder_l": (CX - 400, 1330),
    "king_shoulder_r": (CX + 400, 1330),
    "king_chain": (CX, 1190),
    "king_heat": (CX, BASE),
    "king_arm": (STAFF_X, 1600),
    "king_head": (CX, 1120),
    "king_mouth": (CX, 1120),
    "king_jaw": hp(*SY.JAW_HINGE),
    "king_eyes": hp(256, 252),
    "king_eye_flare": hp(256, 252),
    "king_crown": hp(256, 110),
}
HEAD_PIVOT = (CX, 1120)
_, KP = SY.mask_parts()
DEFS2 = "".join([
    rad("kHeat", [(0, TEAL_L, .6), (.5, TEAL, .22), (1, TEAL, 0)]),
    '<filter id="c16" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="16"/></filter>'
    '<filter id="cSh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#04050F" flood-opacity=".6"/></filter>',
])
o = lambda d, fill, sw=W: ol(d, fill, sw)


def build_parts():
    p = {}
    heat = f'<ellipse cx="{CX}" cy="1400" rx="620" ry="380" fill="url(#kHeat)"/>'
    # ---- tails: four on this side, fanned from the base of the spine ----
    t = ""
    px, py = PIVOT["king_wing"]
    for i, (a, ln) in enumerate(((-24, 1180), (-44, 1330), (-64, 1380), (-83, 1300))):
        tip = pol(px, py, ln, a)
        n = (-(tip[1] - py), tip[0] - px)
        d = math.hypot(*n)
        n = (n[0] / d, n[1] / d)
        m = (lerp(px, tip[0], .55), lerp(py, tip[1], .55))
        wd = 210
        body = (f"M{px},{py} C{px + n[0] * 60:.0f},{py + n[1] * 60:.0f} {m[0] + n[0] * wd:.0f},{m[1] + n[1] * wd:.0f} {tip[0]:.0f},{tip[1]:.0f} "
                f"C{m[0] - n[0] * wd:.0f},{m[1] - n[1] * wd:.0f} {px - n[0] * 60:.0f},{py - n[1] * 60:.0f} {px},{py} Z")
        t += o(body, WHITE)
        tm = (lerp(px, tip[0], .72), lerp(py, tip[1], .72))
        t += (f'<clipPath id="tl{i}"><path d="{body}"/></clipPath><g clip-path="url(#tl{i})">'
              f'<circle cx="{tip[0]:.0f}" cy="{tip[1]:.0f}" r="{ln * .26:.0f}" fill="{RED if i % 2 == 0 else TEAL}"/>'
              f'<path d="M{px},{py} L{tm[0]:.0f},{tm[1]:.0f}" stroke="{PAPER_D}" stroke-width="14" stroke-linecap="round"/></g>')
        t += f'<path d="{body}" fill="none" stroke="{INK}" stroke-width="{W}" stroke-linejoin="round"/>'
        heat += f'<circle cx="{tip[0]:.0f}" cy="{tip[1]:.0f}" r="150" fill="url(#hotTeal)" opacity=".7"/>'
    p["king_wing"] = f'<g filter="url(#cSh)">{t}</g>'
    # ---- robe: runs 200 units past the base line so its bottom edge is never seen ----
    b = '<g filter="url(#cSh)">'
    robe = f"M{CX - 170},1060 L{CX - 360},1150 L{CX - 600},1360 L{CX - 720},{VH} L{CX + 720},{VH} L{CX + 600},1360 L{CX + 360},1150 L{CX + 170},1060 Z"
    b += o(robe, NIGHT2)
    b += f'<clipPath id="rb"><path d="{robe}"/></clipPath><g clip-path="url(#rb)">'
    b += f'<path d="M{CX + 200},1040 L{CX + 760},1300 L{CX + 760},{VH} L{CX + 380},{VH} Z" fill="{NIGHT1}"/>'
    b += seigaiha(CX - 760, 1860, 1520, 360, 70, GOLD, NIGHT2, .9)
    b += f'<path d="M{CX - 760},1850 H{CX + 760}" stroke="{INK}" stroke-width="{W}"/>'
    for sx in (-1, 1):
        for fx, top in ((250, 1500), (470, 1600)):
            b += f'<path d="M{CX + sx * fx},{top} Q{CX + sx * (fx + 30)},{(top + 1850) / 2} {CX + sx * (fx + 14)},1850" fill="none" stroke="{INK}" stroke-width="9" opacity=".6"/>'
    b += '</g>'
    # collar: two crossed bands, cream over red
    b += o(f"M{CX - 190},1050 L{CX + 60},1560 L{CX + 150},1500 L{CX - 60},1040 Z", RED)
    b += o(f"M{CX + 190},1050 L{CX - 80},1600 L{CX - 180},1540 L{CX + 60},1040 Z", PAPER)
    # sash
    b += o(f"M{CX - 520},1560 H{CX + 520} L{CX + 560},1740 H{CX - 560} Z", RED)
    b += f'<path d="M{CX - 536},1650 H{CX + 536}" stroke="{GOLD}" stroke-width="18"/>'
    b += o(f"M{CX - 90},1580 h180 v150 h-180 Z", GOLD) + f'<g transform="translate({CX},1655)">{sakura(0, 0, 58, PINK, RED, 9)}</g>'
    p["king_body"] = b + '</g>'
    # ---- shoulders: the wide sleeves, each with a crest ----
    for sx, name in ((-1, "king_shoulder_l"), (1, "king_shoulder_r")):
        x = CX + sx * 400
        sl = smooth([(x - sx * 230, 1150), (x + sx * 40, 1130), (x + sx * 260, 1260), (x + sx * 330, 1560), (x + sx * 150, 1640), (x - sx * 150, 1540), (x - sx * 250, 1330)], k=.8)
        c = '<g filter="url(#cSh)">' + o(sl, NIGHT3 if sx < 0 else NIGHT2)
        c += f'<clipPath id="sl{name}"><path d="{sl}"/></clipPath><g clip-path="url(#sl{name})">'
        c += f'<path d="M{x + sx * 330},1470 L{x + sx * 120},1660 L{x - sx * 200},1560 L{x - sx * 180},1470 L{x + sx * 120},1560 L{x + sx * 320},1400 Z" fill="{RED}" stroke="{INK}" stroke-width="10"/>'
        c += '</g>'
        c += f'<g transform="translate({x + sx * 40},1330)">{circ(0, 0, 74, GOLD, 10)}{sakura(0, 0, 58, WHITE, RED, 7)}</g>'
        p[name] = c + '</g>'
    # ---- the cord and bell at the throat, and the shadow of the head on the chest ----
    ch = f'<ellipse cx="{CX}" cy="1160" rx="230" ry="80" fill="#04050F" opacity=".45" filter="url(#c16)"/>'
    ch += '<g filter="url(#cSh)">' + rope([(CX - 270, 1150), (CX - 130, 1250), (CX, 1280), (CX + 130, 1250), (CX + 270, 1150)], 30)
    ch += f'<g transform="translate({CX - 256 * .62},{1330 - 300 * .62}) scale(.62)">{SY.bell_parts()["bell"]}</g></g>'
    p["king_chain"] = ch
    heat += f'<circle cx="{CX}" cy="1340" r="170" fill="url(#hot)" opacity=".8"/>'
    p["king_heat"] = heat
    p["king_arm"] = arm()
    hw = lambda inner, f=None: f'<g transform="{HEAD_T}">' + (f'<g filter="url(#{f})">{inner}</g>' if f else inner) + '</g>'
    p["king_head"] = hw(KP["head"], "shadow")
    p["king_mouth"] = hw(KP["mouth"])
    p["king_jaw"] = hw(KP["jaw"], "shadow")
    p["king_eyes"] = hw(KP["eyes"])
    p["king_eye_flare"] = hw(KP["eye_flare"])
    p["king_crown"] = hw(KP["crown"])
    return p


LANTERN = (STAFF_X - 150, 900)      # where the lantern hangs (its top)


def arm():
    """Right paw gripping a bamboo pole; a paper lantern hangs from the hook at its top. One part, it turns about the paw."""
    X, FY = STAFF_X, 1600
    a = '<g filter="url(#cSh)">'
    # sleeve end and forearm
    a += o(f"M{X + 250},1900 L{X + 60},1650 L{X + 130},1560 L{X + 360},1780 Z", NIGHT2)
    a += o(f"M{X + 40},1668 L{X + 122},1548 L{X + 172},1590 L{X + 84},1706 Z", RED)
    # pole: bamboo, with joints
    a += f'<rect x="{X - 21}" y="700" width="42" height="{VH - 700}" rx="12" fill="{GREEN}" stroke="{INK}" stroke-width="{W - 4}"/>'
    a += f'<rect x="{X + 3}" y="708" width="10" height="{VH - 716}" fill="{GREEN_D}"/>'
    for y in (860, 1080, 1300, 1790, 2010):
        a += f'<rect x="{X - 27}" y="{y}" width="54" height="18" rx="8" fill="{GREEN_D}" stroke="{INK}" stroke-width="8"/>'
    # the hook and the lantern
    lx, ly = LANTERN
    a += line(f"M{X},720 C{X},640 {lx},650 {lx},{ly - 40}", W) + line(f"M{X},720 C{X},640 {lx},650 {lx},{ly - 40}", 6, GOLD)
    a += f'<g transform="translate({lx - 256 * .78},{ly - 66 * .78 - 40}) scale(.78)">{SY.wild_parts()[1]["plate"]}</g>'
    # paw: three toes over the pole
    a += o(smooth([(X - 70, FY - 70), (X + 70, FY - 84), (X + 120, FY - 10), (X + 96, FY + 80), (X - 40, FY + 96), (X - 84, FY + 20)], k=.8), WHITE)
    for i in range(3):
        y = FY - 52 + i * 46
        a += o(f"M{X - 78},{y} Q{X - 20},{y - 22} {X + 44},{y - 4} Q{X + 60},{y + 20} {X + 40},{y + 36} Q{X - 20},{y + 44} {X - 78},{y + 34} Q{X - 96},{y + 16} {X - 78},{y} Z", WHITE, W - 4)
    a += '</g>'
    return a


STAFF_FLAME = (LANTERN[0], LANTERN[1] - 10)       # a spirit flame burns over the lantern
CROWN_FLAMES = SY.MASK_FLAMES
ORDER = ["king_wing_l", "king_wing_r", "king_body", "king_shoulder_l", "king_shoulder_r", "king_chain", "king_heat",
         "crown_flames", "king_head", "king_mouth", "king_jaw", "king_eyes", "king_eye_flare", "king_crown", "king_arm", "staff_flame"]
HEAD_GROUP = ["crown_flames", "king_head", "king_mouth", "king_jaw", "king_eyes", "king_eye_flare", "king_crown"]


def pose_svg(parts, ch):
    v = dict(REST); v.update(ch)
    rot = lambda a, pv: f'rotate({a} {pv[0]} {pv[1]})'
    g = {}
    g["king_wing_r"] = f'<g opacity="{v["wings.alpha"]}" transform="{rot(v["wings.rotation"], PIVOT["king_wing"])}">{parts["king_wing"]}</g>'
    g["king_wing_l"] = f'<g transform="translate({2 * CX},0) scale(-1,1)">{g["king_wing_r"]}</g>'
    g["king_body"] = parts["king_body"]
    for n in ("king_shoulder_l", "king_shoulder_r"):
        g[n] = f'<g transform="translate(0,{v["shoulders.y"]})">{parts[n]}</g>'
    g["king_chain"] = f'<g transform="translate(0,{v["shoulders.y"] * .5})">{parts["king_chain"]}</g>'
    g["king_heat"] = f'<g opacity="{v["heat.alpha"]}" style="mix-blend-mode:screen">{parts["king_heat"]}</g>'
    fs = v["flames.scale"]
    g["crown_flames"] = "".join(foxfire(*hp(x, y), h * HK * .3, h * HK * fs, .1, sw=0, outline=False) for x, y, h in CROWN_FLAMES)
    g["king_head"] = parts["king_head"]
    g["king_mouth"] = f'<g transform="translate(0,{v["jaw.y"] * .5})">{parts["king_mouth"]}</g>'
    g["king_jaw"] = f'<g transform="translate(0,{v["jaw.y"]})">{parts["king_jaw"]}</g>'
    g["king_eyes"] = f'<g opacity="{v["eyes.alpha"]}">{parts["king_eyes"]}</g>'
    g["king_eye_flare"] = f'<g opacity="{v["flare.alpha"]}" style="mix-blend-mode:screen">{parts["king_eye_flare"]}</g>'
    g["king_crown"] = f'<g transform="translate(0,{v["crown.y"]})">{parts["king_crown"]}</g>'
    arm_t = f'translate(0,{v["arm.y"]}) {rot(v["arm.rotation"], PIVOT["king_arm"])}'
    g["king_arm"] = f'<g transform="{arm_t}">{parts["king_arm"]}</g>'
    g["staff_flame"] = f'<g transform="{arm_t}">{foxfire(STAFF_FLAME[0], STAFF_FLAME[1], 45, 150 * fs, .1, sw=0, outline=False)}</g>'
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


def write(name, body, vb=None, grain=True):
    x0, y0, w, h = vb or (-OX, 0, VW, VH)
    if grain and name not in ("king_heat", "king_eye_flare"):
        body = f'<g filter="url(#grainK)">{body}</g>'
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
        write("pose_" + n, pose_svg(parts, pz["peak"]), (-OX, -200, VW, VH + 200), grain=False)
    write("pose_rest", pose_svg(parts, {}), (-OX, -200, VW, VH + 200), grain=False)
    px = lambda x, y: {"x": round((x + OX) * K, 1), "y": round(y * K, 1)}
    fl = [dict(px(*hp(x, y)), height=round(h * HK * K)) for x, y, h in CROWN_FLAMES]
    rig = {
        "scale": K, "canvas": {"w": round(VW * K), "h": round(VH * K)}, "origin": px(CX, BASE),
        "pivots": {n: px(*pv) for n, pv in PIVOT.items()},
        "head_pivot": px(*HEAD_PIVOT), "crown_flames": fl, "staff_flame": dict(px(*STAFF_FLAME), height=round(150 * K)),
        "order": ORDER, "head_group": HEAD_GROUP, "rest": REST, "poses": POSES,
    }
    json.dump(rig, open(os.path.join(os.path.dirname(OUT.rstrip("/")), "king_rig.json"), "w"), indent=1)
    print("fox written")
