"""Crown of Cinders symbol art, generated in code. Writes one SVG per symbol to svg/."""
import math, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "svg")
S = 256
C = S / 2

DEFS = '''
<linearGradient id="fire" x1="0" y1="1" x2="0.6" y2="0"><stop offset="0" stop-color="#FF3D6E"/><stop offset="1" stop-color="#FFB020"/></linearGradient>
<linearGradient id="fireV" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#FF2E5E"/><stop offset=".55" stop-color="#FF7A2A"/><stop offset="1" stop-color="#FFD34A"/></linearGradient>
<linearGradient id="fireCore" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#FFB020"/><stop offset="1" stop-color="#FFF6C2"/></linearGradient>
<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF0B0"/><stop offset=".45" stop-color="#F5B935"/><stop offset="1" stop-color="#9A5A0A"/></linearGradient>
<linearGradient id="goldV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE9A0"/><stop offset=".5" stop-color="#E9A21F"/><stop offset="1" stop-color="#8A4E08"/></linearGradient>
<linearGradient id="goldH" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8A4E08"/><stop offset=".3" stop-color="#F7C447"/><stop offset=".5" stop-color="#FFF3BE"/><stop offset=".7" stop-color="#EDA826"/><stop offset="1" stop-color="#7A4206"/></linearGradient>
<linearGradient id="obs" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5A5168"/><stop offset=".5" stop-color="#2A2433"/><stop offset="1" stop-color="#120E17"/></linearGradient>
<linearGradient id="ash" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B9B3C2"/><stop offset=".5" stop-color="#6F687A"/><stop offset="1" stop-color="#2E2937"/></linearGradient>
<radialGradient id="halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#FF7A2A" stop-opacity=".55"/><stop offset=".6" stop-color="#FF3D6E" stop-opacity=".18"/><stop offset="1" stop-color="#FF3D6E" stop-opacity="0"/></radialGradient>
<radialGradient id="haloGold" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#FFD34A" stop-opacity=".6"/><stop offset=".6" stop-color="#FF8A2A" stop-opacity=".2"/><stop offset="1" stop-color="#FF3D6E" stop-opacity="0"/></radialGradient>
<filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="soft" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.2"/></filter>
<filter id="shadow" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="5" stdDeviation="5" flood-color="#000" flood-opacity=".65"/></filter>
'''


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" width="{S}" height="{S}"><defs>{DEFS}</defs>{body}</svg>'


def pts(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(a[i] + (b[i] - a[i]) * t):02X}" for i in range(3))


def gem(outline, dark, mid, light, glow, inner=0.52, extra=""):
    """Faceted gem: outline is a list of (x, y) around the centre (C, C)."""
    n = len(outline)
    inner_pts = [(C + (x - C) * inner, C + (y - C) * inner - 4) for x, y in outline]
    lx, ly = -0.55, -0.83  # light direction (from top-left)
    facets = ""
    for i in range(n):
        a, b = outline[i], outline[(i + 1) % n]
        ia, ib = inner_pts[i], inner_pts[(i + 1) % n]
        mx, my = (a[0] + b[0]) / 2 - C, (a[1] + b[1]) / 2 - C
        d = math.hypot(mx, my) or 1
        t = (mx / d * lx + my / d * ly + 1) / 2  # 0 dark .. 1 lit
        col = mix(dark, mid, min(1, t * 1.5)) if t < 0.66 else mix(mid, light, (t - 0.66) * 2.2)
        facets += f'<polygon points="{pts([a, b, ib, ia])}" fill="{col}" stroke="{mix(dark, "#000000", .3)}" stroke-width="1.2" stroke-linejoin="round"/>'
    table = f'<polygon points="{pts(inner_pts)}" fill="{mix(mid, light, .35)}" stroke="{light}" stroke-opacity=".7" stroke-width="1.5"/>'
    # table sheen
    ys = [p[1] for p in inner_pts]; xs = [p[0] for p in inner_pts]
    sheen = f'<polygon points="{pts([(min(xs) + 6, min(ys) + 10), (max(xs) - 22, min(ys) + 4), (min(xs) + 16, max(ys) - 18)])}" fill="#fff" opacity=".28"/>'
    halo = f'<circle cx="{C}" cy="{C}" r="118" fill="{glow}" opacity=".22" filter="url(#soft)"/>'
    spark = f'<path d="M{C - 46},{C - 62} l4,-14 l4,14 l14,4 l-14,4 l-4,14 l-4,-14 l-14,-4 z" fill="#fff" opacity=".9"/>'
    return svg(f'{halo}<g filter="url(#shadow)">{facets}{table}{sheen}{extra}</g>{spark}')


