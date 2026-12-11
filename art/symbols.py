"""The 12 Crown of Cinders symbols. Writes one 512x512 SVG per symbol to build/svg/."""
import math, os, random, sys
from lib import *

C = 256
SYMS = {}


def mir(points):
    return [(2 * C - x, y) for x, y in points]


def both(points, fill_l, fill_r, extra=""):
    """A polygon drawn on the left (lit) side and mirrored on the right (shadow) side."""
    return (f'<polygon points="{P(points)}" fill="{fill_l}" {extra}/>'
            f'<polygon points="{P(mir(points))}" fill="{fill_r}" {extra}/>')


def mpath(d_fn, **kw):
    """Draw a path and its mirror image about the centre line."""
    attrs = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items())
    return f'<path d="{d_fn}" {attrs}/><path d="{d_fn}" {attrs} transform="translate({2 * C},0) scale(-1,1)"/>'


# =============================================================================================
# Lows: five ember stones, each a different cut with a coal burning inside
# =============================================================================================
SYMS["L1"] = svg(gem(ngon(6, 196, -90, .93, 1.0), ("#3A0010", "#8A0A22", "#E0203F", "#FF6A7E", "#FFC2CA"), seed=11) + glint(170, 132, 30))
SYMS["L2"] = svg(gem(ngon(10, 190, -90, 1.0, .92), ("#4A1C00", "#A64A04", "#FF8A1A", "#FFBE5A", "#FFE7B0"), seed=5, table=.5) + glint(176, 150, 28))
SYMS["L3"] = svg(gem([(C, 46), (C + 118, 150), (C + 150, 262), (C, 472), (C - 150, 262), (C - 118, 150)],
                     ("#4A3300", "#A67C00", "#FFC81F", "#FFE570", "#FFF8C8"), seed=8, table=.44, cy=250) + glint(182, 140, 28))
SYMS["L4"] = svg(gem([(C - 92, 66), (C + 92, 66), (C + 190, 176), (C + 112, 372), (C, 462), (C - 112, 372), (C - 190, 176)],
                     ("#2A0424", "#6E1258", "#C22E92", "#EE7CC4", "#FFD0EC"), seed=4, table=.46, cy=236) + glint(150, 128, 28))
_obs_cr = cracks([f"M{C - 96},{C - 150} l34,52 l-26,40 l50,44 l-12,58 l30,36", f"M{C - 38},{C - 14} l-58,22 l-22,40", f"M{C + 46},{C + 62} l56,-30 l24,-50"], 5)
SYMS["L5"] = svg(gem([(C - 100, 66), (C + 100, 66), (C + 172, 138), (C + 172, 374), (C + 100, 446), (C - 100, 446), (C - 172, 374), (C - 172, 138)],
                     ("#050408", "#15111C", "#2E2838", "#5E566E", "#A8A0BC"), seed=7, table=.56, mid=.8, fire=False) + _obs_cr + glint(150, 124, 26))

# =============================================================================================
# H4 cinder ring
# =============================================================================================
def ring():
    cy = 322
    d = rad("ringIn", [(0, "#1A0C02"), (.7, "#3E2003"), (1, "#8A5210")], .5, .5, .5)
    g = '<g filter="url(#shadow)">'
    # band: outer ellipse minus inner, drawn as thick stroke with layered highlights
    g += f'<ellipse cx="{C}" cy="{cy}" rx="146" ry="126" fill="none" stroke="{GOLD_INK}" stroke-width="58"/>'
    g += f'<ellipse cx="{C}" cy="{cy}" rx="146" ry="126" fill="none" stroke="url(#goldH)" stroke-width="50"/>'
    g += f'<ellipse cx="{C}" cy="{cy + 6}" rx="134" ry="112" fill="none" stroke="url(#goldDark)" stroke-width="22" opacity=".85"/>'
    g += f'<path d="M{C - 150},{cy - 40} A150,130 0 0 1 {C - 60},{cy - 122}" fill="none" stroke="{WHITEHOT}" stroke-width="9" stroke-linecap="round" opacity=".85"/>'
    g += f'<path d="M{C + 80},{cy + 124} A160,138 0 0 0 {C + 162},{cy + 40}" fill="none" stroke="{AMBER}" stroke-width="7" stroke-linecap="round" opacity=".8"/>'
    # engraved runes round the band
    for a in range(200, 345, 24):
        x = C + 146 * math.cos(math.radians(a)); y = cy + 126 * math.sin(math.radians(a))
        g += f'<rect x="{x - 3}" y="{y - 9}" width="6" height="18" rx="3" fill="#5A2E04" opacity=".75" transform="rotate({a + 90} {x} {y})"/>'
    # setting: claws and collet
    g += f'<path d="M{C - 74},{cy - 96} L{C - 58},{cy - 170} L{C + 58},{cy - 170} L{C + 74},{cy - 96} Q{C},{cy - 74} {C - 74},{cy - 96} Z" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round" filter="url(#bevel)"/>'
    g += '</g>'
    stone = gem([(C, 44), (C + 70, 96), (C + 84, 170), (C, 222), (C - 84, 170), (C - 70, 96)], ("#5A0618", "#C22A1C", ORANGE, AMBER, PALE), cx=C, cy=136, seed=21, table=.5)
    claws = ""
    for sx in (-1, 1):
        claws += f'<path d="M{C + sx * 78},{cy - 150} Q{C + sx * 92},{cy - 196} {C + sx * 62},{cy - 214} Q{C + sx * 70},{cy - 180} {C + sx * 52},{cy - 150} Z" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="4" stroke-linejoin="round"/>'
    glowb = f'<circle cx="{C}" cy="136" r="120" fill="url(#halo)"/>'
    return svg(glowb + g + stone + claws + sparks([(120, 96, 5), (396, 70, 6), (420, 150, 3.5), (96, 170, 3)]) + glint(214, 96, 22), defs=d)

