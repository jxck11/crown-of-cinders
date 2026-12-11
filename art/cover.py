"""Cover art: the Ash King with wings of fire, in a 3:4 portrait. Writes SVGs to build/cover/.
Variants: cover (art only, for store tiles that add their own title), cover_title (with the game title),
cover_bg and cover_fg (the same picture split into background and character layers)."""
import math, os, random, sys
from lib import *
import symbols as SY
import extras as EX

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/cover"
os.makedirs(OUT, exist_ok=True)
W, H = 1500, 2000
CX = W / 2
PX = 2   # pixels per unit: 3000 x 4000


def jag(R, x0, y0, x1, y1, n=6, amp=14):
    pts = [(x0, y0)]
    for i in range(1, n):
        t = i / n
        nx, ny = -(y1 - y0), (x1 - x0)
        d = math.hypot(nx, ny) or 1
        o = R.uniform(-amp, amp)
        pts.append((lerp(x0, x1, t) + nx / d * o, lerp(y0, y1, t) + ny / d * o))
    pts.append((x1, y1))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


KING_DEFS, KING = SY.ashking(raw=True)
DEFS2 = "".join([
    KING_DEFS, SY.PHX_DEFS, EX.LOGO_DEFS,
    lin("cWall", [(0, "#0A0610"), (.5, "#1C0D1A"), (1, "#2E0C14")]),
    lin("cSky", [(0, "#2A0A14"), (.4, "#8A1E22"), (.75, ORANGE), (1, YELLOW)]),
    rad("cSun", [(0, WHITEHOT, 1), (.18, YELLOW, .95), (.45, ORANGE, .6), (.75, PINK, .22), (1, PINK, 0)]),
    rad("cVig", [(.45, "#000", 0), (1, "#000", .92)], .5, .45, .8),
    lin("cPil", [(0, "#07050A"), (.4, "#2A1622"), (.55, "#4A2230"), (.7, "#1E0E18"), (1, "#060308")], 0, 0, 1, 0),
    lin("cFade", [(0, "#0A0508", 0), (.55, "#0A0508", .78), (1, "#070306", .97)]),
    lin("cloak", [(0, "#2A1420"), (.5, "#14090F"), (1, "#060306")]),
    lin("plate", [(0, "#6A5F7C"), (.3, "#2E2638"), (1, "#0B0810")], 0, 0, .6, 1),
    lin("plateR", [(0, "#3E3549"), (.4, "#1D1726"), (1, "#07050A")], 1, 0, .4, 1),
    '<filter id="c6" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>'
    '<filter id="c16" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="16"/></filter>'
    '<filter id="c40" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="40"/></filter>'
    '<filter id="cSh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="18" stdDeviation="22" flood-color="#000" flood-opacity=".75"/></filter>',
    '<filter id="cSmoke" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".0024 .005" numOctaves="5" seed="12"/>'
    '<feColorMatrix values="0 0 0 0 1  0 0 0 0 .42  0 0 0 0 .22  0 0 0 1.5 -.6"/></filter>',
    '<filter id="cGrain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".7" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .08 0"/></filter>',
    '<clipPath id="cArch"><path d="M330,2000 V900 Q330,380 750,90 Q1170,380 1170,900 V2000 Z"/></clipPath>',
])