def regular(n, r, rot=-90, sx=1.0, sy=1.0):
    return [(C + r * sx * math.cos(math.radians(rot + 360 * i / n)), C + r * sy * math.sin(math.radians(rot + 360 * i / n))) for i in range(n)]


def flame(cx, base_y, w, h, lean=0.0):
    """Teardrop flame path with a curled tip."""
    return (f"M{cx},{base_y} C{cx - w},{base_y} {cx - w * 1.1},{base_y - h * .45} {cx - w * .35 + lean * w},{base_y - h * .72} "
            f"C{cx - w * .2 + lean * w},{base_y - h * .86} {cx - w * .05 + lean * w},{base_y - h * .93} {cx + lean * w * 1.6},{base_y - h} "
            f"C{cx + w * .35 + lean * w},{base_y - h * .78} {cx + w * 1.15},{base_y - h * .5} {cx + w},{base_y - h * .22} "
            f"C{cx + w * .9},{base_y - h * .05} {cx + w * .5},{base_y} {cx},{base_y} Z")


def fire(cx, base_y, w, h, lean=0.0):
    return (f'<path d="{flame(cx, base_y, w, h, lean)}" fill="url(#fireV)" filter="url(#glow)"/>'
            f'<path d="{flame(cx, base_y - h * .02, w * .55, h * .62, lean * .6)}" fill="url(#fireCore)"/>')


def halo(kind="halo", r=124):
    return f'<circle cx="{C}" cy="{C}" r="{r}" fill="url(#{kind})"/>'


SYMS = {}

# ---- lows: ember stones ----
SYMS["L1"] = gem(regular(6, 92, -90, 0.92, 1.0), "#6E0820", "#E8203F", "#FF9AA8", "#FF2E4D")  # ruby, hexagon
SYMS["L2"] = gem(regular(10, 90, -90, 0.88, 1.0), "#7A3400", "#FF8A1A", "#FFD98A", "#FF9A1F")  # amber, round cut
SYMS["L3"] = gem([(C, C - 100), (C + 78, C - 8), (C, C + 100), (C - 78, C - 8)], "#7A5600", "#FFC81F", "#FFF4B0", "#FFD23F", inner=0.5)  # topaz, kite
SYMS["L4"] = gem([(C - 70, C - 86), (C + 70, C - 86), (C + 92, C - 10), (C, C + 98), (C - 92, C - 10)], "#3E0B33", "#B62A82", "#F59AD0", "#C2338A")  # garnet, shield
crack = (f'<path d="M{C - 30},{C - 44} l14,22 l-10,16 l20,18 l-6,24" fill="none" stroke="url(#fireV)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)"/>'
         f'<path d="M{C + 4},{C - 6} l22,-10 l10,12" fill="none" stroke="#FFB020" stroke-width="3.5" stroke-linecap="round" filter="url(#glow)"/>')
SYMS["L5"] = gem([(C - 50, C - 94), (C + 50, C - 94), (C + 86, C - 56), (C + 86, C + 56), (C + 50, C + 94), (C - 50, C + 94), (C - 86, C + 56), (C - 86, C - 56)],
                 "#0E0B13", "#3A3347", "#8E86A6", "#7A6CFF", inner=0.6, extra=crack)  # obsidian, emerald cut