SYMS["H4"] = ring()

# =============================================================================================
# H3 flame chalice
# =============================================================================================
def chalice():
    top = 214
    bowl = (f"M{C - 138},{top} L{C + 138},{top} C{C + 136},{top + 120} {C + 70},{top + 164} {C + 26},{top + 172} "
            f"L{C + 20},{top + 196} Q{C + 44},{top + 206} {C + 20},{top + 218} L{C + 18},{top + 236} "
            f"Q{C + 30},{top + 252} {C + 96},{top + 262} L{C + 104},{top + 282} L{C - 104},{top + 282} L{C - 96},{top + 262} "
            f"Q{C - 30},{top + 252} {C - 18},{top + 236} L{C - 20},{top + 218} Q{C - 44},{top + 206} {C - 20},{top + 196} L{C - 26},{top + 172} "
            f"C{C - 70},{top + 164} {C - 136},{top + 120} {C - 138},{top} Z")
    g = flames(C, top + 6, 86, 220, seed=4, licks=5)
    g += '<g filter="url(#shadow)">'
    g += f'<path d="{bowl}" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="6" stroke-linejoin="round" filter="url(#bevel)"/>'
    # darker lower half of the bowl for volume
    g += f'<path d="M{C - 128},{top + 60} Q{C},{top + 104} {C + 128},{top + 60} C{C + 112},{top + 130} {C + 62},{top + 162} {C + 26},{top + 170} L{C - 26},{top + 170} C{C - 62},{top + 162} {C - 112},{top + 130} {C - 128},{top + 60} Z" fill="#5A2E04" opacity=".38"/>'
    # rim
    g += f'<ellipse cx="{C}" cy="{top}" rx="140" ry="24" fill="#2A1203" stroke="{GOLD_INK}" stroke-width="6"/>'
    g += f'<ellipse cx="{C}" cy="{top}" rx="140" ry="24" fill="none" stroke="url(#goldH)" stroke-width="11"/>'
    g += f'<ellipse cx="{C}" cy="{top + 2}" rx="118" ry="14" fill="url(#hot)"/>'
    # band of gems
    g += f'<path d="M{C - 132},{top + 46} Q{C},{top + 88} {C + 132},{top + 46}" fill="none" stroke="{GOLD_INK}" stroke-width="20"/>'
    g += f'<path d="M{C - 132},{top + 46} Q{C},{top + 88} {C + 132},{top + 46}" fill="none" stroke="url(#goldH)" stroke-width="13"/>'
    for dx, dy, r in ((0, 67, 17), (-70, 60, 12), (70, 60, 12)):
        g += f'<circle cx="{C + dx}" cy="{top + dy}" r="{r + 5}" fill="url(#goldD)" stroke="{GOLD_INK}" stroke-width="3"/><circle cx="{C + dx}" cy="{top + dy}" r="{r}" fill="url(#emberGem)"/><circle cx="{C + dx - r * .3}" cy="{top + dy - r * .35}" r="{r * .28}" fill="#fff" opacity=".9"/>'
    # specular streaks
    g += f'<path d="M{C - 112},{top + 30} C{C - 104},{top + 96} {C - 70},{top + 138} {C - 44},{top + 152}" fill="none" stroke="{WHITEHOT}" stroke-width="10" stroke-linecap="round" opacity=".7"/>'
    g += f'<path d="M{C + 116},{top + 84} C{C + 100},{top + 124} {C + 76},{top + 144} {C + 56},{top + 154}" fill="none" stroke="{AMBER}" stroke-width="6" stroke-linecap="round" opacity=".8"/>'
    g += f'<ellipse cx="{C}" cy="{top + 207}" rx="30" ry="9" fill="{PALE}" opacity=".55"/>'
    g += '</g>'
    # front flames lick over the rim
    g += flames(C - 52, top + 14, 30, 78, seed=9, licks=1) + flames(C + 58, top + 14, 26, 64, seed=12, licks=1)
    g += sparks([(150, 80, 4), (372, 110, 5), (330, 40, 3), (196, 36, 3)])
    return svg(f'<circle cx="{C}" cy="170" r="200" fill="url(#halo)"/>' + g)

SYMS["H3"] = chalice()

