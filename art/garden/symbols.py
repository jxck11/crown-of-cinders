"""The twelve symbols of the cinder garden style, 512 box each. usage: python3 symbols.py <out dir>"""
import math, os, sys, random
from lib import *

C = 256


def poly(n, r, cx=C, cy=C, rot=-math.pi / 2, ry=None):
    ry = ry or r
    return [(cx + math.cos(rot + i * math.tau / n) * r, cy + math.sin(rot + i * math.tau / n) * ry) for i in range(n)]


def gem(outer, col, hi, lo, seed=1, sw=9, ts=.56, tdy=-14, sparkle=((150, 140, 30), (345, 330, 13))):
    """A storybook gem: flat facets toned by which way they face the light, a pale table on top,
    one big highlight and a coloured outline."""
    ox, oy, ow, oh = bbox(outer)
    cx, cy = ox + ow / 2, oy + oh / 2
    table = [(cx + (x - cx) * ts, cy + tdy + (y - cy) * ts) for x, y in outer]
    s = shadow(C, oy + oh + 8, ow * .5, 30, .5)
    n = len(outer)
    c = uid("c")
    body = f'<defs><clipPath id="{c}"><path d="{smooth(outer, True, .2)}"/></clipPath></defs><g clip-path="url(#{c})">'
    body += f'<path d="{smooth(outer, True, .2)}" fill="{col}"/>'
    for i in range(n):
        a, b2 = outer[i], outer[(i + 1) % n]
        ta, tb = table[i], table[(i + 1) % n]
        mx, my = (a[0] + b2[0]) / 2 - cx, (a[1] + b2[1]) / 2 - cy
        L = math.hypot(mx, my) or 1
        t = (mx / L) * -.62 + (my / L) * -.78          # +1 faces the light, -1 faces away
        tone = mix(col, hi, t * .62) if t > 0 else mix(col, lo, -t * .7)
        # the rim point is pushed outwards so the clip, not the facet, makes the edge
        ea = (cx + (a[0] - cx) * 1.2, cy + (a[1] - cy) * 1.2)
        eb = (cx + (b2[0] - cx) * 1.2, cy + (b2[1] - cy) * 1.2)
        body += f'<path d="M{ea[0]:.1f},{ea[1]:.1f} L{eb[0]:.1f},{eb[1]:.1f} L{tb[0]:.1f},{tb[1]:.1f} L{ta[0]:.1f},{ta[1]:.1f}Z" fill="{tone}"/>'
    for i in range(n):
        a, ta = outer[i], table[i]
        body += f'<path d="M{ta[0]:.1f},{ta[1]:.1f} L{a[0]:.1f},{a[1]:.1f}" stroke="{mix(col, hi, .5)}" stroke-width="3.5" opacity=".5" stroke-linecap="round"/>'
    # soft light and shade over the facets, so it reads painted and not cut out
    body += f'<ellipse cx="{ox + ow * .22:.1f}" cy="{oy + oh * .2:.1f}" rx="{ow * .34:.1f}" ry="{oh * .3:.1f}" fill="{hi}" opacity=".38" filter="url(#soft20)"/>'
    body += f'<ellipse cx="{ox + ow * .8:.1f}" cy="{oy + oh * .86:.1f}" rx="{ow * .42:.1f}" ry="{oh * .3:.1f}" fill="{lo}" opacity=".5" filter="url(#soft20)"/>'
    body += '</g>'
    tb = paint(table, mix(col, hi, .45), sw=0, light=mix(hi, "#FFFFFF", .55), dark=col, shade=.35, glow=.6, k=.2)
    tline = f'<path d="{smooth(table, True, .2)}" fill="none" stroke="{mix(hi, "#FFFFFF", .4)}" stroke-width="4.5" opacity=".8" stroke-linejoin="round"/>'
    tx, ty, tw, th = bbox(table)
    hl = (f'<path d="{blob(tx + tw * .3, ty + th * .28, tw * .2, th * .12, 7, .12, seed, -.6)}" fill="#FFFFFF" opacity=".9"/>'
          f'<circle cx="{tx + tw * .56:.1f}" cy="{ty + th * .2:.1f}" r="{tw * .045:.1f}" fill="#FFFFFF" opacity=".85"/>'
          f'<path d="{blob(ox + ow * .74, oy + oh * .8, ow * .12, oh * .04, 6, .15, seed + 2, -.5)}" fill="{hi}" opacity=".75"/>')
    line = f'<path d="{smooth(outer, True, .2)}" fill="none" stroke="{line_of(col, .7)}" stroke-width="{sw}" stroke-linejoin="round"/>'
    sp = "".join(star(x, y, r) for x, y, r in sparkle)
    return s + body + tb + tline + hl + line + sp


