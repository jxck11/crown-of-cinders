"""Crown of Cinders scene art (backgrounds, board frame, ember tiles, particles), generated in code."""
import math, os, random
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scene")
os.makedirs(OUT, exist_ok=True)

def w(name, s):
    open(os.path.join(OUT, name + ".svg"), "w").write(s)

def background(name, hot):
    R = random.Random(7 if not hot else 11)
    S = 2048
    sky0, sky1, sky2 = ("#07040A", "#1B0D1C", "#3A1420") if not hot else ("#0D0306", "#3A0B14", "#7A1E12")
    glow = "#FF7A2A" if not hot else "#FFB020"
    glow2 = "#FF3D6E"
    d = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" width="{S}" height="{S}"><defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky0}"/><stop offset=".55" stop-color="{sky1}"/><stop offset="1" stop-color="{sky2}"/></linearGradient>
<radialGradient id="core" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{glow}" stop-opacity="{.55 if hot else .34}"/><stop offset=".45" stop-color="{glow2}" stop-opacity="{.22 if hot else .12}"/><stop offset="1" stop-color="{glow2}" stop-opacity="0"/></radialGradient>
<radialGradient id="floor" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{glow}" stop-opacity="{.8 if hot else .5}"/><stop offset=".5" stop-color="{glow2}" stop-opacity=".25"/><stop offset="1" stop-color="{glow2}" stop-opacity="0"/></radialGradient>
<linearGradient id="pillar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#05030A"/><stop offset=".45" stop-color="{'#2A1622' if not hot else '#4A1418'}"/><stop offset=".6" stop-color="{'#1A0D16' if not hot else '#2E0C10'}"/><stop offset="1" stop-color="#040208"/></linearGradient>
<linearGradient id="trim" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4A2A06"/><stop offset=".5" stop-color="#E9A21F"/><stop offset="1" stop-color="#3A2004"/></linearGradient>
<radialGradient id="vig" cx=".5" cy=".5" r=".72"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".88"/></radialGradient>
<filter id="haze" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".0035 .009" numOctaves="4" seed="{3 if not hot else 9}"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 {.45 if not hot else .5}  0 0 0 0 {.3 if not hot else .15}  0 0 0 {.55 if not hot else .8} -.18"/></filter>
<filter id="b6"><feGaussianBlur stdDeviation="6"/></filter><filter id="b2"><feGaussianBlur stdDeviation="2"/></filter><filter id="b30"><feGaussianBlur stdDeviation="30"/></filter>
</defs>
<rect width="{S}" height="{S}" fill="url(#sky)"/>
<ellipse cx="{S/2}" cy="{S*.47}" rx="{S*.62}" ry="{S*.5}" fill="url(#core)"/>
'''
    # distant arches
    for i, x in enumerate([S*.5]):
        d += f'<path d="M{x-560},{S} V{S*.42} Q{x},{S*.02} {x+560},{S*.42} V{S} Z" fill="none" stroke="{glow}" stroke-opacity="{.16 if not hot else .3}" stroke-width="26" filter="url(#b6)"/>'
        d += f'<path d="M{x-640},{S} V{S*.40} Q{x},{-S*.06} {x+640},{S*.40} V{S} Z" fill="none" stroke="#000" stroke-opacity=".55" stroke-width="70"/>'
    d += f'<rect width="{S}" height="{S}" filter="url(#haze)" opacity=".9"/>'
    # pillars (pairs receding to centre)
    for k, (off, pw, op) in enumerate([(930, 230, 1), (700, 150, .92), (540, 100, .8)]):
        for sgn in (-1, 1):
            x = S/2 + sgn*off - pw/2
            d += f'<g opacity="{op}"><rect x="{x}" y="0" width="{pw}" height="{S}" fill="url(#pillar)"/>'
            for fx in (0.2, 0.4, 0.6, 0.8):
                d += f'<rect x="{x+pw*fx-2}" y="0" width="4" height="{S}" fill="#000" opacity=".35"/>'
            for y in (S*.2 + k*60, S*.78 - k*40):
                d += f'<rect x="{x-pw*.08}" y="{y}" width="{pw*1.16}" height="{16-k*3}" fill="url(#trim)" opacity="{.75 if not hot else .95}"/>'
            # brazier
            by = S*.5 + k*36
            bx = x + pw/2
            d += f'<circle cx="{bx}" cy="{by-30}" r="{150-k*30}" fill="url(#floor)" opacity="{.55 if not hot else .85}"/>'
            d += f'<path d="M{bx-34+k*6},{by} h{68-k*12} l-10,26 h-{48-k*12} z" fill="url(#trim)"/>'
            d += f'<path d="M{bx},{by+2} c-40,-10 -30,-50 -8,-70 c0,22 14,26 16,4 c24,24 26,56 -8,66 z" fill="{glow}" filter="url(#b2)"/>'
            d += f'<path d="M{bx},{by+2} c-18,-8 -12,-28 -2,-40 c2,12 8,12 8,0 c12,14 12,32 -6,40 z" fill="#FFF3BE"/></g>'
    # floor glow and ember bed
    d += f'<ellipse cx="{S/2}" cy="{S*1.02}" rx="{S*.75}" ry="{S*.24}" fill="url(#floor)"/>'
    for i in range(260 if not hot else 420):
        x = R.uniform(0, S); y = S - abs(R.gauss(0, S*.32)) ; r = R.uniform(1.2, 4.6)
        c = R.choice(["#FFB020", "#FF7A2A", "#FF3D6E", "#FFE9A0"])
        d += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{c}" opacity="{R.uniform(.25,.95):.2f}"{" filter=\"url(#b2)\"" if r>3.4 else ""}/>'
    d += f'<rect width="{S}" height="{S}" fill="url(#vig)"/></svg>'
    w(name, d)

def frame():
    CW, CH, B = 600, 500, 34   # board, border
    W, H = CW + 2*B + 40, CH + 2*B + 40
    ox, oy = (W-CW)/2, (H-CH)/2
    defs = '''<defs>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF0B0"/><stop offset=".3" stop-color="#F0B030"/><stop offset=".6" stop-color="#8A4E08"/><stop offset=".8" stop-color="#F7C447"/><stop offset="1" stop-color="#6A3A04"/></linearGradient>