# =============================================================================================
# H2 burning sceptre
# =============================================================================================
def sceptre():
    g = '<g filter="url(#shadow)">'
    # shaft (drawn upright, whole thing rotated)
    g += f'<rect x="{C - 15}" y="170" width="30" height="296" rx="10" fill="{GOLD_INK}"/>'
    g += f'<rect x="{C - 11}" y="170" width="22" height="294" rx="8" fill="url(#goldH)"/>'
    # obsidian grip with gold wire
    g += f'<rect x="{C - 16}" y="300" width="32" height="96" rx="8" fill="url(#obsV)" stroke="{INK}" stroke-width="4"/>'
    for y in range(312, 392, 16):
        g += f'<path d="M{C - 16},{y + 8} L{C + 16},{y}" stroke="url(#goldH)" stroke-width="4"/>'
    for y, w in ((286, 44), (398, 44), (236, 36)):
        g += f'<rect x="{C - w / 2}" y="{y}" width="{w}" height="16" rx="7" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="4" filter="url(#bevel)"/>'
    # pommel
    g += f'<path d="M{C - 20},456 L{C + 20},456 L{C + 26},474 L{C},504 L{C - 26},474 Z" fill="url(#goldD)" stroke="{GOLD_INK}" stroke-width="4" stroke-linejoin="round"/>'
    g += f'<circle cx="{C}" cy="476" r="8" fill="url(#emberGem)"/>'
    g += '</g>'
    # head: a crown-like cradle of four prongs holding a burning stone
    head = '<g filter="url(#shadow)">'
    head += f'<path d="M{C - 40},178 Q{C},196 {C + 40},178 L{C + 30},214 Q{C},226 {C - 30},214 Z" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round" filter="url(#bevel)"/>'
    for sx in (-1, 1):
        head += (f'<path d="M{C + sx * 30},186 C{C + sx * 92},168 {C + sx * 100},96 {C + sx * 56},52 C{C + sx * 70},104 {C + sx * 58},140 {C + sx * 14},180 Z" '
                 f'fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round" filter="url(#bevel)"/>')
    head += '</g>'
    stone = gem(ngon(6, 50, -90, .86, 1.0, C, 128), ("#5A0618", "#C22A1C", ORANGE, AMBER, PALE), cx=C, cy=128, seed=31, table=.5)
    fire = flames(C, 150, 66, 132, seed=7, licks=3)
    inner = f'<g transform="translate({C},{C}) rotate(36) scale(1.12) translate({-C},{-C + 14})">{fire}{g}{head}{stone}{glint(C - 26, 104, 16)}</g>'
    return svg(f'<circle cx="340" cy="150" r="190" fill="url(#halo)"/>' + inner + sparks([(120, 110, 4), (440, 280, 4), (200, 60, 3), (424, 60, 3.5)]))

SYMS["H2"] = sceptre()

