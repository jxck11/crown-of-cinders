"""Shared drawing helpers for the cinder garden style. Everything is plain SVG written from code.
The look is a storybook painting: soft graded colour inside every shape, an outline in a darker
tone of the shape's own colour (never black), one warm light from the upper left, and a little
grain so nothing looks vector-clean."""
import math, random

# ---- palette --------------------------------------------------------------------------------
DEEP = "#1B1224"          # the darkest tone: outlines lean toward it, nothing is pure black
ASH0, ASH1, ASH2, ASH3 = "#1D1930", "#282341", "#363058", "#575182"   # the raked ash bed
STONE0, STONE1, STONE2, STONE3 = "#27364A", "#3E556A", "#5F7C8E", "#93B0BC"  # basalt
MOSS0, MOSS1, MOSS2 = "#2C6B5E", "#44977C", "#86C99A"
LEAF0, LEAF1, LEAF2, LEAF3 = "#A82B25", "#DE4A2A", "#F5852B", "#FBC44A"   # ember maple
LAVA0, LAVA1, LAVA2, LAVA3 = "#C2321C", "#F2661B", "#FFA62B", "#FFE48A"
CREAM, CREAM_D = "#FFF3D6", "#EAD3A6"
GOLD0, GOLD1, GOLD2, GOLD3 = "#A8641A", "#E0962A", "#F8C445", "#FFEBA0"
TEAL0, TEAL1, TEAL2 = "#167A86", "#2FBCB7", "#A6F0DF"
RED0, RED1, RED2 = "#9E1F33", "#E23A4A", "#FF8C8C"
PINK0, PINK1, PINK2 = "#A3277A", "#E455A8", "#FFB3DC"
VIO0, VIO1, VIO2 = "#3B2A86", "#6C56D6", "#B9ACFF"
BLUE0, BLUE1, BLUE2 = "#1F4CA0", "#3F86E8", "#A9D4FF"
GREEN0, GREEN1, GREEN2 = "#1E7D4B", "#3DBB68", "#B4F2A6"

_uid = [0]


def uid(p="u"):
    _uid[0] += 1
    return f"{p}{_uid[0]}"


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    t = max(0.0, min(1.0, t))
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(a[i] + (b[i] - a[i]) * t):02X}" for i in range(3))


def line_of(col, t=.6):
    """The outline for a shape of this colour: the same hue, pulled toward the deep plum."""
    return mix(col, DEEP, t)


# ---- paths ----------------------------------------------------------------------------------
def smooth(pts, closed=True, k=.5):
    """A curve through the points (Catmull-Rom as cubic Beziers), so outlines read as drawn."""
    n = len(pts)
    if n < 3:
        return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[i]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else p2
        c1 = (p1[0] + (p2[0] - p0[0]) * k / 3, p1[1] + (p2[1] - p0[1]) * k / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * k / 3, p2[1] - (p3[1] - p1[1]) * k / 3)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d + ("Z" if closed else "")


def blob_pts(cx, cy, rx, ry, n=10, jit=.1, seed=0, rot=0.0, squash=None):
    r = random.Random(seed)
    out = []
    for i in range(n):
        a = rot + i / n * math.tau
        j = 1 + r.uniform(-jit, jit)
        x, y = math.cos(a) * rx * j, math.sin(a) * ry * j
        out.append((cx + x, cy + y))
    return out


def blob(cx, cy, rx, ry, n=10, jit=.1, seed=0, rot=0.0):
    return smooth(blob_pts(cx, cy, rx, ry, n, jit, seed, rot))