# ---- H4 cinder ring ----
ring = (f'<g filter="url(#shadow)"><ellipse cx="{C}" cy="{C + 34}" rx="74" ry="62" fill="none" stroke="url(#goldH)" stroke-width="24"/>'
        f'<ellipse cx="{C}" cy="{C + 34}" rx="74" ry="62" fill="none" stroke="#FFF3BE" stroke-opacity=".55" stroke-width="3" transform="translate(0,-9)"/>'
        f'<ellipse cx="{C}" cy="{C + 34}" rx="62" ry="50" fill="none" stroke="#5A3204" stroke-opacity=".7" stroke-width="2.5"/>'
        f'<path d="M{C - 34},{C - 36} L{C - 22},{C - 70} L{C + 22},{C - 70} L{C + 34},{C - 36} L{C + 20},{C - 16} L{C - 20},{C - 16} Z" fill="url(#gold)" stroke="#6A3C05" stroke-width="2"/></g>'
        f'<g filter="url(#glow)"><polygon points="{pts([(C, C - 104), (C + 30, C - 74), (C + 18, C - 40), (C - 18, C - 40), (C - 30, C - 74)])}" fill="url(#fireV)"/>'
        f'<polygon points="{pts([(C, C - 92), (C + 14, C - 72), (C, C - 50), (C - 14, C - 72)])}" fill="#FFE9A0" opacity=".85"/></g>'
        f'<path d="M{C - 60},{C - 78} l3,-10 l3,10 l10,3 l-10,3 l-3,10 l-3,-10 l-10,-3 z" fill="#FFD34A"/>'
        f'<circle cx="{C + 58}" cy="{C - 86}" r="4" fill="#FF7A2A"/><circle cx="{C + 72}" cy="{C - 58}" r="2.5" fill="#FFB020"/>')
SYMS["H4"] = svg(halo() + ring)

# ---- H3 flame chalice ----
chalice = (f'<g filter="url(#shadow)">'
           f'<path d="M{C - 62},{C - 22} L{C + 62},{C - 22} C{C + 60},{C + 34} {C + 30},{C + 52} {C + 10},{C + 56} L{C + 10},{C + 80} L{C + 44},{C + 96} L{C + 44},{C + 108} L{C - 44},{C + 108} L{C - 44},{C + 96} L{C - 10},{C + 80} L{C - 10},{C + 56} C{C - 30},{C + 52} {C - 60},{C + 34} {C - 62},{C - 22} Z" fill="url(#goldH)" stroke="#6A3C05" stroke-width="2.5" stroke-linejoin="round"/>'
           f'<ellipse cx="{C}" cy="{C - 22}" rx="62" ry="13" fill="#3A1C02" stroke="url(#gold)" stroke-width="5"/>'
           f'<rect x="{C - 16}" y="{C + 60}" width="32" height="9" rx="4" fill="#FFF0B0" opacity=".8"/>'
           f'<polygon points="{pts([(C, C + 2), (C + 14, C + 18), (C, C + 36), (C - 14, C + 18)])}" fill="url(#fireV)" stroke="#6A3C05" stroke-width="2"/>'
           f'<path d="M{C - 48},{C - 8} C{C - 46},{C + 22} {C - 30},{C + 38} {C - 22},{C + 42}" fill="none" stroke="#FFF7D6" stroke-opacity=".7" stroke-width="5" stroke-linecap="round"/></g>')
SYMS["H3"] = svg(halo() + fire(C - 22, C - 18, 22, 62, -0.2) + fire(C + 24, C - 18, 20, 54, 0.25) + fire(C, C - 16, 30, 96, 0.05) + chalice.replace('<ellipse cx="128.0" cy="106.0" rx="62" ry="13" fill="#3A1C02"', '<ellipse cx="128.0" cy="106.0" rx="62" ry="13" fill="#3A1C02" fill-opacity=".0"'))