def star(cx, cy, r, col="#FFFFFF", op=.95):
    d = f"M{cx},{cy - r} Q{cx + r * .16},{cy - r * .16} {cx + r},{cy} Q{cx + r * .16},{cy + r * .16} {cx},{cy + r} Q{cx - r * .16},{cy + r * .16} {cx - r},{cy} Q{cx - r * .16},{cy - r * .16} {cx},{cy - r}Z"
    return f'<path d="{d}" fill="{col}" opacity="{op}"/>'


def L1():  # Ruby: a round cut
    return gem(poly(8, 170, C, 262, -math.pi / 2 + math.pi / 8), RED1, "#FF9C96", RED0, 1)


def L2():  # Amber: a drop
    outer = [(256, 70), (334, 172), (396, 286), (374, 388), (300, 440), (212, 440), (138, 388), (116, 286), (178, 172)]
    return gem(outer, "#F58A1F", "#FFD27A", "#B34A10", 2, ts=.5, tdy=8, sparkle=((170, 196, 26), (356, 396, 12)))


def L3():  # Topaz: a cushion square
    outer = [(150, 108), (362, 108), (424, 170), (424, 352), (362, 414), (150, 414), (88, 352), (88, 170)]
    return gem(outer, "#F7C52E", "#FFF4B0", "#B8771A", 3, ts=.6, sparkle=((140, 136, 28), (384, 384, 13)))


def L4():  # Garnet: a heart
    outer = [(256, 176), (316, 104), (392, 112), (430, 190), (398, 296), (256, 432), (114, 296), (82, 190), (120, 112), (196, 104)]
    return gem(outer, PINK1, PINK2, PINK0, 4, ts=.52, tdy=-10, sparkle=((132, 140, 26), (372, 356, 12)))


def L5():  # Obsidian: a tall shard
    outer = [(232, 60), (326, 124), (372, 262), (340, 400), (258, 452), (178, 408), (140, 268), (166, 136)]
    return gem(outer, VIO1, VIO2, VIO0, 5, ts=.52, tdy=-6, sparkle=((158, 158, 26), (352, 410, 12)))


def band(d, col, w, hi, lo, dash=None):
    """A thick drawn line with its own outline and a highlight, for rings, shafts and rims."""
    out = f'<path d="{d}" fill="none" stroke="{line_of(col, .66)}" stroke-width="{w + 16}" stroke-linecap="round" stroke-linejoin="round"/>'
    out += f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    out += f'<path d="{d}" fill="none" stroke="{lo}" stroke-width="{w * .42:.1f}" stroke-linecap="round" opacity=".55" transform="translate({w * .14:.1f} {w * .16:.1f})"/>'
    out += f'<path d="{d}" fill="none" stroke="{hi}" stroke-width="{w * .2:.1f}" stroke-linecap="round" opacity=".9" transform="translate({-w * .2:.1f} {-w * .2:.1f})"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>"
    return out