def bbox(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


def rot_pts(pts, a, cx=0, cy=0):
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def move(pts, dx, dy, sx=1, sy=None):
    sy = sx if sy is None else sy
    return [(x * sx + dx, y * sy + dy) for x, y in pts]


# ---- painting -------------------------------------------------------------------------------
def paint(pts, col, sw=5, light=None, dark=None, line=None, shade=.55, glow=.5, closed=True, d=None,
          lx=-.38, ly=-.42, extra="", inner="", k=.5):
    """One painted shape: graded fill, a soft shadow side, a soft lit side, anything in `inner`
    clipped to the shape, then the coloured outline on top."""
    d = d or smooth(pts, closed, k)
    x, y, w, h = bbox(pts)
    light = light or mix(col, CREAM, .42)
    dark = dark or mix(col, DEEP, .5)
    line = line or line_of(col)
    c = uid("c")
    g = uid("g")
    cx, cy = x + w / 2, y + h / 2
    r = max(w, h)
    out = (f'<defs><clipPath id="{c}"><path d="{d}"/></clipPath>'
           f'<linearGradient id="{g}" gradientUnits="userSpaceOnUse" x1="{cx + lx * w:.1f}" y1="{cy + ly * h:.1f}" '
           f'x2="{cx - lx * w:.1f}" y2="{cy - ly * h:.1f}"><stop offset="0" stop-color="{mix(col, light, .55)}"/>'
           f'<stop offset=".5" stop-color="{col}"/><stop offset="1" stop-color="{mix(col, dark, .6)}"/></linearGradient></defs>')
    out += f'<path d="{d}" fill="url(#{g})" {extra}/>'
    out += f'<g clip-path="url(#{c})">'
    if shade:
        out += (f'<ellipse cx="{cx - lx * w * .9:.1f}" cy="{cy - ly * h * 1.0:.1f}" rx="{w * .62:.1f}" ry="{h * .5:.1f}" '
                f'fill="{dark}" opacity="{shade}" filter="url(#soft)"/>')
    if glow:
        out += (f'<ellipse cx="{cx + lx * w * .75:.1f}" cy="{cy + ly * h * .8:.1f}" rx="{w * .34:.1f}" ry="{h * .26:.1f}" '
                f'fill="{light}" opacity="{glow}" filter="url(#soft)"/>')
    out += inner + '</g>'
    if sw:
        out += f'<path d="{d}" fill="none" stroke="{line}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'
    return out


def stroke(pts, col, sw=4, closed=False, op=1, k=.5, cap="round"):
    return (f'<path d="{smooth(pts, closed, k)}" fill="none" stroke="{col}" stroke-width="{sw}" '
            f'stroke-linecap="{cap}" stroke-linejoin="round" opacity="{op}"/>')


def spark(cx, cy, r, col=CREAM, op=.95):
    """The small crisp highlight a painter drops on last."""
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{r:.1f}" ry="{r * .62:.1f}" fill="{col}" opacity="{op}" transform="rotate(-32 {cx:.1f} {cy:.1f})"/>'


def lin(id, stops, x1=0, y1=0, x2=0, y2=1, units=None):
    u = f' gradientUnits="{units}"' if units else ""
    s = "".join(f'<stop offset="{st[0]}" stop-color="{st[1]}"' + (f' stop-opacity="{st[2]}"' if len(st) > 2 else "") + "/>" for st in stops)
    return f'<linearGradient id="{id}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>{s}</linearGradient>'


def rad(id, stops, cx=.5, cy=.5, r=.5, units=None):
    u = f' gradientUnits="{units}"' if units else ""
    s = "".join(f'<stop offset="{st[0]}" stop-color="{st[1]}"' + (f' stop-opacity="{st[2]}"' if len(st) > 2 else "") + "/>" for st in stops)
    return f'<radialGradient id="{id}" cx="{cx}" cy="{cy}" r="{r}"{u}>{s}</radialGradient>'


def glow(cx, cy, r, col, op=.8, id=None):
    g = id or uid("r")
    return (f'<defs>{rad(g, [(0, col, op), (.45, col, op * .35), (1, col, 0)])}</defs>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#{g})"/>')


def shadow(cx, cy, rx, ry, op=.45):
    g = uid("s")
    return (f'<!--S--><defs>{rad(g, [(0, DEEP, op), (.6, DEEP, op * .55), (1, DEEP, 0)])}</defs>'
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#{g})"/><!--/S-->')


DEFS = "".join([
    '<filter id="soft" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="9"/></filter>',
    '<filter id="soft4" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="4"/></filter>',
    '<filter id="soft20" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="20"/></filter>',
    '<filter id="soft40" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="40"/></filter>',
    # paper tooth: light and dark flecks kept inside whatever is drawn
    '<filter id="grain" x="-15%" y="-15%" width="130%" height="130%">'
    '<feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="7" result="n"/>'
    '<feColorMatrix in="n" type="matrix" values="0 0 0 0 .08  0 0 0 0 .04  0 0 0 0 .12  0 0 0 -.6 .2" result="d"/>'
    '<feComposite in="d" in2="SourceAlpha" operator="in" result="dd"/>'
    '<feColorMatrix in="n" type="matrix" values="0 0 0 0 1  0 0 0 0 .95  0 0 0 0 .85  0 0 0 .5 -.33" result="l"/>'
    '<feComposite in="l" in2="SourceAlpha" operator="in" result="ll"/>'
    '<feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="dd"/><feMergeNode in="ll"/></feMerge></filter>',
])


def svg(body, w=512, h=None, defs="", pw=None, ph=None, grain=True):
    h = h or w
    import re
    under = "".join(re.findall(r"<!--S-->(.*?)<!--/S-->", body, flags=re.S))
    body = re.sub(r"<!--S-->.*?<!--/S-->", "", body, flags=re.S)
    inner = under + (f'<g filter="url(#grain)">{body}</g>' if grain else body)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{pw or w}" height="{ph or h}">'
            f'<defs>{DEFS}{defs}</defs>{inner}</svg>')