# ---- H2 burning sceptre ----
sceptre = (f'<g transform="rotate(38 {C} {C})"><g filter="url(#shadow)">'
           f'<rect x="{C - 8}" y="{C - 40}" width="16" height="152" rx="6" fill="url(#goldH)" stroke="#6A3C05" stroke-width="2"/>'
           f'<rect x="{C - 13}" y="{C - 44}" width="26" height="12" rx="4" fill="url(#gold)" stroke="#6A3C05" stroke-width="2"/>'
           f'<rect x="{C - 12}" y="{C + 20}" width="24" height="9" rx="3" fill="url(#gold)" stroke="#6A3C05" stroke-width="1.5"/>'
           f'<rect x="{C - 12}" y="{C + 62}" width="24" height="9" rx="3" fill="url(#gold)" stroke="#6A3C05" stroke-width="1.5"/>'
           f'<path d="M{C - 14},{C + 108} L{C + 14},{C + 108} L{C},{C + 126} Z" fill="url(#gold)" stroke="#6A3C05" stroke-width="2"/></g>'
           + fire(C, C - 30, 40, 96, 0.12) +
           f'<g filter="url(#shadow)"><path d="M{C - 30},{C - 50} C{C - 34},{C - 70} {C - 22},{C - 80} {C - 20},{C - 62} L{C - 8},{C - 84} L{C},{C - 62} L{C + 8},{C - 84} L{C + 20},{C - 62} C{C + 22},{C - 80} {C + 34},{C - 70} {C + 30},{C - 50} Z" fill="url(#gold)" stroke="#6A3C05" stroke-width="2" stroke-linejoin="round"/>'
           f'<circle cx="{C}" cy="{C - 58}" r="9" fill="url(#fireV)" stroke="#FFF0B0" stroke-width="2"/></g></g>')
SYMS["H2"] = svg(halo() + sceptre)

# ---- H1 Ash King mask ----
mask = (f'<g filter="url(#shadow)">'
        # crown spikes
        f'<path d="M{C - 70},{C - 40} L{C - 78},{C - 104} L{C - 44},{C - 70} L{C - 26},{C - 116} L{C},{C - 76} L{C + 26},{C - 116} L{C + 44},{C - 70} L{C + 78},{C - 104} L{C + 70},{C - 40} Z" fill="url(#gold)" stroke="#6A3C05" stroke-width="2.5" stroke-linejoin="round"/>'
        # face
        f'<path d="M{C - 72},{C - 46} L{C + 72},{C - 46} C{C + 80},{C + 6} {C + 66},{C + 50} {C + 34},{C + 84} L{C + 12},{C + 110} L{C - 12},{C + 110} L{C - 34},{C + 84} C{C - 66},{C + 50} {C - 80},{C + 6} {C - 72},{C - 46} Z" fill="url(#ash)" stroke="#16121A" stroke-width="3" stroke-linejoin="round"/>'
        f'<path d="M{C},{C - 46} L{C + 72},{C - 46} C{C + 80},{C + 6} {C + 66},{C + 50} {C + 34},{C + 84} L{C + 12},{C + 110} L{C},{C + 110} Z" fill="#000" opacity=".28"/>'
        # brow band
        f'<path d="M{C - 74},{C - 48} L{C + 74},{C - 48} L{C + 70},{C - 30} L{C - 70},{C - 30} Z" fill="url(#goldH)" stroke="#6A3C05" stroke-width="2"/>'
        # nose ridge and mouth slits
        f'<path d="M{C - 6},{C - 30} L{C + 6},{C - 30} L{C + 12},{C + 36} L{C},{C + 48} L{C - 12},{C + 36} Z" fill="#3A3442" stroke="#16121A" stroke-width="2"/>'
        f'<g stroke="#16121A" stroke-width="5" stroke-linecap="round"><line x1="{C - 20}" y1="{C + 66}" x2="{C - 20}" y2="{C + 88}"/><line x1="{C - 7}" y1="{C + 68}" x2="{C - 7}" y2="{C + 98}"/><line x1="{C + 7}" y1="{C + 68}" x2="{C + 7}" y2="{C + 98}"/><line x1="{C + 20}" y1="{C + 66}" x2="{C + 20}" y2="{C + 88}"/></g>'
        f'</g>'
        # eyes: burning
        f'<g filter="url(#glow)"><path d="M{C - 58},{C - 8} L{C - 18},{C + 2} L{C - 24},{C + 24} L{C - 52},{C + 14} Z" fill="url(#fireCore)"/><path d="M{C + 58},{C - 8} L{C + 18},{C + 2} L{C + 24},{C + 24} L{C + 52},{C + 14} Z" fill="url(#fireCore)"/></g>'
        f'<path d="M{C - 58},{C - 8} L{C - 18},{C + 2} L{C - 24},{C + 24} L{C - 52},{C + 14} Z" fill="none" stroke="#FF3D6E" stroke-width="3"/><path d="M{C + 58},{C - 8} L{C + 18},{C + 2} L{C + 24},{C + 24} L{C + 52},{C + 14} Z" fill="none" stroke="#FF3D6E" stroke-width="3"/>'
        # ember cracks
        f'<path d="M{C + 40},{C - 28} l-8,14 l10,10" fill="none" stroke="#FF7A2A" stroke-width="3" stroke-linecap="round" filter="url(#glow)"/>'
        f'<path d="M{C - 46},{C + 34} l10,12 l-4,14" fill="none" stroke="#FF7A2A" stroke-width="3" stroke-linecap="round" filter="url(#glow)"/>'
        # crown jewels
        f'<circle cx="{C}" cy="{C - 39}" r="6" fill="url(#fireV)" stroke="#FFF0B0" stroke-width="1.5"/><circle cx="{C - 40}" cy="{C - 39}" r="4" fill="#FF3D6E"/><circle cx="{C + 40}" cy="{C - 39}" r="4" fill="#FF3D6E"/>')
