"""Chunky drawn lettering made from a font's own outlines, so every letter can bounce and tilt
on its own and carry an outline, a graded fill and a highlight like the rest of the art."""
import os, math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
_fonts = {}


def font(name="titanone-TitanOne-Regular.ttf"):
    if name not in _fonts:
        _fonts[name] = TTFont(os.path.join(HERE, "fonts", name))
    return _fonts[name]


def glyphs(text, size, fname="titanone-TitanOne-Regular.ttf", spacing=0.0):
    """[(path d at origin, advance)] for each character, y down, baseline at 0."""
    f = font(fname)
    gs = f.getGlyphSet()
    cmap = f.getBestCmap()
    k = size / f["head"].unitsPerEm
    out = []
    for ch in text:
        gn = cmap.get(ord(ch))
        if gn is None:
            out.append(("", size * .3))
            continue
        pen = SVGPathPen(gs)
        gs[gn].draw(TransformPen(pen, (k, 0, 0, -k, 0, 0)))
        out.append((pen.getCommands(), gs[gn].width * k + spacing))
    return out


def width(text, size, fname="titanone-TitanOne-Regular.ttf", spacing=0.0):
    return sum(a for _, a in glyphs(text, size, fname, spacing)) - spacing


def title(text, cx, y, size, top=CREAM, mid=GOLD2, bot=LAVA1, edge="#7A2414", deep=DEEP, bounce=.05, tilt=3.0,
          spacing=0.0, arc=0.0, fname="titanone-TitanOne-Regular.ttf", seed=0, shadow_op=.5):
    """A line of fat letters: deep outline, coloured inner outline, graded fill, and a pale band
    across the top of each letter. Letters rise and tilt alternately."""
    gl = glyphs(text, size, fname, spacing)
    total = sum(a for _, a in gl) - spacing
    x = cx - total / 2
    g = uid("t")
    defs = f'<defs>{lin(g, [(0, top), (.45, mid), (1, bot)], 0, y - size * .74, 0, y + size * .04, "userSpaceOnUse")}</defs>'
    layers = ["", "", "", ""]
    for i, (d, adv) in enumerate(gl):
        if d:
            t = (x + adv / 2 - cx) / max(1, total / 2)
            dy = -size * bounce * (1 if i % 2 == 0 else -1) * .5 + arc * t * t * size
            rot = tilt * (1 if i % 2 == 0 else -1) * .5 + arc * t * 40
            tr = f'translate({x:.1f} {y + dy:.1f}) rotate({rot:.2f} {adv / 2:.1f} {-size * .35:.1f})'
            c = uid("c")
            layers[0] += f'<path d="{d}" transform="translate(0 {size * .07:.1f}) {tr}" fill="{deep}" stroke="{deep}" stroke-width="{size * .2:.1f}" stroke-linejoin="round" opacity="{shadow_op}"/>'
            layers[1] += f'<path d="{d}" transform="{tr}" fill="{deep}" stroke="{deep}" stroke-width="{size * .2:.1f}" stroke-linejoin="round"/>'
            layers[2] += f'<path d="{d}" transform="{tr}" fill="{edge}" stroke="{edge}" stroke-width="{size * .09:.1f}" stroke-linejoin="round"/>'
            # the fill uses screen-space y, so the gradient is undone for each letter's own lift
            layers[3] += (f'<g transform="{tr}"><defs><clipPath id="{c}"><path d="{d}"/></clipPath></defs>'
                          f'<path d="{d}" fill="url(#{g})" transform="translate(0 0)"/>'
                          f'<g clip-path="url(#{c})"><rect x="-10" y="{-size * .78:.1f}" width="{adv + 20:.1f}" height="{size * .3:.1f}" fill="#FFFFFF" opacity=".38"/>'
                          f'<rect x="-10" y="{-size * .16:.1f}" width="{adv + 20:.1f}" height="{size * .3:.1f}" fill="{edge}" opacity=".28"/></g></g>')
        x += adv
    # the gradient is in user space of each letter's group: rebuild it relative to the baseline
    defs = f'<defs>{lin(g, [(0, top), (.45, mid), (1, bot)], 0, -size * .74, 0, size * .04, "userSpaceOnUse")}</defs>'
    return defs + "".join(layers)
