"""The storybook Ash King, drawn as separate parts in one 600 x 780 frame (feet at 300,730).
He is small and round: ash-grey skin, coal-bright eyes, a beard like a puff of smoke, and a crown
with a fire burning inside it. Each function returns one part; whole() stacks them in order."""
import math, random
from lib import *

SKIN, SKIN_L, SKIN_D = "#9A8FA8", "#C9BFD2", "#5E5270"
ROBE, ROBE_L, ROBE_D = "#B3262E", "#E85A48", "#6E1530"
FUR, FUR_L, FUR_D = "#FFF1DA", "#FFFFFF", "#D9BFA6"
IRON, IRON_L, IRON_D = "#4A4660", "#8C88A8", "#26223A"


def puff(cx, cy, r, n=9, seed=0, lobe=.2, sx=1.0, sy=1.0, rot=0.0):
    """A cloud outline: bumps around a circle. Used for the beard, the brows and the fur."""
    pts = []
    for i in range(n * 4):
        a = rot + i / (n * 4) * math.tau
        k = 1 + lobe * (math.cos(a * n) * .5 + .5) - lobe * .5
        pts.append((cx + math.cos(a) * r * k * sx, cy + math.sin(a) * r * k * sy))
    return pts


def flame_pts(cx, by, w, h, lean=0.0, seed=0):
    """A soft flame: fat at the base, one curling tip."""
    r = random.Random(seed)
    j = lambda v: v * (1 + r.uniform(-.06, .06))
    return [(cx, by), (cx - j(w * .5), by - h * .08), (cx - j(w * .56), by - h * .34), (cx - j(w * .3), by - h * .58),
            (cx - w * .16 + lean * .5, by - h * .8), (cx + lean, by - h), (cx + w * .1 + lean * .6, by - h * .74),
            (cx + j(w * .36), by - h * .56), (cx + j(w * .56), by - h * .32), (cx + j(w * .48), by - h * .08)]


def flame(cx, by, w, h, lean=0.0, seed=0, line=True):
    o = flame_pts(cx, by, w, h, lean, seed)
    m = flame_pts(cx + w * .02, by - h * .02, w * .62, h * .66, lean * .6, seed + 1)
    i = flame_pts(cx + w * .03, by - h * .03, w * .32, h * .36, lean * .3, seed + 2)
    s = paint(o, LAVA1, sw=6 if line else 0, light=LAVA2, dark=LAVA0, line=line_of(LAVA0, .45), shade=.25, glow=.3, k=.6)
    s += f'<path d="{smooth(m, True, .6)}" fill="{LAVA2}"/>'
    s += f'<path d="{smooth(i, True, .6)}" fill="{LAVA3}"/>'
    return s


def cloak():
    pts = [(300, 412), (372, 420), (424, 470), (452, 560), (470, 664), (462, 716), (410, 728), (352, 722), (300, 730),
           (248, 722), (190, 728), (138, 716), (130, 664), (148, 560), (176, 470), (228, 420)]
    inner = ""
    # hem band and its ember dots
    hem = [(126, 668), (190, 694), (300, 700), (410, 694), (474, 668), (470, 740), (130, 740)]
    inner += f'<path d="{smooth(hem, True, .3)}" fill="{GOLD1}"/>'
    inner += f'<path d="{smooth([(126, 668), (190, 694), (300, 700), (410, 694), (474, 668)], False, .4)}" fill="none" stroke="{GOLD3}" stroke-width="5" opacity=".8"/>'
    for i, x in enumerate(range(160, 450, 40)):
        inner += f'<circle cx="{x}" cy="{712 - abs(x - 300) * .09:.0f}" r="7" fill="{LAVA1}"/><circle cx="{x - 2}" cy="{710 - abs(x - 300) * .09:.0f}" r="3" fill="{LAVA3}"/>'
    # folds
    for x0, x1 in ((206, 186), (394, 414)):
        inner += f'<path d="M{x0},470 Q{(x0 + x1) / 2},580 {x1},690" stroke="{ROBE_D}" stroke-width="7" fill="none" opacity=".55" stroke-linecap="round"/>'
    return paint(pts, ROBE, sw=8, light=ROBE_L, dark=ROBE_D, inner=inner, k=.5)