# =============================================================================================
# H1 Ash King: a crowned mask of ash-grey stone, split by ember cracks, with burning eyes
# =============================================================================================
def ashking_parts():
    """The Ash King's head as layers in the 512 box: defs, then back flames, head, mouth fire, jaw, eyes, eye flare, cracks,
    crown. The jaw hinges at JAW_HINGE; drawn in order they rebuild the symbol."""
    d = "".join([
        lin("stL", [(0, "#DAD5E4"), (.5, "#A6A0B5"), (1, "#6F6880")], 0, 0, .4, 1),
        lin("stR", [(0, "#8A8499"), (.5, "#5C556B"), (1, "#352E42")], 1, 0, .6, 1),
        lin("stLd", [(0, "#8C8699"), (1, "#4A4358")], 0, 0, .3, 1),
        lin("stRd", [(0, "#4A4358"), (1, "#221C2C")], 0, 0, .3, 1),
    ])
    st = f'stroke="{INK}" stroke-width="3" stroke-linejoin="round"'
    # outline of the mask, left half, top to chin
    ol = [(C - 112, 176), (C - 130, 250), (C - 122, 300), (C - 100, 356), (C - 66, 420), (C - 30, 470), (C, 486)]
    upper = ol[:5] + [(C - 34, 384), (C, 398)]
    p = {}
    # ---- head: everything above the jaw ----
    g = f'<polygon points="{P(upper + mir(upper)[::-1])}" fill="{INK}" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
    g += both([(C, 176), (C - 112, 176), (C - 130, 250), (C - 60, 262), (C, 290)], "url(#stL)", "url(#stR)", st)                      # forehead
    g += both([(C - 130, 250), (C - 60, 262), (C, 290), (C, 312), (C - 28, 300), (C - 118, 268)], "#E6E2EE", "#9892A8", st)             # brow
    g += both([(C - 130, 250), (C - 118, 268), (C - 108, 304), (C - 122, 300)], "url(#stLd)", "url(#stRd)", st)                         # temple
    g += both([(C - 122, 300), (C - 108, 304), (C - 40, 324), (C - 30, 344), (C - 100, 356)], "url(#stL)", "url(#stR)", st)             # cheekbone
    g += both([(C - 100, 356), (C - 30, 344), (C - 34, 384), (C - 66, 420)], "url(#stLd)", "url(#stRd)", st)                            # cheek hollow
    g += both([(C, 312), (C - 28, 300), (C - 18, 326), (C - 30, 344), (C - 34, 384), (C, 398)], "#D2CDDD", "#6E677F", st)               # nose
    # eye sockets (dark; the fire is its own layer)
    eye = [(C - 114, 274), (C - 30, 308), (C - 44, 328), (C - 104, 304)]
    g += both(eye, INK, INK, f'stroke="{INK}" stroke-width="7" stroke-linejoin="round"')
    p["head"] = g
    # ---- fire in the mouth, seen when the jaw drops ----
    p["mouth"] = (f'<polygon points="{P([(C - 60, 392), (C + 60, 392), (C + 44, 452), (C - 44, 452)])}" fill="{INK}"/>'
                  f'<polygon points="{P([(C - 50, 398), (C + 50, 398), (C + 36, 446), (C - 36, 446)])}" fill="url(#fireCore)" filter="url(#glowS)"/>')
    # ---- jaw: chin planes and the grille ----
    jo = [(C - 66, 420), (C - 34, 384), (C, 398)]
    low = [(C - 66, 420), (C - 30, 470), (C, 486)]
    j = f'<polygon points="{P(jo + mir(jo)[::-1][1:] + mir(low)[::-1][:-1] + low[::-1])}" fill="{INK}" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
    j += both([(C - 34, 384), (C, 398), (C, 486), (C - 30, 470), (C - 66, 420)], "url(#stL)", "url(#stRd)", st)
    j += f'<polygon points="{P([(C - 40, 410), (C + 40, 410), (C + 26, 462), (C - 26, 462)])}" fill="{INK}"/>'
    j += f'<polygon points="{P([(C - 34, 416), (C + 34, 416), (C + 22, 456), (C - 22, 456)])}" fill="url(#fire)" filter="url(#glowS)"/>'
    for dx in (-24, -8, 8, 24):
        j += f'<line x1="{C + dx}" y1="408" x2="{C + dx * .72}" y2="464" stroke="{INK}" stroke-width="9"/>'
    j += f'<polyline points="{P(ol[4:] + mir(ol[4:])[::-1])}" fill="none" stroke="{ORANGE}" stroke-width="4" stroke-linejoin="round" opacity=".9" filter="url(#glowS)"/>'
    p["jaw"] = j
    # ---- eyes: the fire in the sockets and the wisps off their corners ----
    hot = [(C - 104, 284), (C - 40, 310), (C - 50, 322), (C - 98, 302)]
    e = f'<g filter="url(#glow)">{both(hot, "url(#fireCore)", "url(#fireCore)")}</g>'
    e += both([(C - 86, 294), (C - 52, 308), (C - 58, 315), (C - 84, 302)], WHITEHOT, WHITEHOT)
    for sx in (-1, 1):
        e += f'<g filter="url(#glowS)"><path d="{tongue(C + sx * 110, 284, 14, 70, sx * .55)}" fill="url(#fire)"/><path d="{tongue(C + sx * 110, 282, 7, 40, sx * .45)}" fill="url(#fireCore)"/></g>'
    p["eyes"] = e
    # a hotter flare for wins: drawn with additive blending over the eyes
    fl = ""
    for sx in (-1, 1):
        ex, ey = C + sx * 72, 303
        fl += (f'<ellipse cx="{ex}" cy="{ey}" rx="64" ry="30" fill="url(#hot)" transform="rotate({sx * 20} {ex} {ey})"/>'
               f'<path d="M{ex - 96},{ey - sx * 0} L{ex},{ey - 5} L{ex + 96},{ey} L{ex},{ey + 5} Z" fill="{WHITEHOT}" opacity=".9" transform="rotate({sx * 20} {ex} {ey})" filter="url(#blur4)"/>'
               f'<g filter="url(#glowS)"><path d="{tongue(C + sx * 112, 286, 20, 118, sx * .6)}" fill="url(#fire)"/><path d="{tongue(C + sx * 112, 284, 10, 70, sx * .5)}" fill="url(#fireCore)"/></g>')
    p["eye_flare"] = fl
    p["cracks"] = cracks([f"M{C + 74},{190} l-14,24 l18,20 l-10,20", f"M{C - 86},{362} l22,16 l-6,26", f"M{C - 36},{196} l12,22 l-10,18", f"M{C + 92},{330} l-18,26 l8,22"], 4)
    # ---- crown ----
    crown = '<g filter="url(#shadow)">'
    spikes = [(C - 124, 196), (C - 162, 76), (C - 96, 132), (C - 70, 40), (C - 34, 120), (C, 22), (C + 34, 120), (C + 70, 40), (C + 96, 132), (C + 162, 76), (C + 124, 196)]
    crown += f'<polygon points="{P(spikes)}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="6" stroke-linejoin="round" filter="url(#bevel)"/>'
    for a, tip, b in ((C - 96, (C - 70, 40), C - 34), (C - 34, (C, 22), C + 34), (C + 34, (C + 70, 40), C + 96)):
        crown += f'<polygon points="{P([(tip[0], tip[1] + 10), (b - 4, 124), (b, 190), (tip[0], 190)])}" fill="#6E3A05" opacity=".42"/>'
    crown += f'<polygon points="{P([(C + 158, 86), (C + 124, 190), (C + 100, 190), (C + 100, 136)])}" fill="#6E3A05" opacity=".42"/>'
    crown += f'<polygon points="{P([(C - 156, 92), (C - 104, 138), (C - 108, 190), (C - 122, 190)])}" fill="#fff" opacity=".24"/>'
    crown += f'<path d="M{C - 132},166 Q{C},190 {C + 132},166 L{C + 126},210 Q{C + 60},224 {C + 26},228 L{C},282 L{C - 26},228 Q{C - 60},224 {C - 126},210 Z" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="6" stroke-linejoin="round" filter="url(#bevel)"/>'
    crown += '</g>'
    for dx, r in ((0, 16), (-62, 10), (62, 10), (-104, 7), (104, 7)):
        y = 206 - abs(dx) * .12
        crown += f'<circle cx="{C + dx}" cy="{y}" r="{r + 4}" fill="{GOLD_INK}"/><circle cx="{C + dx}" cy="{y}" r="{r}" fill="url(#emberGem)"/><circle cx="{C + dx - r * .3}" cy="{y - r * .35}" r="{r * .26}" fill="#fff" opacity=".9"/>'
    p["crown"] = crown + glint(C - 72, 62, 20)
    p["flames"] = (flames(C - 100, 140, 26, 84, seed=3, licks=1) + flames(C + 100, 140, 26, 84, seed=5, licks=1)
                   + flames(C - 36, 130, 22, 70, seed=8, licks=1) + flames(C + 36, 130, 22, 70, seed=9, licks=1))
    return d, p


