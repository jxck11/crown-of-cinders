"""Layers for animating the four premium symbols (coyote, dynamite, wild sign, golden eagle) on the reels.
Layer names and the recipe file follow the game's PremiumSymbol component, so every theme shares that code."""
import json, os, sys
from lib import *
import symbols as SY

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/premium"
os.makedirs(OUT, exist_ok=True)
C = 256
L = {}
g = lambda b: f'<g filter="url(#shadow)">{b}</g>'
_, KP = SY.mask_parts()
L["h1_back"] = g(SY.H1_TILE())
L["h1_head"] = g(KP["head"]) + KP["crown"]
L["h1_mouth"] = KP["mouth"]
L["h1_jaw"] = g(KP["jaw"])
L["h1_eyes"] = KP["eyes"]
L["h1_flare"] = KP["eye_flare"]
sp = SY.dynamite_parts()
wrapS = lambda b: f'<g transform="{SY.S_T}">{b}</g>'
L["s_back"] = wrapS(sp["halo"])
L["s_crown"] = wrapS(g(sp["bell"]))
L["s_hot"] = wrapS(sp["hot"])
_, wp = SY.wild_parts()
wrapW = lambda b: f'<g transform="{SY.W_T}">{b}</g>'
L["w_back"] = wrapW(wp["halo"])
L["w_plate"] = wrapW(g(wp["plate"]))
L["w_text"] = wrapW(g(wp["text"]))
L["w_hot"] = wrapW(wp["hot"])
pp = SY.eagle_parts()
wrapP = lambda b: f'<g transform="{SY.P_T}">{b}</g>'
L["p_back"] = wrapP(f'<circle cx="{C}" cy="250" r="250" fill="url(#haloSky)"/>' + rays(C, 250, 120, 250, 14, WHITE, .4, 214))
L["p_tail"] = wrapP(g(pp["tail"]))
L["p_wing_l"] = wrapP(g(pp["wingL"]))
L["p_wing_r"] = wrapP(g(pp["wingR"]))
L["p_body"] = wrapP(g(pp["body"]))
for n, body in L.items():
    open(os.path.join(OUT, n + ".svg"), "w").write(svg(body))

n01 = lambda x, y: {"x": round(x / 512, 4), "y": round(y / 512, 4)}
ts = lambda x, y: (C + (x - C) * .92, C + (y - C + 8) * .92)
tw = lambda x, y: (C + (x - C) * .95, C + (y - C) * .95)
tp = lambda x, y: (C + (x - C) * .93, C + (y - C + 10) * .93)
wx, wy = SY.WING_ROOT
fuse = ts(*SY.FUSE_TIP)
anim = {
    "note": "Layers for the four premium symbols of the canyon theme. Same layout as the first theme's file: see PremiumSymbol.svelte.",
    "symbols": {
        "H1": {"layers": ["h1_back", "flames", "h1_head", "h1_mouth", "h1_jaw", "h1_eyes", "h1_flare"], "add": ["h1_flare"], "flames": []},
        "S": {"layers": ["s_back", "flame_back", "s_crown", "s_hot", "flames_front"], "add": ["s_hot"], "flame_back": [],
              "flames_front": [dict(n01(fuse[0], fuse[1] + 14), height=round(96 / 512, 4))]},
        "W": {"layers": ["w_back", "flame_back", "w_plate", "w_text", "w_hot", "flames_front"], "add": ["w_hot"], "text_centre": n01(*tw(256, 268)),
              "flame_back": [], "flames_front": []},
        "P": {"layers": ["p_back", "p_tail", "p_wing_l", "p_wing_r", "p_body"], "add": [],
              "pivots": {"p_wing_l": n01(*tp(C - wx, wy)), "p_wing_r": n01(*tp(C + wx, wy)), "p_tail": n01(*tp(C, 366)), "p_body": n01(*tp(C, 290))}},
    },
}
json.dump(anim, open(os.path.join(os.path.dirname(OUT.rstrip("/")), "premium_anim.json"), "w"), indent=1)
print("premium written", len(L))