SYMS["H1"] = svg(halo() + fire(C - 50, C - 60, 16, 46, -0.3) + fire(C + 50, C - 60, 16, 46, 0.3) + mask)

# ---- S crown scatter ----
crown = (f'<g filter="url(#shadow)">'
         f'<path d="M{C - 84},{C + 44} L{C - 98},{C - 44} L{C - 50},{C - 2} L{C - 30},{C - 74} L{C},{C - 10} L{C + 30},{C - 74} L{C + 50},{C - 2} L{C + 98},{C - 44} L{C + 84},{C + 44} Z" fill="url(#goldV)" stroke="#5A3204" stroke-width="3" stroke-linejoin="round"/>'
         f'<path d="M{C - 84},{C + 44} L{C - 98},{C - 44} L{C - 50},{C - 2} L{C - 30},{C - 74} L{C},{C - 10} L{C},{C + 44} Z" fill="#fff" opacity=".16"/>'
         f'<rect x="{C - 88}" y="{C + 40}" width="176" height="34" rx="8" fill="url(#goldH)" stroke="#5A3204" stroke-width="3"/>'
         f'<rect x="{C - 80}" y="{C + 45}" width="160" height="5" rx="2.5" fill="#FFF7D6" opacity=".7"/>'
         f'<circle cx="{C - 98}" cy="{C - 46}" r="9" fill="url(#gold)" stroke="#5A3204" stroke-width="2"/><circle cx="{C + 98}" cy="{C - 46}" r="9" fill="url(#gold)" stroke="#5A3204" stroke-width="2"/>'
         f'<circle cx="{C - 30}" cy="{C - 78}" r="10" fill="url(#gold)" stroke="#5A3204" stroke-width="2"/><circle cx="{C + 30}" cy="{C - 78}" r="10" fill="url(#gold)" stroke="#5A3204" stroke-width="2"/></g>'
         f'<g filter="url(#glow)"><polygon points="{pts([(C, C + 44), (C + 13, C + 57), (C, C + 70), (C - 13, C + 57)])}" fill="url(#fireV)" stroke="#FFF0B0" stroke-width="1.5"/>'
         f'<circle cx="{C - 50}" cy="{C + 57}" r="7" fill="#FF3D6E" stroke="#FFF0B0" stroke-width="1.5"/><circle cx="{C + 50}" cy="{C + 57}" r="7" fill="#FF3D6E" stroke="#FFF0B0" stroke-width="1.5"/></g>')
SYMS["S"] = svg(halo("haloGold", 126) + fire(C - 56, C + 10, 22, 84, -0.25) + fire(C + 56, C + 10, 22, 84, 0.25) + fire(C, C + 4, 34, 118, 0.04) + crown)

