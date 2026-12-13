"""Shared drawing helpers for the Coyote Canyon theme. Everything is plain SVG written from code.
The look is a Saturday-morning cartoon in desert daylight: flat colour, one heavy brown line, one shadow shape
and one light shape on each form, nothing soft or airbrushed."""
import math, random

# ---- palette: sun-bleached and warm, every colour has a shadow and a light ----------------------
INK = "#3B1A16"        # the outline: a dark red-brown, never black
INK_S = "#5A2A1E"      # thin inside lines
SKY0, SKY1, SKY2 = "#2FB7C9", "#6FD6D4", "#C9F1E0"
SAND, SAND_D, SAND_L = "#F1C27A", "#D9964F", "#FBE3B0"
CLAY, CLAY_D, CLAY_L = "#D9603A", "#A83E26", "#F28B5B"
RED, RED_D, RED_L = "#E23B30", "#A8221F", "#FF7A61"
GOLD, GOLD_D, GOLD_L = "#FFC233", "#D98A12", "#FFE98F"
CREAM, CREAM_D = "#FFF3D6", "#EBCF9E"
FUR, FUR_D, FUR_L = "#C98A4B", "#9A5F30", "#E6B271"
WOOD, WOOD_D, WOOD_L = "#9B5B32", "#6E3A20", "#C5824B"
GREEN, GREEN_D, GREEN_L = "#4FB05A", "#2E7F45", "#9BDD7C"
BLUE, BLUE_D, BLUE_L = "#3D8FE0", "#2562AE", "#9CCBFA"
PURPLE, PURPLE_D, PURPLE_L = "#9A5BD0", "#6A3A9C", "#D0A8F2"
TEAL, TEAL_D, TEAL_L = "#2CB5A6", "#17807C", "#9FE8D8"
STEEL, STEEL_D, STEEL_L = "#A9B7C6", "#6F7F93", "#E4ECF3"
WHITE = "#FFFDF4"
SW = 9                 # outline width on a 512 box
_uid = [0]


def uid(p="c"):
    _uid[0] += 1
    return f"{p}{_uid[0]}"


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    t = max(0.0, min(1.0, t))
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(a[i] + (b[i] - a[i]) * t):02X}" for i in range(3))


def P(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def lin(id, stops, x1=0, y1=0, x2=0, y2=1, units=None):
    u = f' gradientUnits="{units}"' if units else ""
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{c2}"' if c2 is not None else "") + "/>"
                for o, c, c2 in [(st + (None,))[:3] for st in stops])
    return f'<linearGradient id="{id}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>{s}</linearGradient>'


def rad(id, stops, cx=.5, cy=.5, r=.5, units=None):
    u = f' gradientUnits="{units}"' if units else ""
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{c2}"' if c2 is not None else "") + "/>"
                for o, c, c2 in [(st + (None,))[:3] for st in stops])
    return f'<radialGradient id="{id}" cx="{cx}" cy="{cy}" r="{r}"{u}>{s}</radialGradient>'


DEFS = "".join([
    rad("haloGold", [(0, GOLD_L, .8), (.5, GOLD, .3), (1, GOLD, 0)]),
    rad("haloRed", [(0, RED_L, .75), (.5, RED, .28), (1, RED, 0)]),
    rad("haloSky", [(0, SKY2, .75), (.5, SKY1, .28), (1, SKY1, 0)]),
    rad("hot", [(0, "#FFFFFF"), (.35, GOLD_L), (.7, GOLD, .7), (1, GOLD, 0)]),
    # a hard cartoon drop shadow: offset, barely blurred
    '<filter id="shadow" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="10" stdDeviation="2.5" flood-color="#2A0F0C" flood-opacity=".42"/></filter>',
    '<filter id="blur4" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>',
    '<filter id="blur10" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>',
    '<filter id="blur20" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="20"/></filter>',
])


def svg(body, size=512, defs="", w=None, h=None, pw=None, ph=None):
    w = w or size
    h = h or size
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{pw or w}" height="{ph or h}">'
            f'<defs>{DEFS}{defs}</defs>{body}</svg>')


def ol(d, fill, sw=SW, extra=""):
    """A filled path with the outline."""
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def flat(d, fill, op=1):
    return f'<path d="{d}" fill="{fill}" opacity="{op}"/>'


def line(d, sw=SW, col=INK, op=1):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" opacity="{op}"/>'


