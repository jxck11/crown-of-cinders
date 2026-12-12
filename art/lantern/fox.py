"""The fox spirit as a puppet for the side of the board: separate parts on one shared canvas with pivots, plus poses.
The part names and the rig file follow the first theme's figure (king_*), so the game plays both with the same code:
  king_wing = the fan of tails (one side, mirrored for the other)   king_arm = the paw and the lantern pole
  king_cape = the cloak   king_torso = robe to the floor   king_tabard = the sash cloth   king_hand = the free paw   king_dais = the stand
  king_chain = the cord and bell at the throat                      king_crown = the brow cord
Writes part SVGs and pose previews to build/king/ and the rig description to build/king_rig.json."""
import json, math, os, sys
from lib import *
import symbols as SY
from poses import REST, POSES

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/king"
os.makedirs(OUT, exist_ok=True)

CX, BASE = 750, 2000
OX, VW, VH = 500, 2500, 2800
FLOOR = 2650                          # where the feet and the foot of the pole stand
K = 0.6
HK, HY = 1.75, 300                    # the 512 head art is drawn at this scale, this far down
HEAD_T = f'translate({CX - 256 * HK},{HY}) scale({HK})'
STAFF_X = CX + 520
hp = lambda x, y: (CX + (x - 256) * HK, HY + y * HK)
W = 16      # ink line at this size

PIVOT = {
    "king_wing": (CX + 120, 1700),
    "king_cape": (CX, 1180),
    "king_torso": (CX, FLOOR),
    "king_tabard": (CX, 1836),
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
    "king_eyes": hp(256, 285),
    "king_eye_flare": hp(256, 285),
    "king_crown": hp(256, 150),
}
HEAD_PIVOT = (CX, 1120)
C = 256
HEAD_FLAMES = [(C - 146, 44, 84), (C + 146, 44, 84)]      # foxfire over the ear tips: base x, base y, height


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