# ---- W ash wild ----
wild = (f'<g filter="url(#shadow)"><polygon points="{pts(regular(8, 104, -67.5, 1.0, 0.86))}" fill="url(#obs)" stroke="url(#fire)" stroke-width="6" stroke-linejoin="round"/>'
        f'<polygon points="{pts(regular(8, 90, -67.5, 1.0, 0.84))}" fill="none" stroke="#FFB020" stroke-opacity=".35" stroke-width="2"/></g>'
        f'<path d="M{C - 70},{C + 40} C{C - 30},{C + 62} {C + 30},{C + 62} {C + 70},{C + 40}" fill="none" stroke="#6F687A" stroke-width="3" stroke-linecap="round" opacity=".7"/>'
        f'<path d="M{C - 70},{C - 40} C{C - 30},{C - 62} {C + 30},{C - 62} {C + 70},{C - 40}" fill="none" stroke="#6F687A" stroke-width="3" stroke-linecap="round" opacity=".7"/>'
        f'<text x="{C}" y="{C + 22}" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="62" letter-spacing="1" fill="url(#fireV)" stroke="#2A0A10" stroke-width="2.5" paint-order="stroke" filter="url(#glow)">WILD</text>'
        f'<text x="{C}" y="{C + 22}" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="62" letter-spacing="1" fill="url(#fireV)" stroke="#2A0A10" stroke-width="2.5" paint-order="stroke">WILD</text>')
SYMS["W"] = svg(halo() + wild)

# ---- P phoenix ----
def wing(sign):
    x = lambda v: C + sign * v
    feathers = ""
    for i, (tipx, tipy, w) in enumerate([(112, -92, 26), (118, -50, 24), (110, -10, 22), (92, 24, 20)]):
        feathers += (f'<path d="M{x(14)},{C + 6} C{x(tipx * .45)},{C + tipy * .9 - 6} {x(tipx * .8)},{C + tipy - 4} {x(tipx)},{C + tipy} '
                     f'C{x(tipx * .82)},{C + tipy + w} {x(tipx * .45)},{C + tipy * .35 + w} {x(14)},{C + 30} Z" fill="url(#fireV)" stroke="#8A1230" stroke-width="2" stroke-linejoin="round"/>')
    return feathers

phoenix = (f'<g filter="url(#glow)">{wing(-1)}{wing(1)}</g>'
           # tail
           f'<g filter="url(#glow)"><path d="M{C - 12},{C + 34} C{C - 40},{C + 70} {C - 34},{C + 100} {C - 50},{C + 118} C{C - 14},{C + 104} {C - 6},{C + 76} {C},{C + 52} C{C + 6},{C + 76} {C + 14},{C + 104} {C + 50},{C + 118} C{C + 34},{C + 100} {C + 40},{C + 70} {C + 12},{C + 34} Z" fill="url(#fire)" stroke="#8A1230" stroke-width="2" stroke-linejoin="round"/>'
           f'<path d="M{C},{C + 50} L{C + 7},{C + 104} L{C},{C + 124} L{C - 7},{C + 104} Z" fill="url(#fireCore)"/></g>'
           # body and head
           f'<g filter="url(#shadow)"><path d="M{C},{C - 46} C{C + 24},{C - 30} {C + 26},{C + 22} {C},{C + 56} C{C - 26},{C + 22} {C - 24},{C - 30} {C},{C - 46} Z" fill="url(#fireCore)" stroke="#B8401A" stroke-width="2"/>'
           f'<circle cx="{C}" cy="{C - 56}" r="20" fill="url(#fireCore)" stroke="#B8401A" stroke-width="2"/>'
           f'<path d="M{C - 8},{C - 50} L{C + 8},{C - 50} L{C},{C - 28} Z" fill="#7A2A08"/>'
           f'<path d="M{C - 6},{C - 74} C{C - 16},{C - 96} {C - 4},{C - 112} {C - 2},{C - 118} C{C + 2},{C - 104} {C + 14},{C - 100} {C + 8},{C - 74} Z" fill="url(#fireV)" stroke="#8A1230" stroke-width="1.5"/></g>'
           f'<circle cx="{C - 8}" cy="{C - 60}" r="3.2" fill="#2A0A10"/><circle cx="{C + 8}" cy="{C - 60}" r="3.2" fill="#2A0A10"/>')
SYMS["P"] = svg(halo("haloGold", 127) + phoenix)

os.makedirs(OUT, exist_ok=True)
for name, s in SYMS.items():
    open(os.path.join(OUT, f"{name}.svg"), "w").write(s)
print("wrote", len(SYMS), "symbols")
