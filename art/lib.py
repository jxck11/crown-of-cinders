"""Shared drawing helpers for Crown of Cinders art. Everything is plain SVG written from code."""
import math, random

# ---- palette -------------------------------------------------------------------------------
PINK = "#FF3D6E"      # hot pink (the 1000x Games gradient end)
CRIMSON = "#E0204A"
ORANGE = "#FF7A2A"    # ember orange
AMBER = "#FFB020"
YELLOW = "#FFD34A"
PALE = "#FFF3BE"
WHITEHOT = "#FFFBE8"
INK = "#140A10"       # outline for dark things
GOLD_INK = "#2B1203"  # outline for gold
OBS0, OBS1, OBS2, OBS3 = "#07050A", "#16111C", "#2A2333", "#4B4259"
ASH0, ASH1, ASH2, ASH3 = "#2C2733", "#5B5566", "#8E889B", "#C9C4D2"


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    t = max(0.0, min(1.0, t))
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(a[i] + (b[i] - a[i]) * t):02X}" for i in range(3))


def ramp(cols, t):
    """Colour at t (0..1) along a list of evenly spaced colours."""
    t = max(0.0, min(1.0, t)) * (len(cols) - 1)
    i = min(int(t), len(cols) - 2)
    return mix(cols[i], cols[i + 1], t - i)


def P(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def lin(id, stops, x1=0, y1=0, x2=0, y2=1, units=None):
    u = f' gradientUnits="{units}"' if units else ""
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{c2}"' if c2 is not None else "") + "/>"
                for o, c, c2 in [(st + (None,))[:3] for st in stops])
    return f'<linearGradient id="{id}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>{s}</linearGradient>'


def rad(id, stops, cx=.5, cy=.5, r=.5, units=None, fx=None, fy=None):
    u = f' gradientUnits="{units}"' if units else ""
    f = (f' fx="{fx}" fy="{fy}"' if fx is not None else "")
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{c2}"' if c2 is not None else "") + "/>"
                for o, c, c2 in [(st + (None,))[:3] for st in stops])
    return f'<radialGradient id="{id}" cx="{cx}" cy="{cy}" r="{r}"{f}{u}>{s}</radialGradient>'


# ---- shared defs ---------------------------------------------------------------------------
GOLD_STOPS = [(0, "#FFF8D2"), (.18, "#FFDD72"), (.45, "#F2A51E"), (.68, "#A85E0A"), (.84, "#E9A62C"), (1, "#6E3A05")]

DEFS = "".join([
    lin("gold", GOLD_STOPS),
    lin("goldD", [(0, "#FFF8D2"), (.25, "#FFD766"), (.55, "#E0921A"), (1, "#6E3A05")], 0, 0, 1, 1),
    lin("goldH", [(0, "#7A4206"), (.22, "#F2A51E"), (.42, "#FFF3BE"), (.6, "#F2A51E"), (.82, "#A85E0A"), (1, "#5A2E04")], 0, 0, 1, 0),
    lin("goldDark", [(0, "#B8741A"), (.5, "#7A4206"), (1, "#3E2003")]),
    lin("fire", [(0, CRIMSON), (.35, PINK), (.7, ORANGE), (1, AMBER)], 0, 1, 0, 0),
    lin("fireMid", [(0, ORANGE), (.6, AMBER), (1, YELLOW)], 0, 1, 0, 0),
    lin("fireCore", [(0, AMBER), (.5, "#FFE27A"), (1, WHITEHOT)], 0, 1, 0, 0),
    lin("fireD", [(0, PINK), (.5, ORANGE), (1, YELLOW)], 0, 1, 1, 0),
    lin("obs", [(0, OBS3), (.35, OBS2), (.7, OBS1), (1, OBS0)], 0, 0, 1, 1),
    lin("obsV", [(0, OBS3), (.4, OBS2), (1, OBS0)]),
    lin("ash", [(0, ASH3), (.45, ASH2), (1, ASH0)]),
    rad("emberGem", [(0, WHITEHOT), (.3, YELLOW), (.6, ORANGE), (1, CRIMSON)], .4, .35, .75),
    rad("hot", [(0, "#FFFFFF"), (.35, PALE), (.7, AMBER, .9), (1, ORANGE, 0)]),
    rad("halo", [(0, ORANGE, .55), (.55, PINK, .18), (1, PINK, 0)]),
    rad("haloGold", [(0, YELLOW, .6), (.55, ORANGE, .2), (1, PINK, 0)]),
    # soft drop shadow under every symbol
    '<filter id="shadow" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="9" stdDeviation="9" flood-color="#000" flood-opacity=".6"/></filter>',
    '<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="9" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
    '<filter id="glowS" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
    '<filter id="blur4" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>',
    '<filter id="blur10" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>',
    '<filter id="blur20" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="20"/></filter>',
    # embossed metal: a light edge on the top left and a dark edge on the bottom right, kept inside the shape
    '<filter id="bevel" x="-10%" y="-10%" width="120%" height="120%">'
    '<feOffset in="SourceAlpha" dx="4" dy="5" result="o1"/><feComposite in="SourceAlpha" in2="o1" operator="out" result="hl"/><feGaussianBlur in="hl" stdDeviation="1.8" result="hlb"/>'
    '<feFlood flood-color="#FFF1B8" flood-opacity=".8"/><feComposite in2="hlb" operator="in" result="hlc"/>'
    '<feOffset in="SourceAlpha" dx="-4" dy="-6" result="o2"/><feComposite in="SourceAlpha" in2="o2" operator="out" result="sh"/><feGaussianBlur in="sh" stdDeviation="2.4" result="shb"/>'
    '<feFlood flood-color="#4A2403" flood-opacity=".7"/><feComposite in2="shb" operator="in" result="shc"/>'
    '<feMerge result="m"><feMergeNode in="SourceGraphic"/><feMergeNode in="shc"/><feMergeNode in="hlc"/></feMerge>'
    '<feComposite in="m" in2="SourceAlpha" operator="in"/></filter>',
])