def H4():  # Cinder Ring: a fat gold ring with a green stone that holds a spark
    s = shadow(C, 452, 150, 30, .5)
    ring = "M256,196 C348,196 396,252 396,318 C396,388 336,436 256,436 C176,436 116,388 116,318 C116,252 164,196 256,196Z"
    s += band(ring, GOLD2, 46, GOLD3, GOLD0, "120 500")
    # the setting and the stone
    s += paint([(196, 214), (316, 214), (330, 168), (182, 168)], GOLD1, sw=8, light=GOLD3, dark=GOLD0, k=.15)
    stone = [(256, 54), (318, 84), (342, 142), (316, 196), (256, 214), (196, 196), (170, 142), (194, 84)]
    cx, cy = 256, 134
    g = gem([(x, y) for x, y in stone], GREEN1, GREEN2, GREEN0, 6, sw=8, ts=.56, tdy=-6, sparkle=((176, 70, 22), (338, 190, 10)))
    g = g[g.index("<!--/S-->") + 9:]     # the ring already has a shadow
    s += g
    s += star(256, 128, 20, "#FFFFFF", .9)
    return s


def H3():  # Flame Chalice: teal enamel, gold rim, and a fire in the cup
    from kingparts import flame
    s = shadow(C, 462, 120, 26, .5)
    s += flame(256, 196, 150, 190, 10, 5)
    foot = [(170, 452), (342, 452), (320, 420), (284, 404), (228, 404), (192, 420)]
    s += paint(foot, GOLD2, sw=8, light=GOLD3, dark=GOLD0, k=.3)
    s += paint([(236, 408), (276, 408), (270, 330), (242, 330)], GOLD2, sw=8, light=GOLD3, dark=GOLD0, k=.1)
    s += paint(blob_pts(256, 352, 34, 22, 8, .03, 3), GOLD2, sw=7, light=GOLD3, dark=GOLD0)
    bowl = [(136, 196), (150, 268), (190, 320), (256, 338), (322, 320), (362, 268), (376, 196)]
    inner = ""
    for x in (186, 256, 326):
        inner += paint(blob_pts(x, 262 - abs(x - 256) * .18, 15, 15, 8, .03, x), GOLD2, sw=5, light=GOLD3, dark=GOLD0)
    s += paint(bowl + [(256, 214)], TEAL1, sw=9, light=TEAL2, dark=TEAL0, k=.34, inner=inner, d=smooth(bowl, False, .5) + " Z")
    rim = "M136,196 C136,170 376,170 376,196 C376,222 136,222 136,196Z"
    s += f'<path d="{rim}" fill="{LAVA2}" stroke="{line_of(GOLD1, .66)}" stroke-width="9"/>'
    s += f'<path d="M150,198 C160,216 352,216 362,198" fill="none" stroke="{GOLD2}" stroke-width="12" stroke-linecap="round"/>'
    s += f'<path d="M152,192 C170,176 300,174 330,180" fill="none" stroke="{GOLD3}" stroke-width="5" stroke-linecap="round" opacity=".9"/>'
    s += flame(256, 204, 96, 120, 6, 8, line=False)
    s += spark(176, 250, 12, "#FFFFFF", .8) + star(350, 120, 16) + star(160, 110, 10)
    return s


def H2():  # Burning Sceptre: a violet shaft, gold fittings, and a fire held in a gold cup
    from kingparts import flame
    s = shadow(C, 458, 130, 24, .45)
    g = f'<g transform="rotate(34 256 256)">'
    g += band("M256,470 L256,190", VIO1, 30, VIO2, VIO0)
    for y in (440, 330, 220):
        g += paint(blob_pts(256, y, 30, 15, 8, .03, y), GOLD2, sw=7, light=GOLD3, dark=GOLD0)
    g += paint(blob_pts(256, 478, 26, 22, 8, .03, 2), GOLD2, sw=7, light=GOLD3, dark=GOLD0)
    g += flame(256, 150, 132, 170, 0, 4)
    cup = [(196, 132), (212, 186), (256, 204), (300, 186), (316, 132), (286, 150), (256, 122), (226, 150)]
    g += paint(cup, GOLD2, sw=8, light=GOLD3, dark=GOLD0, k=.25)
    g += paint(blob_pts(256, 164, 15, 13, 8, .03, 6), RED1, sw=5, light=RED2, dark=RED0)
    g += '</g>'
    return s + g + star(118, 300, 16) + star(388, 396, 11)


