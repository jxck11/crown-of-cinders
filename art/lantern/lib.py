"""Shared drawing helpers for the lantern festival theme. Everything is plain SVG written from code.
The look is a woodblock print: flat colour, one ink line, a few graded skies and a paper grain."""
import math, random

# ---- palette: a short list, as a print would have ------------------------------------------
INK = "#14132B"        # the key block: every outline
NIGHT0, NIGHT1, NIGHT2, NIGHT3 = "#0B0F26", "#151C44", "#243068", "#3A4C94"
PAPER, PAPER_D, PAPER_DD = "#F6EAD0", "#E4D0A6", "#BFA475"
RED, RED_D, RED_L = "#E0432B", "#A82A1E", "#F4775A"
GOLD, GOLD_D, GOLD_L = "#F5B335", "#C47E17", "#FFE08A"
PINK, PINK_D, PINK_L = "#F4A0B5", "#D56B8C", "#FCD3DC"
TEAL, TEAL_D, TEAL_L = "#38C9C0", "#1B8A93", "#BDF7EC"
GREEN, GREEN_D = "#3E9B6E", "#236A4C"
PURPLE, PURPLE_D, PURPLE_L = "#8A63C9", "#59398F", "#C9B0F0"
BLUE, BLUE_D, BLUE_L = "#3F78D8", "#264C9C", "#A9C8F7"
ORANGE, ORANGE_D = "#F58A2E", "#C25A14"
WHITE = "#FFFDF4"
SW = 7                 # outline width on a 512 box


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
    rad("haloGold", [(0, GOLD_L, .75), (.5, GOLD, .28), (1, GOLD, 0)]),
    rad("haloTeal", [(0, TEAL_L, .7), (.5, TEAL, .25), (1, TEAL, 0)]),
    rad("haloPink", [(0, PINK_L, .7), (.5, PINK, .25), (1, PINK, 0)]),
    rad("hot", [(0, "#FFFFFF"), (.35, GOLD_L), (.7, GOLD, .7), (1, GOLD, 0)]),
    rad("hotTeal", [(0, "#FFFFFF"), (.35, TEAL_L), (.7, TEAL, .7), (1, TEAL, 0)]),
    '<filter id="shadow" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="8" stdDeviation="7" flood-color="#060818" flood-opacity=".55"/></filter>',
    '<filter id="blur4" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>',
    '<filter id="blur10" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>',
    '<filter id="blur20" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="20"/></filter>',
    # paper grain: tiny dark and light flecks kept inside the drawing, as ink sits unevenly on washi
    '<filter id="grain" x="0" y="0" width="100%" height="100%">'
    '<feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3" result="n"/>'
    '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 .05  0 0 0 -1.6 .7" result="d"/>'
    '<feComposite in="d" in2="SourceAlpha" operator="in" result="dd"/>'
    '<feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="dd"/></feMerge></filter>',
])


def svg(body, size=512, defs="", w=None, h=None, pw=None, ph=None):
    w = w or size
    h = h or size
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{pw or w}" height="{ph or h}">'
            f'<defs>{DEFS}{defs}</defs>{body}</svg>')


def ol(d, fill, sw=SW, extra=""):
    """A filled path with the ink line."""
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def line(d, sw=SW, col=INK, op=1):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" opacity="{op}"/>'


def circ(cx, cy, r, fill, sw=SW):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"/>'


def pol(cx, cy, r, a):
    return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))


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


def petal(cx, cy, r, a, w=.5, notch=True, inner=.12):
    """One cherry petal pointing along angle a from (cx, cy)."""
    b = pol(cx, cy, r * inner, a)
    l, rr = pol(cx, cy, r * .78, a - 34 * w * 2), pol(cx, cy, r * .78, a + 34 * w * 2)
    tl, tr = pol(cx, cy, r, a - 9), pol(cx, cy, r, a + 9)
    n = pol(cx, cy, r * (.82 if notch else 1.02), a)
    return (f"M{b[0]:.1f},{b[1]:.1f} Q{l[0]:.1f},{l[1]:.1f} {tl[0]:.1f},{tl[1]:.1f} L{n[0]:.1f},{n[1]:.1f} "
            f"L{tr[0]:.1f},{tr[1]:.1f} Q{rr[0]:.1f},{rr[1]:.1f} {b[0]:.1f},{b[1]:.1f} Z")