def svg(body, size=512, defs="", w=None, h=None):
    w = w or size
    h = h or size
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs>{DEFS}{defs}</defs>{body}</svg>')


# ---- fire ----------------------------------------------------------------------------------
def tongue(cx, by, w, h, lean=0.0, curl=0.0):
    """One flame tongue: a teardrop that leans and hooks at the tip. (cx, by) is the base centre."""
    tx = cx + lean * w * 1.6 + curl * w
    return (f"M{cx:.1f},{by:.1f} "
            f"C{cx - w * 1.05:.1f},{by:.1f} {cx - w * 1.15:.1f},{by - h * .42:.1f} {cx - w * .42 + lean * w:.1f},{by - h * .68:.1f} "
            f"C{cx - w * .12 + lean * w:.1f},{by - h * .80:.1f} {tx - w * .30:.1f},{by - h * .90:.1f} {tx:.1f},{by - h:.1f} "
            f"C{tx + w * .05:.1f},{by - h * .84:.1f} {cx + w * .55 + lean * w:.1f},{by - h * .70:.1f} {cx + w * .92:.1f},{by - h * .42:.1f} "
            f"C{cx + w * 1.25:.1f},{by - h * .16:.1f} {cx + w * .75:.1f},{by:.1f} {cx:.1f},{by:.1f} Z")


def flames(cx, by, w, h, seed=1, licks=3, glow=True, spread=1.0):
    """A layered fire: pink/crimson outside, orange, yellow, white-hot core."""
    R = random.Random(seed)
    spec = [(0, 1.0, 1.0, R.uniform(-.08, .08))]
    for i in range(licks - 1):
        side = -1 if i % 2 == 0 else 1
        k = 1 + i // 2
        spec.append((side * w * .62 * k * spread, R.uniform(.5, .62) / (k ** .35), R.uniform(.52, .72) / (k ** .4), side * R.uniform(.18, .34)))
    out = ""
    for fill, ws, hs, dy in (("url(#fire)", 1.0, 1.0, 0), ("url(#fireMid)", .68, .74, .02), ("url(#fireCore)", .40, .46, .04)):
        d = " ".join(tongue(cx + ox * (ws ** .5), by - h * dy, w * sw * ws, h * sh * hs, ln) for ox, sw, sh, ln in spec)
        out += f'<path d="{d}" fill="{fill}"/>'
    return f'<g filter="url(#glow)">{out}</g>' if glow else out


def sparks(points, seed=3):
    R = random.Random(seed)
    out = ""
    for x, y, r in points:
        c = R.choice([AMBER, YELLOW, ORANGE, PALE])
        out += f'<circle cx="{x}" cy="{y}" r="{r * 2.2}" fill="{ORANGE}" opacity=".35" filter="url(#blur4)"/><circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
    return out


def glint(x, y, r, op=.95, col="#fff"):
    """Four-point star sparkle."""
    k = r * .16
    return (f'<path d="M{x},{y - r} L{x + k},{y - k} L{x + r},{y} L{x + k},{y + k} L{x},{y + r} L{x - k},{y + k} L{x - r},{y} L{x - k},{y - k} Z" fill="{col}" opacity="{op}"/>'
            f'<circle cx="{x}" cy="{y}" r="{r * .5}" fill="{col}" opacity="{op * .45}" filter="url(#blur4)"/>')