JAW_HINGE = (C, 392)
CROWN_FLAMES = [(C - 100, 140, 84), (C + 100, 140, 84), (C - 36, 130, 70), (C + 36, 130, 70)]   # base x, base y, height


def ashking(raw=False):
    d, p = ashking_parts()
    body = p["flames"] + f'<g filter="url(#shadow)">{p["head"]}{p["jaw"]}</g>' + p["eyes"] + p["cracks"] + p["crown"]
    if raw:  # for the cover: the defs and the art without its halo
        return d, body
    return svg(f'<circle cx="{C}" cy="250" r="236" fill="url(#halo)" opacity=".8"/>' + body, defs=d)

SYMS["H1"] = ashking()

# =============================================================================================
# S Crown scatter: the burning crown
# =============================================================================================
S_T = f'translate({C},{C}) scale(.86) translate({-C},{-C - 14})'
S_FLAMES = [(C, 372 - 30, 330, 5), (C - 150, 372 - 96, 84, 1), (C + 150, 372 - 96, 84, 1)]   # base x, base y, height, licks (inside S_T)


def crown_scatter(parts=False):
    by = 372   # band centre
    back = f'<circle cx="{C}" cy="{C}" r="250" fill="url(#haloGold)"/>'
    back += flames(C, by - 30, 104, 330, seed=2, licks=5, spread=1.0)
    pts = [(C - 172, by - 14), (C - 214, by - 208), (C - 124, by - 112), (C - 92, by - 262), (C - 44, by - 128), (C, by - 300),
           (C + 44, by - 128), (C + 92, by - 262), (C + 124, by - 112), (C + 214, by - 208), (C + 172, by - 14)]
    g = '<g filter="url(#shadow)">'
    # inside back of the crown (seen through the gaps)
    g += f'<path d="M{C - 172},{by - 20} Q{C},{by - 78} {C + 172},{by - 20} L{C + 172},{by + 10} L{C - 172},{by + 10} Z" fill="#4A2403" stroke="{GOLD_INK}" stroke-width="5"/>'
    g += f'<polygon points="{P(pts)}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="7" stroke-linejoin="round" filter="url(#bevel)"/>'
    # facets on the spikes: right half of each in shade
    for (ax, tip, bx) in ((C - 124, (C - 92, by - 262), C - 44), (C - 44, (C, by - 300), C + 44), (C + 44, (C + 92, by - 262), C + 124)):
        g += f'<polygon points="{P([(tip[0], tip[1] + 10), (bx - 5, by - 122), (bx, by - 10), (tip[0], by - 10)])}" fill="#6E3A05" opacity=".40"/>'
        g += f'<polygon points="{P([(tip[0] - 5, tip[1] + 34), (ax + 14, by - 106), (ax + 20, by - 30)])}" fill="#fff" opacity=".24"/>'
    g += f'<polygon points="{P([(C + 208, by - 196), (C + 172, by - 10), (C + 130, by - 10), (C + 128, by - 106)])}" fill="#6E3A05" opacity=".40"/>'
    g += f'<polygon points="{P([(C - 206, by - 190), (C - 132, by - 104), (C - 140, by - 30), (C - 164, by - 30)])}" fill="#fff" opacity=".24"/>'
    # band
    g += f'<path d="M{C - 180},{by - 22} Q{C},{by + 26} {C + 180},{by - 22} L{C + 174},{by + 50} Q{C},{by + 100} {C - 174},{by + 50} Z" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="7" stroke-linejoin="round" filter="url(#bevel)"/>'
    g += f'<path d="M{C - 172},{by - 8} Q{C},{by + 40} {C + 172},{by - 8}" fill="none" stroke="{WHITEHOT}" stroke-width="5" opacity=".7" stroke-linecap="round"/>'
    g += f'<path d="M{C - 170},{by + 40} Q{C},{by + 90} {C + 170},{by + 40}" fill="none" stroke="#5A2E04" stroke-width="5" opacity=".7" stroke-linecap="round"/>'
    # orbs on spike tips
    for x, y, r in ((C - 214, by - 210, 15), (C + 214, by - 210, 15), (C - 92, by - 266, 17), (C + 92, by - 266, 17), (C, by - 306, 20)):
        g += f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#goldD)" stroke="{GOLD_INK}" stroke-width="5"/><circle cx="{x - r * .3}" cy="{y - r * .3}" r="{r * .3}" fill="#fff" opacity=".85"/>'
    g += '</g>'
    # gems on the band
    gems = gem(ngon(4, 38, -90, .8, 1.0, C, by + 36), ("#5A0618", "#C22A1C", ORANGE, AMBER, PALE), cx=C, cy=by + 36, seed=41, table=.5)
    for dx in (-98, 98):
        yy = by + 22
        gems += f'<circle cx="{C + dx}" cy="{yy}" r="21" fill="url(#goldD)" stroke="{GOLD_INK}" stroke-width="4"/><circle cx="{C + dx}" cy="{yy}" r="15" fill="url(#emberGem)"/><circle cx="{C + dx - 5}" cy="{yy - 5}" r="4.5" fill="#fff" opacity=".9"/>'
    for dx in (-150, 150):
        yy = by + 6
        gems += f'<circle cx="{C + dx}" cy="{yy}" r="9" fill="{PINK}" stroke="{GOLD_INK}" stroke-width="3"/>'
    front = flames(C - 150, by - 96, 26, 84, seed=21, licks=1) + flames(C + 150, by - 96, 26, 84, seed=22, licks=1)
    if parts:   # layers for animation: the crown without its fire, and a hot glow for its stones
        hot = f'<circle cx="{C}" cy="{by + 36}" r="70" fill="url(#hot)"/>' + "".join(f'<circle cx="{C + dx}" cy="{by + 22}" r="44" fill="url(#hot)"/>' for dx in (-98, 98))
        hot += f'<path d="M{C - 172},{by - 8} Q{C},{by + 40} {C + 172},{by - 8}" fill="none" stroke="{WHITEHOT}" stroke-width="10" stroke-linecap="round" filter="url(#blur4)"/>'
        return {"halo": f'<circle cx="{C}" cy="{C}" r="250" fill="url(#haloGold)"/>', "crown": g + gems + glint(C - 110, by - 196, 26) + glint(C + 150, by + 6, 14), "hot": hot}
    inner = back + g + gems + front + glint(C - 110, by - 196, 26) + glint(C + 150, by + 6, 14)
    return svg(f'<g transform="{S_T}">{inner}</g>' + sparks([(60, 150, 5), (452, 120, 5), (110, 60, 3.5), (410, 50, 3)]))