def tunic():
    pts = [(300, 430), (356, 446), (384, 540), (392, 640), (370, 704), (300, 716), (230, 704), (208, 640), (216, 540), (244, 446)]
    inner = ""
    inner += f'<rect x="190" y="628" width="220" height="30" fill="{IRON}"/><rect x="190" y="628" width="220" height="8" fill="{IRON_L}" opacity=".6"/>'
    s = paint(pts, "#F3DDB4", sw=7, light="#FFF6DE", dark="#B98F62", inner=inner, k=.5)
    # ember buckle
    s += paint(blob_pts(300, 643, 27, 25, 8, .04, 3), GOLD2, sw=6, light=GOLD3, dark=GOLD0)
    s += paint(blob_pts(300, 643, 13, 12, 8, .05, 4), LAVA1, sw=0, light=LAVA3, dark=LAVA0, glow=.8)
    return s


def boot(side):
    cx = 300 + side * 56
    pts = blob_pts(cx + side * 6, 724, 46, 26, 10, .05, 5 + side)
    s = paint(pts, "#3A2E4C", sw=7, light="#6A5A86", dark="#1E162A")
    s += paint(blob_pts(cx + side * 26, 728, 18, 15, 8, .05, 7), GOLD1, sw=5, light=GOLD3, dark=GOLD0)
    return s


def sleeve(side, hand=True):
    """An arm hanging at rest. side -1 is the viewer's left. Pivot at the shoulder (300+side*118, 468)."""
    sx = 300 + side * 118
    pts = [(sx - side * 34, 452), (sx + side * 22, 458), (sx + side * 52, 520), (sx + side * 56, 580), (sx + side * 20, 602),
           (sx - side * 22, 592), (sx - side * 36, 520)]
    cuff = blob_pts(sx + side * 18, 594, 44, 20, 10, .06, 9)
    s = paint(pts, ROBE, sw=7, light=ROBE_L, dark=ROBE_D, k=.55)
    s += paint(cuff, FUR, sw=6, light=FUR_L, dark=FUR_D, line=line_of(FUR_D, .5))
    if hand:
        s += paint(blob_pts(sx + side * 20, 622, 30, 28, 9, .05, 11), SKIN, sw=6, light=SKIN_L, dark=SKIN_D)
    return s


def poker():
    """The fire iron he tends the garden with. Drawn upright; grip at (300,560), tip at the top."""
    s = f'<path d="M300,740 L300,170" stroke="{IRON_D}" stroke-width="24" stroke-linecap="round"/>'
    s += f'<path d="M300,738 L300,172" stroke="{IRON}" stroke-width="15" stroke-linecap="round"/>'
    s += f'<path d="M296,730 L296,180" stroke="{IRON_L}" stroke-width="4" stroke-linecap="round" opacity=".7"/>'
    # the hook
    s += f'<path d="M300,180 C300,110 372,104 372,160 C372,186 350,196 338,184" fill="none" stroke="{IRON_D}" stroke-width="24" stroke-linecap="round"/>'
    s += f'<path d="M300,180 C300,110 372,104 372,160 C372,186 350,196 338,184" fill="none" stroke="{IRON}" stroke-width="15" stroke-linecap="round"/>'
    s += f'<path d="M300,150 C304,116 366,112 368,158" fill="none" stroke="{LAVA2}" stroke-width="9" stroke-linecap="round" opacity=".95"/>'
    s += f'<path d="M318,128 C336,120 358,128 364,150" fill="none" stroke="{LAVA3}" stroke-width="4" stroke-linecap="round"/>'
    for y in (520, 596):
        s += paint(blob_pts(300, y, 20, 11, 8, .03, y), GOLD2, sw=5, light=GOLD3, dark=GOLD0)
    s += paint(blob_pts(300, 742, 18, 14, 8, .03, 2), GOLD2, sw=5, light=GOLD3, dark=GOLD0)
    return s


