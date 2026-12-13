"""Layers for animating the four premium symbols (fox mask, bell, wild lantern, dragon) on the reels.
Layer names and the recipe file follow the game's PremiumSymbol component, so both themes share that code."""
import json, os, sys
from lib import *
import symbols as SY

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/premium"
os.makedirs(OUT, exist_ok=True)
C = 256
L = {}
g = lambda b, f="shadow": f'<g filter="url(#{f})"><g filter="url(#grain)">{b}</g></g>'
H1_T = 'translate(0,14)'
_, KP = SY.mask_parts()
wrapH = lambda b: f'<g transform="{H1_T}">{b}</g>'
L["h1_back"] = f'<circle cx="{C}" cy="250" r="236" fill="url(#haloTeal)" opacity=".8"/>'
L["h1_head"] = wrapH(g(KP["head"]) + KP["crown"])
L["h1_mouth"] = wrapH(KP["mouth"])
L["h1_jaw"] = wrapH(g(KP["jaw"]))
L["h1_eyes"] = wrapH(KP["eyes"])
L["h1_flare"] = wrapH(KP["eye_flare"])
sp = SY.bell_parts()
wrapS = lambda b: f'<g transform="{SY.S_T}">{b}</g>'
L["s_back"] = wrapS(sp["halo"])
L["s_crown"] = wrapS(g(sp["bell"]))
L["s_hot"] = wrapS(sp["hot"])
_, wp = SY.wild_parts()
W_T = f'translate(0,-8) translate({C},{C}) scale(.94) translate({-C},{-C})'
wrapW = lambda b: f'<g transform="{W_T}">{b}</g>'
L["w_back"] = wrapW(wp["halo"])
L["w_plate"] = wrapW(g(wp["plate"]))
L["w_text"] = wrapW(g(wp["text"]))
L["w_hot"] = wrapW(wp["hot"])
pp = SY.dragon_parts()
wrapP = lambda b: f'<g transform="{SY.P_T}">{b}</g>'
L["p_back"] = wrapP(f'<circle cx="{C}" cy="250" r="250" fill="url(#haloTeal)"/>')
L["p_tail"] = wrapP(g(pp["tail"]))
L["p_wing_l"] = wrapP(g(pp["wingL"]))
L["p_wing_r"] = wrapP(g(pp["wingR"]))
L["p_body"] = wrapP(g(pp["body"]))
for n, body in L.items():
    open(os.path.join(OUT, n + ".svg"), "w").write(svg(body))

n01 = lambda x, y: {"x": round(x / 512, 4), "y": round(y / 512, 4)}
th = lambda x, y: (x, y + 14)
ts = lambda x, y: (C + (x - C) * .9, C + (y - C - 6) * .9)
tw = lambda x, y: (C + (x - C) * .94, C + (y - C) * .94 - 8)
tp = lambda x, y: (C + (x - C) * .92, C + (y - C + 6) * .92)
fl = lambda pts, f, k=1.0: [dict(n01(*f(x, y)), height=round(h * k / 512, 4), **({"wide": True} if len(p) and p[0] > 1 else {})) for x, y, h, *p in pts]
anim = {
    "note": "Layers for the four premium symbols of the lantern theme. Same layout as the first theme's file: see PremiumSymbol.svelte.",
    "symbols": {
        "H1": {"layers": ["h1_back", "flames", "h1_head", "h1_mouth", "h1_jaw", "h1_eyes", "h1_flare"], "add": ["h1_flare"], "flames": fl(SY.MASK_FLAMES, th)},
        "S": {"layers": ["s_back", "flame_back", "s_crown", "s_hot", "flames_front"], "add": ["s_hot"], "flame_back": [], "flames_front": []},
        "W": {"layers": ["w_back", "flame_back", "w_plate", "w_text", "w_hot", "flames_front"], "add": ["w_hot"], "text_centre": n01(*tw(256, 274)),
              "flame_back": fl(SY.W_FLAMES, tw, .94), "flames_front": []},
        "P": {"layers": ["p_back", "p_tail", "p_wing_l", "p_wing_r", "p_body"], "add": [],
              "pivots": {"p_wing_l": n01(*tp(C - 110, 236)), "p_wing_r": n01(*tp(C + 110, 236)), "p_tail": n01(*tp(C, 250)), "p_body": n01(*tp(C, 262))}},
    },
}
json.dump(anim, open(os.path.join(os.path.dirname(OUT.rstrip("/")), "premium_anim.json"), "w"), indent=1)
print("premium written", len(L))