def H1():  # the Ash King himself
    import kingparts as K
    c = uid("c")
    s = shadow(C, 468, 170, 26, .5)
    s += f'<defs><clipPath id="{c}"><path d="M-40,-60 H640 V470 C640,560 500,620 300,620 C100,620 -40,560 -40,470Z"/></clipPath></defs>'
    body = K.cloak() + K.sleeve(-1, False) + K.sleeve(1, False) + K.collar() + K.head() + K.eye(-1) + K.eye(1) + K.beard() + K.nose() + K.brow(-1) + K.brow(1) + K.crown()
    body = body.replace("<!--S-->", "").replace("<!--/S-->", "")
    s += f'<g transform="translate(24 14) scale(.775)"><g clip-path="url(#{c})">{body}</g></g>'
    return s


def W():  # Wild: a live coal with a face, and the word across it
    from kingparts import flame
    s = shadow(C, 462, 150, 26, .5)
    s += glow(256, 250, 250, LAVA2, .5)
    s += flame(180, 330, 150, 250, -30, 2) + flame(336, 330, 150, 230, 34, 3) + flame(256, 380, 280, 370, 8, 1)
    # the face
    for sx in (-1, 1):
        s += f'<ellipse cx="{256 + sx * 42}" cy="212" rx="17" ry="23" fill="#7A1E12"/><circle cx="{256 + sx * 42 - 5}" cy="204" r="6.5" fill="#FFFFFF"/>'
    s += f'<path d="M232,246 Q256,270 280,246" fill="none" stroke="#7A1E12" stroke-width="8" stroke-linecap="round"/>'
    t = ('<text x="256" y="388" text-anchor="middle" font-family="Titan One" font-size="112" letter-spacing="2" '
         f'stroke="{DEEP}" stroke-width="26" stroke-linejoin="round" fill="{DEEP}">WILD</text>'
         f'<text x="256" y="388" text-anchor="middle" font-family="Titan One" font-size="112" letter-spacing="2" '
         f'stroke="#8A2A10" stroke-width="12" stroke-linejoin="round" fill="#8A2A10">WILD</text>'
         f'<defs>{lin("wildG", [(0, "#FFFFFF"), (.5, LAVA3), (1, GOLD2)])}</defs>'
         '<text x="256" y="388" text-anchor="middle" font-family="Titan One" font-size="112" letter-spacing="2" fill="url(#wildG)">WILD</text>')
    return s + t + star(120, 150, 18) + star(404, 196, 12)


def S():  # Crown: the scatter
    from kingparts import flame
    s = shadow(C, 448, 170, 28, .5)
    s += glow(256, 260, 250, GOLD2, .55)
    s += flame(170, 300, 110, 200, -22, 11) + flame(342, 300, 110, 190, 22, 12) + flame(256, 300, 150, 260, 6, 13)
    band_ = [(112, 400), (92, 200), (164, 274), (204, 134), (256, 250), (308, 134), (348, 274), (420, 200), (400, 400),
             (330, 420), (256, 426), (182, 420)]
    inner = f'<path d="{smooth([(100, 340), (180, 362), (256, 368), (332, 362), (412, 340), (412, 440), (100, 440)], True, .3)}" fill="{GOLD1}" opacity=".9"/>'
    inner += f'<path d="{smooth([(104, 340), (180, 362), (256, 368), (332, 362), (408, 340)], False, .4)}" fill="none" stroke="{GOLD3}" stroke-width="7" opacity=".95"/>'
    s += paint(band_, GOLD2, sw=10, light=GOLD3, dark=GOLD0, inner=inner, k=.2)
    for x, y in ((92, 196), (204, 130), (308, 130), (420, 196)):
        s += paint(blob_pts(x, y, 22, 22, 8, .03, x), GOLD2, sw=8, light=GOLD3, dark=GOLD0) + spark(x - 6, y - 7, 6)
    s += paint(poly(6, 34, 256, 394, 0), RED1, sw=7, light=RED2, dark=RED0, k=.2) + spark(246, 384, 9)
    for x in (166, 346):
        s += paint(blob_pts(x, 392 - 4, 20, 19, 8, .03, x), TEAL1, sw=6, light=TEAL2, dark=TEAL0) + spark(x - 6, 382, 6)
    return s + star(132, 96, 22) + star(396, 110, 14) + star(430, 330, 10)