def sakura(cx, cy, r, fill=PINK, centre=RED, sw=SW, rot=-90):
    out = "".join(ol(petal(cx, cy, r, rot + i * 72), fill, sw) for i in range(5))
    out += f'<circle cx="{cx}" cy="{cy}" r="{r * .13:.1f}" fill="{centre}"/>'
    for i in range(5):
        x, y = pol(cx, cy, r * .34, rot + i * 72)
        out += f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{centre}" stroke-width="{max(1.5, sw * .5):.1f}" stroke-linecap="round"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .045:.1f}" fill="{centre}"/>'
    return out


def cloud(x, y, w, h, fill=PAPER, sw=SW, op=1):
    """A print cloud: a flat band with rolled ends."""
    r = h / 2
    d = (f"M{x + r},{y} H{x + w - r} A{r},{r} 0 0 1 {x + w - r},{y + h} H{x + w * .55} A{r * .7},{r * .7} 0 0 1 {x + w * .55 - r * 1.4},{y + h} "
         f"H{x + r} A{r},{r} 0 0 1 {x + r},{y} Z")
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" opacity="{op}"/>'


def foxfire(cx, by, w, h, lean=0.0, cols=(TEAL_D, TEAL, TEAL_L, WHITE), sw=SW, swirl=True, outline=True):
    """A spirit flame: a teardrop with a hooked tip, flat bands inside. (cx, by) is the base centre."""
    def drop(s, dy=0.0):
        ww, hh = w * s, h * s
        b = by - dy * h
        tx = cx + lean * w * 1.5 * s
        return (f"M{cx:.1f},{b:.1f} C{cx - ww * 1.25:.1f},{b:.1f} {cx - ww * 1.05:.1f},{b - hh * .55:.1f} {cx - ww * .25 + lean * ww:.1f},{b - hh * .72:.1f} "
                f"C{cx + lean * ww:.1f},{b - hh * .82:.1f} {tx - ww * .1:.1f},{b - hh * .9:.1f} {tx + ww * .25:.1f},{b - hh:.1f} "
                f"C{tx + ww * .1:.1f},{b - hh * .8:.1f} {cx + ww * .75 + lean * ww:.1f},{b - hh * .62:.1f} {cx + ww * .95:.1f},{b - hh * .4:.1f} "
                f"C{cx + ww * 1.25:.1f},{b - hh * .14:.1f} {cx + ww * .7:.1f},{b:.1f} {cx:.1f},{b:.1f} Z")
    out = (ol(drop(1), cols[1], sw) if outline else f'<path d="{drop(1)}" fill="{cols[1]}"/>')
    out += f'<path d="{drop(.66, .05)}" fill="{cols[2]}"/><path d="{drop(.36, .09)}" fill="{cols[3]}"/>'
    if swirl:
        out += f'<path d="M{cx - w * .5:.1f},{by - h * .2:.1f} q{w * .1:.1f},{h * .12:.1f} {w * .3:.1f},{h * .1:.1f}" fill="none" stroke="{cols[0]}" stroke-width="{sw * .6:.1f}" stroke-linecap="round"/>'
    return out


def glint(x, y, r, op=.95, col="#fff"):
    k = r * .16
    return f'<path d="M{x},{y - r} L{x + k},{y - k} L{x + r},{y} L{x + k},{y + k} L{x},{y + r} L{x - k},{y + k} L{x - r},{y} L{x - k},{y - k} Z" fill="{col}" opacity="{op}"/>'


def seigaiha(x0, y0, w, h, r, c1, c2, op=1.0):
    """The wave scale pattern: rows of nested arcs."""
    out = ""
    row = 0
    y = y0
    while y < y0 + h + r:
        x = x0 - (r if row % 2 else 0)
        while x < x0 + w + r:
            for k, c in ((1.0, c1), (.72, c2), (.46, c1), (.2, c2)):
                out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * k:.1f}" fill="{c}"/>'
            x += r * 2
        y += r * .5
        row += 1
    return f'<g opacity="{op}">{out}</g>'


def text(txt, x, y, size, fill=PAPER, sw=None, ls=0, anchor="middle", stroke=INK):
    sw = size * .16 if sw is None else sw
    a = f'x="{x}" y="{y}" font-family="Dela Gothic One" font-size="{size}" text-anchor="{anchor}" letter-spacing="{ls}"'
    return (f'<text {a} fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round">{txt}</text>'
            f'<text {a} fill="{fill}">{txt}</text>')


def rope(points, w=14, c1=RED, c2=PAPER):
    """A twisted rope along a smooth line."""
    d = smooth(points, closed=False)
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + SW * 1.6}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{c1}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{c2}" stroke-width="{w}" stroke-dasharray="{w * .7} {w * 1.3}"/>')