def cracks(paths, w=4.5, core=True):
    """Glowing ember cracks: list of path strings."""
    d = " ".join(paths)
    out = f'<path d="{d}" fill="none" stroke="{ORANGE}" stroke-width="{w * 2.6}" stroke-linecap="round" stroke-linejoin="round" opacity=".55" filter="url(#blur4)"/>'
    out += f'<path d="{d}" fill="none" stroke="url(#fireD)" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    if core:
        out += f'<path d="{d}" fill="none" stroke="{PALE}" stroke-width="{w * .35}" stroke-linecap="round" stroke-linejoin="round"/>'
    return out


# ---- gems ----------------------------------------------------------------------------------
def gem(outline, cols, cx=256, cy=256, table=.46, mid=.76, seed=1, fire=True, light=(-.55, -.83)):
    """Brilliant-cut gem seen from above. cols = (deep, dark, base, bright, pale)."""
    deep, dark, base, bright, pale = cols
    R = random.Random(seed)
    n = len(outline)
    O = outline
    T = [(cx + (x - cx) * table, cy + (y - cy) * table - 6) for x, y in O]
    M = []
    for i in range(n):
        a, b = O[i], O[(i + 1) % n]
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        M.append((cx + (mx - cx) * mid, cy + (my - cy) * mid - 4))

    def shade(pts, tilt=1.0, jit=.16):
        gx = sum(p[0] for p in pts) / len(pts) - cx
        gy = sum(p[1] for p in pts) / len(pts) - cy
        d = math.hypot(gx, gy) or 1
        t = (gx / d * light[0] + gy / d * light[1]) * tilt  # -1 .. 1
        t = (t + 1) / 2 + R.uniform(-jit, jit)
        return ramp([deep, dark, base, bright, pale], t)

    f = ""
    edge = mix(deep, "#000000", .35)
    for i in range(n):
        j = (i + 1) % n
        h = (i - 1) % n
        for pts, tilt in (([O[i], O[j], M[i]], 1.0), ([O[i], M[i], T[i], M[h]], .8), ([T[i], M[i], T[j]], .55)):
            f += f'<polygon points="{P(pts)}" fill="{shade(pts, tilt)}" stroke="{pale}" stroke-opacity=".28" stroke-width="1.2" stroke-linejoin="round"/>'
    gid = f"g{seed}{abs(hash(deep)) % 9999}"
    defs = (lin(gid + "t", [(0, pale), (.45, bright), (1, base)], 0, 0, 1, 1)
            + rad(gid + "f", [(0, WHITEHOT, .95), (.3, YELLOW, .75), (.65, ORANGE, .35), (1, ORANGE, 0)], .5, .5, .5))
    tablep = f'<polygon points="{P(T)}" fill="url(#{gid}t)" stroke="{pale}" stroke-opacity=".8" stroke-width="2"/>'
    xs = [p[0] for p in T]; ys = [p[1] for p in T]
    tw, th = max(xs) - min(xs), max(ys) - min(ys)
    # an ember burning inside the stone
    inner = ""
    if fire:
        inner = (f'<ellipse cx="{cx}" cy="{cy + th * .12}" rx="{tw * .62}" ry="{th * .62}" fill="url(#{gid}f)" style="mix-blend-mode:screen"/>'
                 f'<path d="{tongue(cx, cy + th * .34, tw * .15, th * .62, .12)}" fill="{WHITEHOT}" opacity=".8" filter="url(#blur4)"/>')
    sheen = f'<polygon points="{P([(min(xs) + tw * .08, min(ys) + th * .16), (min(xs) + tw * .62, min(ys) + th * .05), (min(xs) + tw * .14, min(ys) + th * .62)])}" fill="#fff" opacity=".30"/>'
    outline_p = f'<polygon points="{P(O)}" fill="none" stroke="{edge}" stroke-width="5" stroke-linejoin="round"/>'
    # ember light from below
    rim = f'<polygon points="{P(O)}" fill="none" stroke="url(#{gid}r)" stroke-width="3" stroke-linejoin="round"/>'
    defs += lin(gid + "r", [(0, "#fff", .55), (.35, "#fff", 0), (.7, ORANGE, 0), (1, AMBER, .9)], 0, 0, .25, 1)
    clip = f'<clipPath id="{gid}c"><polygon points="{P(O)}"/></clipPath>'
    body = (f'<defs>{defs}{clip}</defs><g filter="url(#shadow)"><polygon points="{P(O)}" fill="{dark}"/>'
            f'<g clip-path="url(#{gid}c)">{f}{tablep}{inner}{sheen}</g>{outline_p}{rim}</g>')
    return body


def ngon(n, r, rot=-90, sx=1.0, sy=1.0, cx=256, cy=256):
    return [(cx + r * sx * math.cos(math.radians(rot + 360 * i / n)), cy + r * sy * math.sin(math.radians(rot + 360 * i / n))) for i in range(n)]