def background(X0=0, WW=W, offs=(640,), lift=False):
    """X0 and WW widen the wall to the left and right of the 1500 wide centre; offs are the pillar positions."""
    R = random.Random(17)
    arch = "M330,2000 V900 Q330,380 750,90 Q1170,380 1170,900 V2000 Z"
    b = f'<rect x="{X0}" width="{WW}" height="{H}" fill="url(#cWall)"/>'
    for y in range(0, H, 110):
        b += f'<line x1="{X0}" y1="{y}" x2="{X0 + WW}" y2="{y}" stroke="#000" stroke-opacity=".35" stroke-width="4"/>'
        for x in range(X0 - X0 % 190 + (0 if (y // 110) % 2 else 95), X0 + WW, 190):
            b += f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + 110}" stroke="#000" stroke-opacity=".25" stroke-width="3"/>'
    # the great window, blazing
    b += f'<path d="{arch}" fill="url(#cSky)"/>'
    b += f'<g clip-path="url(#cArch)"><circle cx="{CX}" cy="760" r="900" fill="url(#cSun)"/>'
    # rays from behind the king
    rays = ""
    for i in range(26):
        a = math.radians(i * 360 / 26 + R.uniform(-4, 4))
        wdt = math.radians(R.uniform(2.2, 5))
        r1 = R.uniform(900, 1500)
        rays += f'<polygon points="{CX},{760} {CX + r1 * math.cos(a - wdt):.0f},{760 + r1 * math.sin(a - wdt):.0f} {CX + r1 * math.cos(a + wdt):.0f},{760 + r1 * math.sin(a + wdt):.0f}" fill="{PALE}" opacity="{R.uniform(.10, .26):.2f}"/>'
    b += f'<g filter="url(#c16)">{rays}</g>'
    # tracery
    for x in (540, 960):
        b += f'<rect x="{x - 11}" y="0" width="22" height="{H}" fill="#08040A" opacity=".85"/>'
    b += f'<circle cx="{CX}" cy="430" r="150" fill="none" stroke="#08040A" stroke-width="24" opacity=".85"/>'
    for a in range(0, 360, 45):
        b += f'<line x1="{CX}" y1="430" x2="{CX + 150 * math.cos(math.radians(a))}" y2="{430 + 150 * math.sin(math.radians(a))}" stroke="#08040A" stroke-width="11" opacity=".85"/>'
    b += '</g>'
    b += f'<path d="{arch}" fill="none" stroke="#05030A" stroke-width="80"/>'
    b += f'<path d="{arch}" fill="none" stroke="#5A3A4A" stroke-width="10" opacity=".8" transform="translate(-28,-8)"/>'
    b += f'<path d="{arch}" fill="none" stroke="{AMBER}" stroke-width="12" opacity=".8" filter="url(#c6)"/>'
    b += f'<path d="{arch}" fill="none" stroke="url(#goldD)" stroke-width="5" opacity=".9"/>'
    # pillars at the edges
    for sx, off in [(s, o) for o in offs for s in (-1, 1)]:
        x = CX + sx * off - 110
        b += f'<rect x="{x}" y="0" width="220" height="{H}" fill="url(#cPil)"/>'
        for fx in (.2, .4, .6, .8):
            b += f'<rect x="{x + 220 * fx - 3}" y="0" width="6" height="{H}" fill="#000" opacity=".4"/>'
        for y in (210, 1560):
            b += f'<rect x="{x - 26}" y="{y}" width="272" height="70" fill="#1D1220" stroke="#000" stroke-width="5"/><rect x="{x - 26}" y="{y}" width="272" height="10" fill="url(#goldH)" opacity=".9"/><rect x="{x - 26}" y="{y + 60}" width="272" height="10" fill="url(#goldH)" opacity=".6"/>'
        cr = [jag(R, x + R.uniform(40, 180), R.uniform(350, 1300), x + R.uniform(30, 190), R.uniform(350, 1300) + R.uniform(160, 320), 6, 26) for _ in range(4)]
        b += f'<path d="{" ".join(cr)}" fill="none" stroke="{AMBER}" stroke-width="16" opacity=".6" filter="url(#c6)"/><path d="{" ".join(cr)}" fill="none" stroke="url(#fireD)" stroke-width="5"/><path d="{" ".join(cr)}" fill="none" stroke="{PALE}" stroke-width="1.6"/>'
    b += f'<rect x="{X0}" width="{WW}" height="{H}" filter="url(#cSmoke)" opacity=".5"/>'
    # the blaze behind the king: this is what his silhouette reads against
    b += f'<circle cx="{CX}" cy="640" r="1000" fill="url(#cSun)" opacity=".9"/>'
    b += f'<g filter="url(#c16)" opacity=".8">{rays}</g>'
    if lift:  # warm light out to the edges, for tiles shown on a dark page
        b += f'<rect x="{X0}" width="{WW}" height="{H}" fill="{ORANGE}" opacity=".16"/>'
        for sx in (-1, 1):
            for off, yy, rr in ((1090, 820, 760), (1540, 1000, 820)):
                b += f'<circle cx="{CX + sx * off}" cy="{yy}" r="{rr}" fill="url(#cSun)" opacity=".42"/>'
    return b


def character():
    R = random.Random(4)
    c = ""
    # ---- wings of fire behind him ----
    s = 3.1
    wings = SY.wing(-1, (30, 262), (176, 104), 1.0, (11, 9, 7), arm=False) + SY.wing(1, (30, 262), (176, 104), 1.0, (11, 9, 7), arm=False)
    c += f'<g transform="translate({CX - 256 * s},{1010 - 262 * s}) scale({s})"><g filter="url(#glow)">{wings}</g></g>'
    # ---- cloak and high collar ----
    c += '<g filter="url(#cSh)">'
    c += f'<path d="M{CX - 150},1040 L{CX - 330},1120 L{CX - 640},1330 L{CX - 760},2000 L{CX + 760},2000 L{CX + 640},1330 L{CX + 330},1120 L{CX + 150},1040 Z" fill="url(#cloak)" stroke="#000" stroke-width="8" stroke-linejoin="round"/>'
    for sx in (-1, 1):
        # collar blade
        c += (f'<path d="M{CX + sx * 120},1180 L{CX + sx * 330},800 L{CX + sx * 372},1010 L{CX + sx * 300},1230 Z" fill="url(#{"plate" if sx < 0 else "plateR"})" stroke="#000" stroke-width="7" stroke-linejoin="round"/>'
              f'<path d="M{CX + sx * 330},800 L{CX + sx * 372},1010 L{CX + sx * 300},1230" fill="none" stroke="url(#goldD)" stroke-width="9" stroke-linejoin="round"/>')
        # three overlapping shoulder plates, each with a gold rim and a spike
        for k, (ox, oy, sc) in enumerate(((520, 1330, 1.0), (430, 1250, .86), (340, 1180, .72))):
            x, y = CX + sx * ox, oy
            pts = [(x - sx * 190 * sc, y + 40 * sc), (x - sx * 120 * sc, y - 120 * sc), (x + sx * 40 * sc, y - 200 * sc), (x + sx * 200 * sc, y - 60 * sc), (x + sx * 230 * sc, y + 150 * sc), (x - sx * 40 * sc, y + 200 * sc)]
            c += f'<polygon points="{P(pts)}" fill="url(#{"plate" if sx < 0 else "plateR"})" stroke="#000" stroke-width="7" stroke-linejoin="round"/>'
            c += f'<polyline points="{P([pts[0], pts[1], pts[2], pts[3]])}" fill="none" stroke="url(#goldD)" stroke-width="{11 * sc + 3}" stroke-linejoin="round" stroke-linecap="round"/>'
            c += f'<polygon points="{P([pts[1], pts[2], (x + sx * 20 * sc, y - 60 * sc), (x - sx * 80 * sc, y - 20 * sc)])}" fill="#fff" opacity="{.10 if sx < 0 else .04}"/>'
            cr = jag(R, x - sx * 60 * sc, y - 60 * sc, x + sx * 120 * sc, y + 100 * sc, 5, 22 * sc)
            c += f'<path d="{cr}" fill="none" stroke="{ORANGE}" stroke-width="14" opacity=".6" filter="url(#c6)"/><path d="{cr}" fill="none" stroke="url(#fireD)" stroke-width="4.5" stroke-linejoin="round"/><path d="{cr}" fill="none" stroke="{PALE}" stroke-width="1.5"/>'
            if k == 0:
                sp = [(x + sx * 60 * sc, y - 190 * sc), (x + sx * 250 * sc, y - 330 * sc), (x + sx * 170 * sc, y - 90 * sc)]
                c += f'<polygon points="{P(sp)}" fill="url(#gold)" stroke="{GOLD_INK}" stroke-width="6" stroke-linejoin="round"/><polygon points="{P([sp[1], sp[2], ((sp[0][0] + sp[2][0]) / 2, (sp[0][1] + sp[2][1]) / 2)])}" fill="#6E3A05" opacity=".4"/>'
    # chest: gold chain of office with an ember stone
    c += f'<path d="M{CX - 300},1190 Q{CX},1400 {CX + 300},1190" fill="none" stroke="{GOLD_INK}" stroke-width="34"/><path d="M{CX - 300},1190 Q{CX},1400 {CX + 300},1190" fill="none" stroke="url(#goldH)" stroke-width="24"/>'
    c += '</g>'
    c += f'<g transform="translate({CX - 256 * .8},{1292 - 136 * .8}) scale(.8)">{gem([(256, 44), (326, 96), (340, 170), (256, 222), (172, 170), (186, 96)], ("#5A0618", "#C22A1C", ORANGE, AMBER, PALE), cx=256, cy=136, seed=21, table=.5)}</g>'
    # neck shadow under the mask
    c += f'<ellipse cx="{CX}" cy="1150" rx="210" ry="90" fill="#000" opacity=".6" filter="url(#c16)"/>'
    # ---- the mask and crown ----
    k = 2.2
    c += f'<circle cx="{CX}" cy="700" r="560" fill="url(#halo)" opacity=".6"/>'
    c += f'<g transform="translate({CX - 256 * k},{118}) scale({k})">{KING}</g>'
    return c


def foreground_fx(X0=0, WW=W, n=1.0):
    R = random.Random(9)
    f = ""
    # fire along the bottom edge and rising embers
    for i in range(int(12 * n)):
        fx = R.uniform(X0 - 40, X0 + WW + 40)
        f += f'<g opacity="{R.uniform(.55, .9):.2f}" filter="url(#c6)">{flames(fx, H + 30, R.uniform(50, 90), R.uniform(150, 300), seed=100 + i, licks=3, glow=False)}</g>'
    em = ""
    for i in range(int(420 * n)):
        x = R.uniform(X0, X0 + WW); y = H - abs(R.gauss(0, H * .5)); r = R.uniform(1.6, 7)
        col = R.choice([AMBER, ORANGE, PINK, PALE, YELLOW]); o = R.uniform(.35, 1)
        if r > 4:
            em += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r * 2.6:.1f}" fill="{ORANGE}" opacity="{o * .4:.2f}" filter="url(#c6)"/>'
        em += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{col}" opacity="{o:.2f}"/>'
    return f, em


def write(name, body, box=None, px=None):
    x0, y0, w, h = box or (0, 0, W, H)
    pw, ph = px or (W * PX, H * PX)
    open(os.path.join(OUT, name + ".svg"), "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" width="{pw}" height="{ph}"><defs>{DEFS}{DEFS2}</defs>{body}</svg>')


bg = background()
ch = character()
fire, embers = foreground_fx()
finish = f'<rect width="{W}" height="{H}" filter="url(#cGrain)" style="mix-blend-mode:overlay"/><rect width="{W}" height="{H}" fill="url(#cVig)"/>'
title = (f'<rect x="0" y="1200" width="{W}" height="800" fill="url(#cFade)"/>'
         + EX.word("CROWN", CX, 1560, 318, 4)
         + f'<rect x="{CX - 560}" y="1612" width="440" height="9" rx="4" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="2"/><rect x="{CX + 120}" y="1612" width="440" height="9" rx="4" fill="url(#goldH)" stroke="{GOLD_INK}" stroke-width="2"/>'
         + EX.word("OF", CX, 1650, 96, 10, "url(#logoFire)", "Cinzel Bold", 7)
         + EX.word("CINDERS", CX, 1860, 252, 6))
write("cover", bg + ch + fire + embers + finish)
write("cover_title", bg + ch + fire + title + embers + finish)
write("cover_bg", bg + finish)
write("cover_fg", ch + fire + embers)
# ---- store tile layers: no wording, no dark edges on the backgrounds, character on a transparent layer ----
# 3:4 tile at four times 408x546; the box trims the 1500x2000 picture to that shape
TB = (2.75, 0, 1494.5, 2000)
write("tile_bg_3x4", bg, TB, (1632, 2184))
write("tile_fg_3x4", ch, TB, (1632, 2184))
# 16:9 cover at four times 640x360, with a wider wall and two more pairs of pillars
write("tile_bg_16x9", background(-1028, 3556, (640, 1090, 1540), lift=True), (-1028, 0, 3556, 2000), (2560, 1440))
write("tile_fg_16x9", ch, (-1028, 0, 3556, 2000), (2560, 1440))
# finished 16:9 cover at 3840x2160, with and without the title
WB = (-1028, 0, 3556, 2000)
bgw = background(-1028, 3556, (640, 1090, 1540), lift=True)
firew, embersw = foreground_fx(-1028, 3556, 2.4)
finw = f'<rect x="-1028" width="3556" height="{H}" filter="url(#cGrain)" style="mix-blend-mode:overlay"/><rect x="-1028" width="3556" height="{H}" fill="url(#cVig)"/>'
titlew = f'<rect x="-1028" y="1200" width="3556" height="800" fill="url(#cFade)"/>' + title[title.index("/>") + 2:]
write("cover_16x9", bgw + ch + firew + embersw + finw, WB, (3840, 2160))
write("cover_16x9_title", bgw + ch + firew + titlew + embersw + finw, WB, (3840, 2160))
print("cover written")