KP = head_parts()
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
    # ---- the cloak behind: indigo, a red lining showing at the edges, a wave hem ----
    cp = [(CX - 150, 1040), (CX - 330, 1120), (CX - 640, 1330), (CX - 700, 1900), (CX - 760, 2440), (CX - 520, 2520), (CX - 260, 2470), (CX, 2530),
          (CX + 260, 2470), (CX + 520, 2520), (CX + 760, 2440), (CX + 700, 1900), (CX + 640, 1330), (CX + 330, 1120), (CX + 150, 1040)]
    cd = "M" + " L".join(f"{x},{y}" for x, y in cp) + " Z"
    c = '<g filter="url(#cSh)">' + o(cd, RED_D)
    c += f'<clipPath id="cpc"><path d="{cd}"/></clipPath><g clip-path="url(#cpc)">' + seigaiha(CX - 800, 2250, 1600, 320, 64, RED, RED_D, .9)
    for sx in (-1, 1):
        for fx, top in ((430, 1500), (560, 1420), (660, 1560)):
            c += f'<path d="M{CX + sx * fx},{top} Q{CX + sx * (fx + 30)},{(top + 2400) / 2} {CX + sx * (fx + 16)},2400" fill="none" stroke="{INK}" stroke-width="9" opacity=".5"/>'
    c += '</g></g>'
    p["king_cape"] = c
    # ---- everything between the neck and the floor: robe, collar, sash, skirt and sandals ----
    b = '<g filter="url(#cSh)">'
    for sx in (-1, 1):   # sandals and white socks under the hem
        b += o(f"M{CX + sx * 60},2540 L{CX + sx * 250},2540 Q{CX + sx * 340},2570 {CX + sx * 336},{FLOOR - 26} L{CX + sx * 50},{FLOOR - 26} Z", WHITE)
        b += o(f"M{CX + sx * 30},{FLOOR - 30} h{sx * 330} v34 h{-sx * 330} Z", "#5A3A2A", W - 4)
        b += line(f"M{CX + sx * 150},2548 L{CX + sx * 200},{FLOOR - 30} M{CX + sx * 150},2548 L{CX + sx * 90},{FLOOR - 30}", 14, RED)
    robe = f"M{CX - 170},1060 L{CX - 360},1150 L{CX - 400},1420 L{CX - 330},1700 L{CX - 300},2100 L{CX - 366},2590 L{CX + 366},2590 L{CX + 300},2100 L{CX + 330},1700 L{CX + 400},1420 L{CX + 360},1150 L{CX + 170},1060 Z"
    b += o(robe, NIGHT2)
    b += f'<clipPath id="rb"><path d="{robe}"/></clipPath><g clip-path="url(#rb)">'
    b += f'<path d="M{CX + 120},1040 L{CX + 460},1200 L{CX + 460},2600 L{CX + 150},2600 Z" fill="{NIGHT1}"/>'
    b += seigaiha(CX - 420, 2330, 840, 280, 60, GOLD, NIGHT2, .95)
    b += f'<path d="M{CX - 420},2322 H{CX + 420}" stroke="{INK}" stroke-width="{W}"/>'
    for fx in (-210, -80, 70, 200):
        b += f'<path d="M{CX + fx},1850 Q{CX + fx * 1.12},2100 {CX + fx * 1.2},2322" fill="none" stroke="{INK}" stroke-width="9" opacity=".55"/>'
    b += '</g>'
    b += o(f"M{CX - 70},1010 h140 v120 h-140 Z", WHITE)
    b += o(f"M{CX - 190},1050 L{CX + 60},1560 L{CX + 150},1500 L{CX - 60},1040 Z", RED)
    b += o(f"M{CX + 190},1050 L{CX - 80},1600 L{CX - 180},1540 L{CX + 60},1040 Z", PAPER)
    b += o(f"M{CX - 340},1620 H{CX + 340} L{CX + 318},1840 H{CX - 318} Z", RED)
    b += f'<path d="M{CX - 330},1730 H{CX + 330}" stroke="{GOLD}" stroke-width="18"/>'
    b += o(f"M{CX - 90},1650 h180 v160 h-180 Z", GOLD) + f'<g transform="translate({CX},1730)">{sakura(0, 0, 60, PINK, RED, 9)}</g>'
    p["king_torso"] = b + '</g>'
    # ---- the cloth that hangs from the sash, with the bell crest; it swings from the sash ----
    tb = [(CX - 124, 1830), (CX + 124, 1830), (CX + 140, 2330), (CX, 2440), (CX - 140, 2330)]
    t2 = '<g filter="url(#cSh)">' + o("M" + " L".join(f"{x},{y}" for x, y in tb) + " Z", PAPER)
    t2 += f'<polygon points="{P([(CX - 98, 1856), (CX + 98, 1856), (CX + 112, 2318), (CX, 2404), (CX - 112, 2318)])}" fill="none" stroke="{RED}" stroke-width="9" stroke-linejoin="round"/>'
    t2 += f'<g transform="translate({CX - 256 * .5},{2090 - 280 * .5}) scale(.5)">{SY.bell_parts()["bell"]}</g>'
    t2 += circ(CX, 2440, 18, GOLD, 8) + '</g>'
    p["king_tabard"] = t2
    # ---- the free arm: a sleeve cuff and a white paw, hanging at the side; it turns about the elbow ----
    E, Wr = HAND_E, HAND_W
    h = '<g filter="url(#cSh)">'
    h += o(f"M{E[0] - 104},{E[1] - 20} L{E[0] + 104},{E[1] - 20} L{Wr[0] + 120},{Wr[1] - 10} L{Wr[0] - 120},{Wr[1] - 10} Z", NIGHT3)
    h += o(f"M{Wr[0] - 128},{Wr[1] - 40} h256 v46 h-256 Z", RED)
    h += o(smooth([(Wr[0] - 76, Wr[1]), (Wr[0] + 76, Wr[1]), (Wr[0] + 92, Wr[1] + 110), (Wr[0] + 50, Wr[1] + 196), (Wr[0], Wr[1] + 210), (Wr[0] - 50, Wr[1] + 196), (Wr[0] - 92, Wr[1] + 110)], k=.8), WHITE)
    for dx in (-30, 30):
        h += line(f"M{Wr[0] + dx},{Wr[1] + 130} v62", 9)
    h += circ(Wr[0], Wr[1] + 96, 26, PINK, 8)
    p["king_hand"] = h + '</g>'
    # ---- one sleeve, hanging straight down from the top centre; the game stretches a copy to each elbow ----
    sx_, sy_ = PIVOT["king_sleeve"]
    p["king_sleeve"] = (o(f"M{sx_ - 100},{sy_} Q{sx_ - 118},{sy_ + SLEEVE_LEN * .5} {sx_ - 92},{sy_ + SLEEVE_LEN} L{sx_ + 92},{sy_ + SLEEVE_LEN} Q{sx_ + 118},{sy_ + SLEEVE_LEN * .5} {sx_ + 100},{sy_} Z", NIGHT2)
                        + f'<path d="M{sx_ + 30},{sy_ + 30} Q{sx_ + 44},{sy_ + SLEEVE_LEN * .5} {sx_ + 34},{sy_ + SLEEVE_LEN - 20}" fill="none" stroke="{INK}" stroke-width="9" opacity=".5"/>')
    # ---- the low lacquered stand he is on, with his shadow; it does not move with him ----
    d = f'<ellipse cx="{CX}" cy="{FLOOR + 96}" rx="760" ry="70" fill="#04050F" opacity=".5" filter="url(#c16)"/>'
    d += f'<path d="M{CX - 660},{FLOOR} v70 a660,78 0 0 0 1320,0 v-70 Z" fill="{RED_D}" stroke="{INK}" stroke-width="{W}" stroke-linejoin="round"/>'
    d += f'<ellipse cx="{CX}" cy="{FLOOR}" rx="660" ry="78" fill="{RED}" stroke="{INK}" stroke-width="{W}"/>'
    d += f'<ellipse cx="{CX}" cy="{FLOOR}" rx="600" ry="62" fill="none" stroke="{GOLD}" stroke-width="10"/>'
    d += f'<ellipse cx="{CX}" cy="{FLOOR + 6}" rx="420" ry="40" fill="#04050F" opacity=".35" filter="url(#c16)"/>'
    p["king_dais"] = d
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