def collar():
    s = ""
    for i, (x, y, r) in enumerate([(206, 452, 40), (394, 452, 40), (250, 466, 42), (350, 466, 42), (300, 474, 44)]):
        s += paint(puff(x, y, r, 6, i, .16), FUR, sw=6, light=FUR_L, dark=FUR_D, line=line_of(FUR_D, .5), shade=.4)
    for x, y in ((214, 458), (262, 474), (338, 476), (388, 456), (300, 488)):
        s += f'<ellipse cx="{x}" cy="{y}" rx="6" ry="8" fill="{IRON}" opacity=".8"/>'
    return s


def head():
    pts = [(300, 214), (372, 226), (420, 276), (432, 340), (410, 400), (356, 434), (300, 440), (244, 434), (190, 400),
           (168, 340), (180, 276), (228, 226)]
    inner = ""
    # ember-warm cheeks
    for x in (222, 378):
        inner += f'<ellipse cx="{x}" cy="372" rx="36" ry="24" fill="{LAVA1}" opacity=".5" filter="url(#soft)"/>'
    s = ""
    for side in (-1, 1):   # ears
        s += paint(blob_pts(300 + side * 132, 338, 22, 30, 8, .05, 20 + side), SKIN, sw=7, light=SKIN_L, dark=SKIN_D)
    s += paint(pts, SKIN, sw=8, light=SKIN_L, dark=SKIN_D, inner=inner, k=.5)
    return s


def eye(side, look=(0, 0), open_=1.0):
    cx = 300 + side * 56
    cy = 326
    s = paint(blob_pts(cx, cy, 27, 31 * open_ + 2, 10, .02, 30), "#2A1E36", sw=0, light="#3C2C4C", dark=DEEP, shade=0, glow=0)
    if open_ > .3:
        ix, iy = cx + look[0], cy + look[1] + 2
        s += f'<defs>{rad(uid("e"), [(0, LAVA3), (.55, LAVA2), (1, LAVA1)])}</defs>'
        g = f"e{_last()}"
        s += f'<ellipse cx="{ix}" cy="{iy}" rx="21" ry="{24 * open_:.1f}" fill="url(#{g})"/>'
        s += f'<ellipse cx="{ix}" cy="{iy + 2}" rx="9" ry="{11 * open_:.1f}" fill="#7A1E12"/>'
        s += f'<circle cx="{ix - 9}" cy="{iy - 10}" r="7.5" fill="#FFFFFF"/><circle cx="{ix + 8}" cy="{iy + 9}" r="3.5" fill="#FFFFFF" opacity=".8"/>'
        s += f'<path d="M{cx - 30},{cy - 14} Q{cx},{cy - 44} {cx + 30},{cy - 14} Q{cx},{cy - 26} {cx - 30},{cy - 14}Z" fill="{SKIN_D}"/>'
    return s


def _last():
    import lib
    return lib._uid[0]


def lid(side):
    """A closed eye for the blink: a curved line."""
    cx = 300 + side * 56
    return f'<path d="M{cx - 30},326 Q{cx},350 {cx + 30},326" fill="none" stroke="{SKIN_D}" stroke-width="9" stroke-linecap="round"/>'


def brow(side):
    cx = 300 + side * 60
    pts = rot_pts(puff(cx, 284, 30, 5, 40 + side, .22, 1.4, .56, 0), -.16 * side, cx, 284)
    return paint(pts, FUR, sw=6, light=FUR_L, dark=FUR_D, line=line_of(FUR_D, .5), shade=.35)


def nose():
    s = paint(blob_pts(300, 372, 27, 22, 9, .04, 50), "#B08A9E", sw=6, light="#E6C4D0", dark="#6E4E68")
    s += spark(291, 364, 7, "#FFFFFF", .8)
    return s