def cel(d, base, dark, light=None, sw=SW, dx=-18, dy=-16, inside=""):
    """A cartoon form: the shape filled with its shadow colour, the same shape slid up and left in the base colour
    (which leaves a crescent of shadow at the lower right), anything in `inside` clipped to it, then the outline."""
    i = uid()
    out = f'<clipPath id="{i}"><path d="{d}"/></clipPath><path d="{d}" fill="{dark}"/><g clip-path="url(#{i})">'
    out += f'<path d="{d}" fill="{base}" transform="translate({dx},{dy})"/>'
    if light:
        j = uid()
        # the light: what is left of the shape when a copy slid down and right is cut away
        out += (f'<mask id="{j}"><rect x="-200" y="-200" width="1400" height="1400" fill="#fff"/>'
                f'<path d="{d}" fill="#000" transform="translate({-dx * .7:.1f},{-dy * .7:.1f})"/></mask>'
                f'<path d="{d}" fill="{light}" mask="url(#{j})" transform="translate({-dx * .25:.1f},{-dy * .25:.1f})"/>')
    out += inside + '</g>'
    return out + f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'


def circ(cx, cy, r, fill, sw=SW):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"/>'


def circle_d(cx, cy, r):
    return f"M{cx - r:.1f},{cy:.1f} a{r:.1f},{r:.1f} 0 1 0 {2 * r:.1f},0 a{r:.1f},{r:.1f} 0 1 0 {-2 * r:.1f},0 Z"


def rrect_d(x, y, w, h, r):
    return (f"M{x + r},{y} H{x + w - r} Q{x + w},{y} {x + w},{y + r} V{y + h - r} Q{x + w},{y + h} {x + w - r},{y + h} "
            f"H{x + r} Q{x},{y + h} {x},{y + h - r} V{y + r} Q{x},{y} {x + r},{y} Z")


def pol(cx, cy, r, a):
    return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))


def poly_d(points):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points) + " Z"


def smooth(points, closed=True, k=.5):
    """A rounded path through the points (Catmull-Rom to cubic)."""
    n = len(points)
    get = (lambda i: points[i % n]) if closed else (lambda i: points[max(0, min(n - 1, i))])
    d = f"M{points[0][0]:.1f},{points[0][1]:.1f}"
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = get(i - 1), get(i), get(i + 1), get(i + 2)
        c1 = (p1[0] + (p2[0] - p0[0]) * k / 3, p1[1] + (p2[1] - p0[1]) * k / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * k / 3, p2[1] - (p3[1] - p1[1]) * k / 3)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d + (" Z" if closed else "")


def mirror(points, cx=256):
    """Right-hand points (top to bottom) plus their mirror image, as one closed outline."""
    return points + [(2 * cx - x, y) for x, y in reversed(points) if abs(x - cx) > .01]


def star_d(cx, cy, r, n=5, inner=.5, rot=-90, ball=0):
    pts = []
    for i in range(n * 2):
        pts.append(pol(cx, cy, r if i % 2 == 0 else r * inner, rot + i * 180 / n))
    return poly_d(pts)


def badge(cx, cy, r, fill=GOLD, dark=GOLD_D, light=GOLD_L, sw=SW, rot=-90, balls=True):
    """A sheriff's star: five points with a ball on each tip, a raised centre."""
    out = ""
    if balls:
        for i in range(5):
            x, y = pol(cx, cy, r, rot + i * 72)
            out += circ(x, y, r * .13, fill, sw)
    out += cel(star_d(cx, cy, r * .96, rot=rot, inner=.48), fill, dark, light, sw, dx=-r * .09, dy=-r * .08)
    out += circ(cx, cy, r * .3, light, max(3, sw * .6))
    return out


def glint(x, y, r, op=.95, col="#fff"):
    k = r * .16
    return f'<path d="M{x},{y - r} L{x + k},{y - k} L{x + r},{y} L{x + k},{y + k} L{x},{y + r} L{x - k},{y + k} L{x - r},{y} L{x - k},{y - k} Z" fill="{col}" opacity="{op}"/>'


def shine(x, y, w, h, rot=-30, col="#fff", op=.8):
    """The cartoon highlight: a fat dash and a dot."""
    return (f'<g transform="rotate({rot} {x} {y})" opacity="{op}"><rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w * .68:.1f}" height="{h}" rx="{h / 2}" fill="{col}"/>'
            f'<circle cx="{x + w / 2 - h / 2:.1f}" cy="{y}" r="{h / 2}" fill="{col}"/></g>')


def rays(cx, cy, r0, r1, n=16, col=GOLD_L, op=.55, r2=None):
    out = ""
    for i in range(n):
        a = i * 360 / n
        x0, y0 = pol(cx, cy, r0, a - 180 / n * .45)
        x1, y1 = pol(cx, cy, r0, a + 180 / n * .45)
        x2, y2 = pol(cx, cy, r1 if i % 2 == 0 else (r2 or r1 * .86), a)
        out += f'<polygon points="{x0:.1f},{y0:.1f} {x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f}" fill="{col}" opacity="{op}"/>'
    return out