def P():  # Phoenix: round, bright and pleased with itself
    from kingparts import flame
    s = shadow(C, 470, 150, 22, .45)
    s += glow(256, 250, 256, LAVA2, .5)
    def wing(side):
        w = ""
        for i, (ln, a, col) in enumerate(((210, -62, LAVA0), (196, -40, LAVA1), (170, -18, LAVA2), (138, 4, LAVA3))):
            a = math.radians(a)
            bx, by = 256 + side * 46, 272
            tx, ty = bx + side * math.cos(a) * ln, by + math.sin(a) * ln
            mx, my = (bx + tx) / 2, (by + ty) / 2
            nx, ny = -(ty - by) / ln, (tx - bx) / ln
            wd = 44 - i * 3
            pts = [(bx, by - 20), (mx + nx * wd * side, my + ny * wd * side - 8), (tx, ty), (mx - nx * wd * .6 * side, my - ny * wd * .6 * side + 10), (bx, by + 30)]
            w += paint(pts, col, sw=7, light=mix(col, LAVA3, .5), dark=mix(col, RED0, .5), k=.7, line=line_of(RED0, .5))
        return w
    s += wing(-1) + wing(1)
    for i, (dx, ln, col) in enumerate(((-52, 120, LAVA1), (52, 120, LAVA1), (-22, 150, LAVA2), (22, 150, LAVA2), (0, 170, LAVA3))):   # tail
        pts = [(256 + dx * .3 - 18, 340), (256 + dx * 1.3 - 22, 340 + ln * .6), (256 + dx * 1.5, 340 + ln), (256 + dx * 1.3 + 22, 340 + ln * .6), (256 + dx * .3 + 18, 340)]
        s += paint(pts, col, sw=6, light=LAVA3, dark=LAVA0, k=.7, line=line_of(RED0, .5))
        s += paint(blob_pts(256 + dx * 1.42, 340 + ln * .8, 11, 13, 8, .03, i), TEAL1, sw=4, light=TEAL2, dark=TEAL0)
    s += paint(blob_pts(256, 300, 86, 92, 12, .03, 3), LAVA1, sw=9, light=LAVA2, dark=RED0, line=line_of(RED0, .5))
    s += paint(blob_pts(256, 324, 54, 58, 10, .03, 5), LAVA3, sw=0, light="#FFFFFF", dark=LAVA2, shade=.3)
    s += flame(232, 150, 44, 86, -14, 21) + flame(282, 150, 44, 80, 14, 22) + flame(256, 156, 56, 120, 2, 23)
    s += paint(blob_pts(256, 196, 70, 64, 12, .03, 7), LAVA1, sw=9, light=LAVA2, dark=RED0, line=line_of(RED0, .5))
    for sx in (-1, 1):
        s += f'<ellipse cx="{256 + sx * 28}" cy="192" rx="15" ry="19" fill="{DEEP}"/><circle cx="{256 + sx * 28 - 5}" cy="185" r="6" fill="#FFFFFF"/><circle cx="{256 + sx * 28 + 5}" cy="199" r="2.6" fill="#FFFFFF" opacity=".8"/>'
        s += f'<ellipse cx="{256 + sx * 48}" cy="214" rx="13" ry="8" fill="{RED2}" opacity=".7"/>'
    s += paint([(240, 212), (256, 204), (272, 212), (256, 238)], GOLD2, sw=5, light=GOLD3, dark=GOLD0, k=.4)
    return s + star(108, 150, 18) + star(410, 130, 12)


SYMBOLS = {"L1": L1, "L2": L2, "L3": L3, "L4": L4, "L5": L5, "H1": H1, "H2": H2, "H3": H3, "H4": H4, "W": W, "S": S, "P": P}

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k, f in SYMBOLS.items():
        open(os.path.join(out, k + ".svg"), "w").write(svg(f()))
    print("symbols", len(SYMBOLS))