SYMS["S"] = crown_scatter()

# =============================================================================================
# W Ash Wild
# =============================================================================================
W_FLAMES = [(C, 196, 150, 5), (C - 176, 420, 70, 1), (C + 176, 420, 70, 1)]


def wild(parts=False):
    d = lin("wildTxt", [(0, WHITEHOT), (.3, YELLOW), (.62, ORANGE), (1, PINK)], 0, 0, 0, 1)
    plate = [(C - 140, 150), (C + 140, 150), (C + 214, 224), (C + 214, 326), (C + 140, 400), (C - 140, 400), (C - 214, 326), (C - 214, 224)]
    inner = [(C + (x - C) * .9, 275 + (y - 275) * .86) for x, y in plate]
    back = f'<circle cx="{C}" cy="{C}" r="250" fill="url(#halo)"/>' + flames(C, 196, 62, 150, seed=6, licks=5, spread=1.25)
    g = '<g filter="url(#shadow)">'
    g += f'<polygon points="{P(plate)}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="7" stroke-linejoin="round" filter="url(#bevel)"/>'
    g += f'<polygon points="{P(inner)}" fill="url(#obs)" stroke="{GOLD_INK}" stroke-width="5" stroke-linejoin="round"/>'
    g += f'<polygon points="{P([inner[7], inner[0], inner[1], (C + 60, 190), (C - 170, 250)])}" fill="#fff" opacity=".07"/>'
    g += '</g>'
    cr = cracks([f"M{C - 186},330 l34,10 l18,28 l40,8", f"M{C + 188},236 l-32,-14 l-20,-30", f"M{C + 140},378 l22,-28"], 3.5)
    txt = (f'<text x="{C}" y="314" text-anchor="middle" font-family="Cinzel Black" font-size="108" letter-spacing="1" fill="{ORANGE}" opacity=".9" filter="url(#blur10)">WILD</text>'
           f'<text x="{C}" y="314" text-anchor="middle" font-family="Cinzel Black" font-size="108" letter-spacing="1" fill="url(#wildTxt)" stroke="#2A0A10" stroke-width="9" paint-order="stroke" stroke-linejoin="round">WILD</text>'
           f'<text x="{C}" y="314" text-anchor="middle" font-family="Cinzel Black" font-size="108" letter-spacing="1" fill="none" stroke="{WHITEHOT}" stroke-width="1.6" opacity=".7">WILD</text>')
    studs = ""
    for x, y in plate:
        px, py = C + (x - C) * .95, 275 + (y - 275) * .93
        studs += f'<circle cx="{px}" cy="{py}" r="8" fill="url(#goldD)" stroke="{GOLD_INK}" stroke-width="3"/>'
    front = flames(C - 176, 420, 26, 70, seed=14, licks=1) + flames(C + 176, 420, 26, 70, seed=15, licks=1)
    if parts:
        t = txt.split('</text>')
        return d, {"halo": f'<circle cx="{C}" cy="{C}" r="250" fill="url(#halo)"/>', "plate": g + cr + studs + glint(C - 160, 176, 20), "text": t[1] + '</text>' + t[2] + '</text>',
                   "hot": t[0].replace('opacity=".9"', '') + '</text>' + t[2].replace('stroke-width="1.6" opacity=".7"', 'stroke-width="4"') + '</text>'}
    return svg(back + g + cr + studs + txt + front + glint(C - 160, 176, 20), defs=d)