<linearGradient id="gv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE9A0"/><stop offset=".5" stop-color="#E9A21F"/><stop offset="1" stop-color="#7A4206"/></linearGradient>
<linearGradient id="panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#170C18" stop-opacity=".93"/><stop offset="1" stop-color="#0A0509" stop-opacity=".96"/></linearGradient>
<linearGradient id="col" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF7A2A" stop-opacity=".0"/><stop offset="1" stop-color="#FF3D6E" stop-opacity=".10"/></linearGradient>
<linearGradient id="fire" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#FF2E5E"/><stop offset=".55" stop-color="#FF7A2A"/><stop offset="1" stop-color="#FFD34A"/></linearGradient>
<filter id="sh" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#000" flood-opacity=".8"/></filter>
<filter id="gl" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="7"/></filter></defs>'''
    head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W*2}" height="{H*2}">{defs}'
    bg = head + f'<rect x="{ox-6}" y="{oy-6}" width="{CW+12}" height="{CH+12}" rx="14" fill="url(#panel)" filter="url(#sh)"/>'
    for c in range(6):
        bg += f'<rect x="{ox+c*100+3}" y="{oy+3}" width="94" height="{CH-6}" rx="8" fill="url(#col)"/>'
        for r in range(5):
            bg += f'<rect x="{ox+c*100+4}" y="{oy+r*100+4}" width="92" height="92" rx="9" fill="#fff" fill-opacity=".018" stroke="#FFB020" stroke-opacity=".07"/>'
    w("frame_bg", bg + "</svg>")
    e = head
    e += f'<rect x="{ox-14}" y="{oy-14}" width="{CW+28}" height="{CH+28}" rx="20" fill="none" stroke="#FF7A2A" stroke-opacity=".5" stroke-width="10" filter="url(#gl)"/>'
    e += f'<rect x="{ox-14}" y="{oy-14}" width="{CW+28}" height="{CH+28}" rx="20" fill="none" stroke="url(#g)" stroke-width="12"/>'
    e += f'<rect x="{ox-7}" y="{oy-7}" width="{CW+14}" height="{CH+14}" rx="14" fill="none" stroke="#2A1206" stroke-width="2.5"/>'
    e += f'<rect x="{ox-20.5}" y="{oy-20.5}" width="{CW+41}" height="{CH+41}" rx="25" fill="none" stroke="#2A1206" stroke-width="2"/>'
    # corner studs
    for cx, cy in [(ox-14, oy-14), (ox+CW+14, oy-14), (ox-14, oy+CH+14), (ox+CW+14, oy+CH+14)]:
        e += f'<g transform="translate({cx},{cy}) rotate(45)"><rect x="-15" y="-15" width="30" height="30" rx="4" fill="url(#g)" stroke="#2A1206" stroke-width="2"/><rect x="-6.5" y="-6.5" width="13" height="13" rx="2" fill="url(#fire)"/></g>'
    # crest: small crown at top centre
    cx, cy = W/2, oy-14
    e += f'<g transform="translate({cx},{cy})"><path d="M-46,8 L-52,-22 L-30,-8 L-17,-30 L0,-10 L17,-30 L30,-8 L52,-22 L46,8 Z" fill="url(#gv)" stroke="#2A1206" stroke-width="2.5" stroke-linejoin="round"/><rect x="-48" y="4" width="96" height="11" rx="4" fill="url(#g)" stroke="#2A1206" stroke-width="2"/><circle cx="0" cy="-2" r="6" fill="url(#fire)"/><circle cx="-26" cy="2" r="3.5" fill="#FF3D6E"/><circle cx="26" cy="2" r="3.5" fill="#FF3D6E"/></g>'
    w("frame_edge", e + "</svg>")

def tiles():
    tiers = {"ember_low": ("#FF7A2A", "#FFB020", "#5A1606"), "ember_mid": ("#FF3D6E", "#FF7A2A", "#5A0618"), "ember_high": ("#FFE9A0", "#FFFFFF", "#8A4E08")}
    for n, (c1, c2, dk) in tiers.items():
        s = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128"><defs>
<radialGradient id="r" cx=".5" cy=".62" r=".62"><stop offset="0" stop-color="{c2}" stop-opacity=".55"/><stop offset=".6" stop-color="{c1}" stop-opacity=".32"/><stop offset="1" stop-color="{dk}" stop-opacity=".5"/></radialGradient>
<linearGradient id="l" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>
<filter id="g" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="4"/></filter></defs>
<rect x="9" y="9" width="110" height="110" rx="13" fill="none" stroke="{c1}" stroke-width="7" filter="url(#g)" opacity=".9"/>
<rect x="9" y="9" width="110" height="110" rx="13" fill="url(#r)"/>
<rect x="9" y="9" width="110" height="110" rx="13" fill="none" stroke="url(#l)" stroke-width="3.5"/></svg>'''
        w(n, s)
    w("win_frame", '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128"><defs><filter id="g" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"/></filter></defs>
<rect x="10" y="10" width="108" height="108" rx="13" fill="none" stroke="#FFE9A0" stroke-width="9" filter="url(#g)"/><rect x="10" y="10" width="108" height="108" rx="13" fill="#FFE9A0" fill-opacity=".12" stroke="#FFF6C2" stroke-width="4"/></svg>''')
    w("spark", '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64"><defs><radialGradient id="r"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#FFE9A0"/><stop offset=".55" stop-color="#FF7A2A" stop-opacity=".6"/><stop offset="1" stop-color="#FF3D6E" stop-opacity="0"/></radialGradient></defs><circle cx="32" cy="32" r="32" fill="url(#r)"/></svg>''')
    w("glow", '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256"><defs><radialGradient id="r"><stop offset="0" stop-color="#FFE9A0" stop-opacity=".95"/><stop offset=".35" stop-color="#FF7A2A" stop-opacity=".55"/><stop offset="1" stop-color="#FF3D6E" stop-opacity="0"/></radialGradient></defs><circle cx="128" cy="128" r="128" fill="url(#r)"/></svg>''')
    w("flame", '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 192" width="128" height="192"><defs><linearGradient id="f" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#FF2E5E"/><stop offset=".55" stop-color="#FF7A2A"/><stop offset="1" stop-color="#FFD34A"/></linearGradient><linearGradient id="c" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#FFB020"/><stop offset="1" stop-color="#FFF6C2"/></linearGradient><filter id="g" x="-30%" y="-20%" width="160%" height="140%"><feGaussianBlur stdDeviation="6"/></filter></defs>
<path d="M64,182 C14,176 6,122 38,84 C44,108 58,104 54,70 C52,44 62,24 78,8 C76,40 112,62 112,116 C112,156 92,180 64,182 Z" fill="url(#f)" filter="url(#g)" opacity=".8"/>
<path d="M64,182 C14,176 6,122 38,84 C44,108 58,104 54,70 C52,44 62,24 78,8 C76,40 112,62 112,116 C112,156 92,180 64,182 Z" fill="url(#f)"/>
<path d="M64,178 C36,174 30,140 48,116 C52,130 62,128 62,108 C62,92 68,80 76,70 C76,92 96,104 94,136 C92,160 80,176 64,178 Z" fill="url(#c)"/></svg>''')
    w("panel", '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 160" width="800" height="320"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF0B0"/><stop offset=".3" stop-color="#F0B030"/><stop offset=".6" stop-color="#8A4E08"/><stop offset=".8" stop-color="#F7C447"/><stop offset="1" stop-color="#6A3A04"/></linearGradient><linearGradient id="p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2A1220" stop-opacity=".96"/><stop offset="1" stop-color="#0C060C" stop-opacity=".96"/></linearGradient><filter id="s" x="-10%" y="-20%" width="120%" height="150%"><feDropShadow dx="0" dy="5" stdDeviation="6" flood-color="#000" flood-opacity=".7"/></filter></defs>
<rect x="14" y="14" width="372" height="132" rx="20" fill="url(#p)" filter="url(#s)"/><rect x="14" y="14" width="372" height="132" rx="20" fill="none" stroke="url(#g)" stroke-width="5"/><rect x="22" y="22" width="356" height="116" rx="14" fill="none" stroke="#FFB020" stroke-opacity=".25" stroke-width="1.5"/></svg>''')

background("bg_base", False)
background("bg_feature", True)
frame(); tiles()
print("scene written")