HAND_E, HAND_W = (CX - 610, 1700), (CX - 586, 1960)
SLEEVE_LEN = 420
SHOULDER_L, SHOULDER_R = (CX - 470, 1400), (CX + 470, 1400)
ARM_ELBOW = (STAFF_X + 190, 1850)
LANTERN = (STAFF_X + 150, 900)      # where the lantern hangs (its top)


def arm():
    """Right paw gripping a bamboo pole; a paper lantern hangs from the hook at its top. One part, it turns about the paw."""
    X, FY = STAFF_X, 1600
    a = '<g filter="url(#cSh)">'
    # sleeve end and forearm
    a += o(f"M{X + 250},1900 L{X + 60},1650 L{X + 130},1560 L{X + 360},1780 Z", NIGHT2)
    a += o(f"M{X + 40},1668 L{X + 122},1548 L{X + 172},1590 L{X + 84},1706 Z", RED)
    # pole: bamboo, with joints
    a += f'<rect x="{X - 21}" y="700" width="42" height="{FLOOR - 40 - 700}" rx="12" fill="{GREEN}" stroke="{INK}" stroke-width="{W - 4}"/>'
    a += f'<rect x="{X + 3}" y="708" width="10" height="{FLOOR - 56 - 700}" fill="{GREEN_D}"/>'
    for y in (860, 1080, 1300, 1790, 2040, 2300, FLOOR - 96):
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
    g["crown_flames"] = "".join(foxfire(*hp(x, y), h * HK * .3, h * HK * fs, .1, sw=0, outline=False) for x, y, h in CROWN_FLAMES)
    g["king_head"] = parts["king_head"]
    g["king_mouth"] = f'<g transform="translate(0,{v["jaw.y"] * .5})">{parts["king_mouth"]}</g>'
    g["king_jaw"] = f'<g transform="translate(0,{v["jaw.y"]})">{parts["king_jaw"]}</g>'
    g["king_eyes"] = f'<g opacity="{v["eyes.alpha"]}">{parts["king_eyes"]}</g>'
    g["king_eye_flare"] = f'<g opacity="{v["flare.alpha"]}" style="mix-blend-mode:screen">{parts["king_eye_flare"]}</g>'
    g["king_crown"] = f'<g transform="translate(0,{v["crown.y"]})">{parts["king_crown"]}</g>'
    arm_t = f'translate({v["arm.x"]},{v["arm.y"]}) {rot(v["arm.rotation"], PIVOT["king_arm"])}'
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
        write("pose_" + n, pose_svg(parts, pz["peak"]), (-OX, -200, VW, VH + 300), grain=False)
    write("pose_rest", pose_svg(parts, {}), (-OX, -200, VW, VH + 300), grain=False)
    px = lambda x, y: {"x": round((x + OX) * K, 1), "y": round(y * K, 1)}
    fl = [dict(px(*hp(x, y)), height=round(h * HK * K)) for x, y, h in CROWN_FLAMES]
    rig = {
        "scale": K, "canvas": {"w": round(VW * K), "h": round(VH * K)}, "origin": px(CX, BASE),
        "pivots": {n: px(*pv) for n, pv in PIVOT.items()},
        "head_pivot": px(*HEAD_PIVOT), "crown_flames": fl, "staff_flame": dict(px(*STAFF_FLAME), height=round(150 * K)),
        "order": ORDER, "head_group": HEAD_GROUP, "rest": REST, "poses": POSES,
        "sleeve": {"length": round(SLEEVE_LEN * K), "shoulder_l": px(*SHOULDER_L), "shoulder_r": px(*SHOULDER_R), "elbow_l": px(*HAND_E), "elbow_r": px(*ARM_ELBOW)},
        "floor": px(CX, FLOOR), "staff_foot": px(STAFF_X, FLOOR), "hand_tip": px(HAND_W[0], HAND_W[1] + 200),
    }
    json.dump(rig, open(os.path.join(os.path.dirname(OUT.rstrip("/")), "king_rig.json"), "w"), indent=1)
    print("fox written")