SYMS["W"] = wild()

# =============================================================================================
# P Phoenix
# =============================================================================================
def feather(L, W, fill, stroke="#8A1230", sw=2.5, curve=.0):
    """A feather lying along +x from the origin: pointed tip, slight belly."""
    return (f'<path d="M0,0 C{L * .25},{-W * .9} {L * .72},{-W * .75 + curve * W} {L},{curve * W * 2} '
            f'C{L * .7},{W * .55 + curve * W} {L * .25},{W * .8} 0,0 Z" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
            f'<path d="M{L * .08},0 Q{L * .5},{curve * W * .6} {L * .92},{curve * W * 1.8}" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="{sw * .6}" stroke-linecap="round"/>')


def wing(sx, shoulder, wrist, scale=1.0, n=(9, 8, 6), arm=True):
    """One wing: three layers of feathers hung from the arm between shoulder and wrist. sx = 1 right, -1 left."""
    out = ""
    layers = [  # (count, length, width, fill, root shift, angle range)
        (n[0], 170, 30, "url(#fthOuter)", 0.0, (62, -72)),
        (n[1], 118, 26, "url(#fthMid)", 0.0, (58, -64)),
        (n[2], 72, 21, "url(#fthInner)", 0.0, (52, -56)),
    ]
    for cnt, L, W, fill, _, (a0, a1) in layers:
        for i in range(cnt):
            t = i / (cnt - 1)
            x = lerp(shoulder[0], wrist[0], t ** .9)
            y = lerp(shoulder[1], wrist[1], t ** .9)
            ang = lerp(a0, a1, t ** .85)
            ln = L * (0.62 + 0.38 * math.sin(math.pi * (t ** .75) * .92 + .12)) * scale
            out += f'<g transform="translate({C + sx * x:.1f},{y:.1f}) scale({sx},1) rotate({ang:.1f})">{feather(ln, W * scale, fill, curve=-.18)}</g>'
    # arm: a bright leading edge
    if not arm:
        return out
    out += (f'<path d="M{C + sx * shoulder[0]},{shoulder[1] + 6} Q{C + sx * (shoulder[0] + wrist[0]) * .5},{(shoulder[1] + wrist[1]) * .5 - 26 * scale} {C + sx * wrist[0]},{wrist[1]}" '
            f'fill="none" stroke="#8A1230" stroke-width="{22 * scale}" stroke-linecap="round"/>'
            f'<path d="M{C + sx * shoulder[0]},{shoulder[1] + 6} Q{C + sx * (shoulder[0] + wrist[0]) * .5},{(shoulder[1] + wrist[1]) * .5 - 26 * scale} {C + sx * wrist[0]},{wrist[1]}" '
            f'fill="none" stroke="url(#fireCore)" stroke-width="{16 * scale}" stroke-linecap="round"/>')
    return out


PHX_DEFS = "".join([
    lin("fthOuter", [(0, AMBER), (.35, ORANGE), (.75, PINK), (1, "#B0123E")], 0, 0, 1, 0),
    lin("fthMid", [(0, YELLOW), (.5, AMBER), (1, ORANGE)], 0, 0, 1, 0),
    lin("fthInner", [(0, WHITEHOT), (.5, "#FFE27A"), (1, AMBER)], 0, 0, 1, 0),
    lin("tailG", [(0, YELLOW), (.4, ORANGE), (.8, PINK), (1, "#B0123E")], 0, 0, 0, 1),
    lin("bodyG", [(0, WHITEHOT), (.45, "#FFE27A"), (1, AMBER)], 0, 0, .3, 1),
])