def text(txt, x, y, size, fill=CREAM, sw=None, ls=0, anchor="middle", stroke=INK, drop=None):
    sw = size * .16 if sw is None else sw
    a = f'font-family="Rye" font-size="{size}" text-anchor="{anchor}" letter-spacing="{ls}"'
    out = ""
    if drop:
        out += f'<text x="{x}" y="{y + size * .07:.1f}" {a} fill="{drop}" stroke="{drop}" stroke-width="{sw}" stroke-linejoin="round">{txt}</text>'
    if sw:
        out += f'<text x="{x}" y="{y}" {a} fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round">{txt}</text>'
    return out + f'<text x="{x}" y="{y}" {a} fill="{fill}">{txt}</text>'


def rope(points, w=14, c1=SAND, c2=SAND_D, closed=False):
    """A twisted rope along a smooth line."""
    d = smooth(points, closed=closed)
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + SW * 1.5}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{c1}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{c2}" stroke-width="{w}" stroke-dasharray="{w * .5} {w * 1.1}"/>')


def plank(x, y, w, h, fill=WOOD, dark=WOOD_D, light=WOOD_L, sw=SW, seed=1, r=10, nails=True):
    """A sawn board: shadow along the bottom, light along the top, a few grain strokes and a knot."""
    rnd = random.Random(seed)
    d = rrect_d(x, y, w, h, r)
    ins = f'<rect x="{x}" y="{y}" width="{w}" height="{h * .16:.1f}" fill="{light}" opacity=".7"/>'
    for k in range(max(2, int(h / 26))):
        gy = y + h * (.3 + .5 * k / max(1, int(h / 26)))
        x0 = x + rnd.uniform(.05, .3) * w
        ins += line(f"M{x0:.1f},{gy:.1f} q{w * .12:.1f},{rnd.uniform(-5, 5):.1f} {w * rnd.uniform(.2, .45):.1f},0", 3.5, dark, .8)
    out = cel(d, fill, dark, None, sw, dx=0, dy=-h * .14, inside=ins)
    if nails:
        for nx in (x + 16, x + w - 16):
            out += f'<circle cx="{nx}" cy="{y + h / 2}" r="5.5" fill="{INK}"/><circle cx="{nx - 1.5}" cy="{y + h / 2 - 1.5}" r="2" fill="{STEEL_L}"/>'
    return out


def flame(cx, by, w, h, lean=0.0, cols=(RED, GOLD, GOLD_L, WHITE), sw=SW, outline=True):
    """A cartoon flame: a teardrop with a flick at the tip, flat bands inside. (cx, by) is the base centre."""
    def drop(s, dy=0.0):
        ww, hh = w * s, h * s
        b = by - dy * h
        tx = cx + lean * w * 1.5 * s
        return (f"M{cx:.1f},{b:.1f} C{cx - ww * 1.25:.1f},{b:.1f} {cx - ww * 1.05:.1f},{b - hh * .55:.1f} {cx - ww * .25 + lean * ww:.1f},{b - hh * .72:.1f} "
                f"C{cx + lean * ww:.1f},{b - hh * .82:.1f} {tx - ww * .1:.1f},{b - hh * .9:.1f} {tx + ww * .25:.1f},{b - hh:.1f} "
                f"C{tx + ww * .1:.1f},{b - hh * .8:.1f} {cx + ww * .75 + lean * ww:.1f},{b - hh * .62:.1f} {cx + ww * .95:.1f},{b - hh * .4:.1f} "
                f"C{cx + ww * 1.25:.1f},{b - hh * .14:.1f} {cx + ww * .7:.1f},{b:.1f} {cx:.1f},{b:.1f} Z")
    out = ol(drop(1), cols[0], sw) if outline else flat(drop(1), cols[0])
    return out + flat(drop(.7, .04), cols[1]) + flat(drop(.42, .07), cols[2]) + flat(drop(.2, .1), cols[3])


def spark(cx, cy, r, n=8, col=GOLD_L, core=WHITE, sw=SW, rot=0):
    """A fuse spark: a spiky burst with a white core."""
    pts = []
    for i in range(n * 2):
        pts.append(pol(cx, cy, r if i % 2 == 0 else r * .46, rot + i * 180 / n))
    return ol(poly_d(pts), col, sw) + flat(poly_d([pol(cx, cy, r * (.5 if i % 2 == 0 else .25), rot + i * 180 / n) for i in range(n * 2)]), core)