def beard():
    s = ""
    # the big puff, then two moustache puffs over it
    big = [(192, 388), (170, 446), (186, 512), (226, 562), (270, 590), (300, 622), (330, 590), (374, 562), (414, 512),
           (430, 446), (408, 388), (356, 404), (300, 410), (244, 404)]
    inner = ""
    for x0, y0, x1, y1 in ((236, 456, 252, 540), (300, 476, 300, 584), (364, 456, 348, 540)):
        inner += f'<path d="M{x0},{y0} Q{(x0 + x1) / 2 - 6},{(y0 + y1) / 2} {x1},{y1}" stroke="{FUR_D}" stroke-width="6" fill="none" stroke-linecap="round" opacity=".7"/>'
    s += paint(big, FUR, sw=8, light=FUR_L, dark=FUR_D, line=line_of(FUR_D, .5), inner=inner, k=.6)
    for side in (-1, 1):
        m = [(300, 392), (300 + side * 40, 384), (300 + side * 92, 398), (300 + side * 118, 430), (300 + side * 96, 438),
             (300 + side * 52, 428), (300 + side * 14, 420)]
        s += paint(m, FUR, sw=7, light=FUR_L, dark=FUR_D, line=line_of(FUR_D, .5), k=.6, shade=.4)
    return s


def crown(flames=True):
    s = ""
    if flames:
        s += flame(226, 236, 84, 176, -26, 1) + flame(378, 236, 80, 160, 24, 2) + flame(300, 240, 120, 250, 10, 3)
    band = [(196, 246), (188, 150), (232, 196), (262, 122), (300, 186), (338, 122), (368, 196), (412, 150), (404, 246),
            (352, 258), (300, 262), (248, 258)]
    inner = f'<path d="{smooth([(192, 214), (250, 228), (300, 232), (350, 228), (408, 214), (408, 262), (192, 262)], True, .3)}" fill="{GOLD1}" opacity=".85"/>'
    inner += f'<path d="{smooth([(194, 214), (250, 228), (300, 232), (350, 228), (406, 214)], False, .4)}" fill="none" stroke="{GOLD3}" stroke-width="5" opacity=".9"/>'
    s += paint(band, GOLD2, sw=8, light=GOLD3, dark=GOLD0, inner=inner, k=.22)
    for x, y in ((188, 148), (262, 120), (338, 120), (412, 148)):
        s += paint(blob_pts(x, y, 15, 15, 8, .03, x), GOLD2, sw=6, light=GOLD3, dark=GOLD0)
    s += paint(blob_pts(300, 240, 21, 17, 8, .03, 61), RED1, sw=5, light=RED2, dark=RED0) + spark(294, 234, 6)
    for x in (238, 362):
        s += paint(blob_pts(x, 240, 13, 12, 8, .03, x), TEAL1, sw=5, light=TEAL2, dark=TEAL0) + spark(x - 4, 236, 4)
    return s


PARTS = [
    ("cloak", cloak), ("boot_l", lambda: boot(-1)), ("boot_r", lambda: boot(1)), ("tunic", tunic),
    ("arm_l", lambda: sleeve(-1)), ("poker", None), ("arm_r", lambda: sleeve(1)), ("collar", collar),
    ("head", head), ("eye_l", lambda: eye(-1)), ("eye_r", lambda: eye(1)), ("beard", beard), ("nose", nose),
    ("brow_l", lambda: brow(-1)), ("brow_r", lambda: brow(1)), ("crown", crown),
]


def whole(look=(0, 0), with_poker=True):
    s = shadow(300, 736, 190, 34, .55)
    s += cloak() + boot(-1) + boot(1) + tunic() + sleeve(-1)
    if with_poker:
        s += f'<g transform="translate(138 34) rotate(4 300 560)">{poker()}</g>'
    s += sleeve(1) + collar() + head() + eye(-1, look) + eye(1, look) + beard() + nose() + brow(-1) + brow(1) + crown()
    return s


if __name__ == "__main__":
    import sys, os
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "king_whole.svg"), "w").write(svg(whole(), 600, 780))