def phoenix_parts():
    """Returns dict of svg fragments: tail, wingL, wingR, body (with head)."""
    sh, wr = (26, 262), (168, 120)
    parts = {}
    parts["wingR"] = wing(1, sh, wr)
    parts["wingL"] = wing(-1, sh, wr)
    # tail: five long plumes with curled ends and ember eyes
    tail = ""
    for dx, ln, curl in ((-74, 124, -1), (74, 124, 1), (-38, 160, -1), (38, 160, 1), (0, 186, 0)):
        x0, y0 = C + dx * .22, 318
        x1, y1 = C + dx * 1.35, y0 + ln
        w = 17 if dx else 20
        cx1, cy1 = x0 + dx * .1, y0 + ln * .5
        hook = curl * 34
        d = (f"M{x0 - w},{y0} C{cx1 - w},{cy1} {x1 - w * .6 - hook * .2},{y1 - ln * .3} {x1},{y1} "
             f"C{x1 + hook},{y1 + 16} {x1 + hook * 1.5},{y1 - 20} {x1 + hook * .7},{y1 - 34} "
             f"C{x1 + hook * .6},{y1 - 16} {x1 + w * .4},{y1 - 20} {x1 + w * .5},{y1 - ln * .3} C{cx1 + w},{cy1} {x0 + w},{y0 + 10} {x0 + w},{y0} Z") if dx else \
            (f"M{x0 - w},{y0} C{x0 - w * 1.4},{y0 + ln * .5} {x0 - w * .9},{y1 - 50} {x0},{y1} C{x0 + w * .9},{y1 - 50} {x0 + w * 1.4},{y0 + ln * .5} {x0 + w},{y0} Z")
        tail += f'<path d="{d}" fill="url(#tailG)" stroke="#8A1230" stroke-width="2.5" stroke-linejoin="round"/>'
        ex, ey = (x1 + hook * .2, y1 - 44) if dx else (x0, y1 - 62)
        tail += f'<ellipse cx="{ex}" cy="{ey}" rx="9" ry="13" fill="{WHITEHOT}" stroke="{AMBER}" stroke-width="3" transform="rotate({dx * .25} {ex} {ey})"/>'
        tail += f'<path d="M{x0},{y0 + 14} Q{cx1},{cy1} {ex},{ey - 16}" fill="none" stroke="{PALE}" stroke-opacity=".6" stroke-width="2.5"/>'
    parts["tail"] = tail
    # body: chest teardrop, neck, head in profile looking right, crest
    b = f'<path d="M{C},196 C{C + 50},214 {C + 54},300 {C},352 C{C - 54},300 {C - 50},214 {C},196 Z" fill="url(#bodyG)" stroke="#B8401A" stroke-width="3"/>'
    # chest feather scallops
    for row, (y, cnt, w) in enumerate(((250, 3, 15), (276, 4, 14), (302, 3, 13), (324, 2, 11))):
        for i in range(cnt):
            x = C + (i - (cnt - 1) / 2) * w * 1.5
            b += f'<path d="M{x - w * .7},{y} Q{x},{y + w * 1.3} {x + w * .7},{y}" fill="none" stroke="{ORANGE}" stroke-width="2.5" stroke-linecap="round" opacity=".75"/>'
    # neck and head
    b += f'<path d="M{C - 24},226 C{C - 30},186 {C - 20},150 {C + 4},134 C{C + 34},120 {C + 54},140 {C + 50},160 C{C + 30},160 {C + 26},196 {C + 26},228 Z" fill="url(#bodyG)" stroke="#B8401A" stroke-width="3" stroke-linejoin="round"/>'
    # hooked beak
    b += f'<path d="M{C + 42},136 C{C + 70},134 {C + 92},148 {C + 96},172 C{C + 86},162 {C + 72},162 {C + 62},166 L{C + 46},166 Z" fill="url(#goldD)" stroke="{GOLD_INK}" stroke-width="3" stroke-linejoin="round"/>'
    b += f'<path d="M{C + 48},154 Q{C + 68},152 {C + 84},160" fill="none" stroke="{GOLD_INK}" stroke-width="2" stroke-linecap="round"/>'
    # fierce eye under a dark brow
    b += f'<path d="M{C + 14},142 L{C + 38},147 Q{C + 28},154 {C + 17},150 Z" fill="#3A0A10"/><circle cx="{C + 27}" cy="148" r="2.6" fill="{WHITEHOT}"/>'
    b += f'<path d="M{C + 8},136 L{C + 42},143" stroke="#B8401A" stroke-width="3" stroke-linecap="round"/>'
    # crest plumes
    for ang, ln in ((-150, 70), (-125, 84), (-100, 66)):
        b += f'<g transform="translate({C + 4},{138}) rotate({ang})">{feather(ln, 11, "url(#fthOuter)", curve=.35)}</g>'
    parts["body"] = b
    return parts


P_T = f'translate({C},{C}) scale(.96) translate({-C},{-C - 22})'


def phoenix():
    p = phoenix_parts()
    back = f'<circle cx="{C}" cy="240" r="252" fill="url(#haloGold)"/>'
    g = f'<g transform="translate({C},{C}) scale(.96) translate({-C},{-C - 22})"><g filter="url(#glow)">{p["tail"]}{p["wingL"]}{p["wingR"]}</g><g filter="url(#shadow)">{p["body"]}</g></g>'
    return svg(back + g + sparks([(70, 300, 4), (444, 320, 4), (110, 420, 3), (400, 430, 3.5), (256, 60, 3)]), defs=PHX_DEFS)

SYMS["P"] = phoenix()

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "build/svg"
    os.makedirs(out, exist_ok=True)
    for name, s in SYMS.items():
        open(os.path.join(out, f"{name}.svg"), "w").write(s)
    print("wrote", len(SYMS), "symbols")
