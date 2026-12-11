"""Layers for animating the four premium symbols (Ash King, Crown, Phoenix, Wild) on the reels.
Every layer is drawn on the symbol's own 512 box, so stacking a symbol's layers at one point rebuilds it.
Writes SVGs to build/premium/ and the recipe file to build/premium_anim.json."""
import json, os, sys
from lib import *
import symbols as SY

OUT = sys.argv[1] if len(sys.argv) > 1 else "build/premium"
os.makedirs(OUT, exist_ok=True)
C = 256
L = {}
KD, KP = SY.ashking_parts()
L["h1_back"] = (f'<circle cx="{C}" cy="250" r="236" fill="url(#halo)" opacity=".8"/>', KD)
L["h1_head"] = (f'<g filter="url(#shadow)">{KP["head"]}</g>{KP["cracks"]}{KP["crown"]}', KD)
L["h1_mouth"] = (KP["mouth"], KD)
L["h1_jaw"] = (f'<g filter="url(#shadow)">{KP["jaw"]}</g>', KD)
L["h1_eyes"] = (KP["eyes"], KD)
L["h1_flare"] = (KP["eye_flare"], KD)
sp = SY.crown_scatter(parts=True)
wrapS = lambda b: f'<g transform="{SY.S_T}">{b}</g>'
L["s_back"] = (wrapS(sp["halo"]) + sparks([(60, 150, 5), (452, 120, 5), (110, 60, 3.5), (410, 50, 3)]), "")
L["s_crown"] = (wrapS(sp["crown"]), "")
L["s_hot"] = (wrapS(sp["hot"]), "")
wd, wp = SY.wild(parts=True)
L["w_back"] = (wp["halo"], wd)
L["w_plate"] = (wp["plate"], wd)
L["w_text"] = (wp["text"], wd)
L["w_hot"] = (wp["hot"], wd)
L["p_back"] = (f'<circle cx="{C}" cy="240" r="252" fill="url(#haloGold)"/>' + sparks([(70, 300, 4), (444, 320, 4), (110, 420, 3), (400, 430, 3.5), (256, 60, 3)]), "")
pp = SY.phoenix_parts()
wrapP = lambda b, f: f'<g transform="{SY.P_T}"><g filter="url(#{f})">{b}</g></g>'
L["p_tail"] = (wrapP(pp["tail"], "glow"), SY.PHX_DEFS)
L["p_wing_l"] = (wrapP(pp["wingL"], "glow"), SY.PHX_DEFS)
L["p_wing_r"] = (wrapP(pp["wingR"], "glow"), SY.PHX_DEFS)
L["p_body"] = (wrapP(pp["body"], "shadow"), SY.PHX_DEFS)
for n, (body, defs) in L.items():
    open(os.path.join(OUT, n + ".svg"), "w").write(svg(body, defs=defs))


def static_flames(pts, T=None):
    f = "".join(flames(x, y, h * (.32 if k > 1 else .31), h, seed=3 + i, licks=k) for i, (x, y, h, k) in enumerate(pts))
    return f'<g transform="{T}">{f}</g>' if T else f

# previews: each symbol rebuilt from its layers at rest and at the top of its win
kf = [(x, y, h, 1) for x, y, h in SY.CROWN_FLAMES]
PREV = {
    "h1_rest": L["h1_back"][0] + static_flames(kf) + L["h1_head"][0] + L["h1_jaw"][0] + L["h1_eyes"][0],
    "h1_win": L["h1_back"][0] + f'<g transform="translate(256,256) scale(1.12) translate(-256,-262)">' + static_flames([(x, y, h * 1.7, k) for x, y, h, k in kf]) + L["h1_head"][0] + f'<g transform="translate(0,10)">{L["h1_mouth"][0]}</g><g transform="translate(0,23)">{L["h1_jaw"][0]}</g>' + L["h1_eyes"][0] + f'<g style="mix-blend-mode:screen">{L["h1_flare"][0]}</g></g>',
    "s_rest": L["s_back"][0] + static_flames(SY.S_FLAMES[:1], SY.S_T) + L["s_crown"][0] + static_flames(SY.S_FLAMES[1:], SY.S_T),
    "s_win": L["s_back"][0] + '<g transform="translate(256,256) scale(1.1) rotate(-6) translate(-256,-256)">' + static_flames([(x, y, h * 1.25, k) for x, y, h, k in SY.S_FLAMES[:1]], SY.S_T) + L["s_crown"][0] + f'<g style="mix-blend-mode:screen">{L["s_hot"][0]}</g>' + static_flames(SY.S_FLAMES[1:], SY.S_T) + '</g>',
    "w_rest": L["w_back"][0] + static_flames(SY.W_FLAMES[:1]) + L["w_plate"][0] + L["w_text"][0] + static_flames(SY.W_FLAMES[1:]),
    "w_win": L["w_back"][0] + static_flames([(x, y, h * 1.5, k) for x, y, h, k in SY.W_FLAMES[:1]]) + L["w_plate"][0] + f'<g transform="translate(256,275) scale(1.22) translate(-256,-275)">{L["w_text"][0]}<g style="mix-blend-mode:screen" opacity=".8">{L["w_hot"][0]}</g></g>' + static_flames(SY.W_FLAMES[1:]),
    "p_rest": L["p_back"][0] + L["p_tail"][0] + L["p_wing_l"][0] + L["p_wing_r"][0] + L["p_body"][0],
}
tp = lambda x, y: (C + (x - C) * .96, C + (y - C - 22) * .96)        # a phoenix point after P_T
wl, wr, tl = tp(C - 26, 262), tp(C + 26, 262), tp(C, 318)
PREV["p_win"] = (L["p_back"][0] + f'<g transform="translate(256,256) scale(1.12) translate(-256,-256)"><g transform="rotate(5 {tl[0]} {tl[1]})">{L["p_tail"][0]}</g>'
                 f'<g transform="rotate(18 {wl[0]} {wl[1]})">{L["p_wing_l"][0]}</g><g transform="rotate(-18 {wr[0]} {wr[1]})">{L["p_wing_r"][0]}</g>{L["p_body"][0]}</g>')
for n, body in PREV.items():
    open(os.path.join(OUT, "prev_" + n + ".svg"), "w").write(svg(body, defs=KD + wd + SY.PHX_DEFS))

n01 = lambda x, y: {"x": round(x / 512, 4), "y": round(y / 512, 4)}
st = lambda x, y: (C + (x - C) * .86, C + (y - C - 14) * .86)       # a crown point after S_T
fl = lambda pts, f=lambda x, y: (x, y), k=1.0: [dict(n01(*f(x, y)), height=round(h * k / 512, 4), **({"wide": True} if len(p) and p[0] > 1 else {})) for x, y, h, *p in pts]
anim = {
    "note": "Layers for the four premium symbols, in premium.json. Every frame is 256x256 and covers the symbol's whole box: put all of a symbol's layers at the "
            "symbol's centre with anchor 0.5 and the usual symbol size, in 'layers' order, and it looks like the still symbol. Points are fractions of the box "
            "(0..1 from its top left). To turn or scale one layer about a point, set the sprite's anchor to that point and move it by (point - 0.5) * size. "
            "'flames' are spots for the flame_0..7 strip (anchor 0.5,1), height as a fraction of the box; 'behind' says which layer they sit behind, 'wide' ones "
            "look best as three strips side by side. Layers marked add use additive blending and start at alpha 0. Swap the still sprite for the layers when a "
            "symbol lands, wins or idles, and back afterwards if you want fewer sprites on screen.",
    "symbols": {
        "H1": {"layers": ["h1_back", "flames", "h1_head", "h1_mouth", "h1_jaw", "h1_eyes", "h1_flare"], "add": ["h1_flare"],
               "flames": fl(SY.CROWN_FLAMES),
               "land": "Drop with a 6% squash on impact (scale y 0.94, x 1.05, back in 180 ms). Eyes flash: h1_flare alpha 0 to 0.8 to 0 in 350 ms.",
               "idle": "Every 4 to 7 s: h1_eyes alpha dips to 0.75 and back twice (a flicker, 500 ms), crown flames always playing.",
               "win": "Scale the whole symbol to 1.12 over 250 ms and hold. h1_jaw moves down 0.045 of the box and h1_mouth 0.02 (the mouth opens on fire), "
                      "h1_flare alpha to 1, flames height x1.7. Shake x by 0.01 at 30 ms steps for 400 ms. Close and settle over 300 ms at the end."},
        "S": {"layers": ["s_back", "flame_back", "s_crown", "s_hot", "flames_front"], "add": ["s_hot"],
              "flame_back": fl(SY.S_FLAMES[:1], st, .86), "flames_front": fl(SY.S_FLAMES[1:], st, .86),
              "land": "Hard landing: squash to scale y 0.88, x 1.1, bounce back past 1.04 and settle in 320 ms. Fire ring (ring.png, additive) grows from the symbol to 2.2 cells and fades in 450 ms. s_hot alpha 1 fading over 500 ms.",
              "idle": "s_back turns slowly (one turn in 20 s) and breathes scale 1 to 1.06 over 2.4 s. s_hot alpha pulses 0 to 0.35 over 1.8 s.",
              "win": "For the free spins trigger: s_crown rocks -6 to 6 degrees about its centre at 300 ms per swing while the whole symbol scales to 1.18, s_hot alpha 1, back flame height x1.3, sparks thrown upward."},
        "W": {"layers": ["w_back", "flame_back", "w_plate", "w_text", "w_hot", "flames_front"], "add": ["w_hot"], "text_centre": n01(256, 275),
              "flame_back": fl(SY.W_FLAMES[:1]), "flames_front": fl(SY.W_FLAMES[1:]),
              "land": "Squash 5% and back in 180 ms. w_hot alpha 0 to 1 to 0 in 400 ms.",
              "idle": "w_hot alpha pulses 0 to 0.3 over 2 s. Back flame always playing.",
              "win": "w_text and w_hot scale to 1.22 about text_centre in 200 ms, hold, and return; w_hot alpha 0.8; back flame height x1.5; whole symbol scale 1.08."},
        "P": {"layers": ["p_back", "p_tail", "p_wing_l", "p_wing_r", "p_body"], "add": [],
              "pivots": {"p_wing_l": n01(*wl), "p_wing_r": n01(*wr), "p_tail": n01(*tl), "p_body": n01(*tp(C, 262))},
              "land": "Wings start folded up (p_wing_l +28 degrees, p_wing_r -28) and snap open past rest to -8 / +8, then settle, 380 ms. Squash 5%.",
              "idle": "Slow flap: p_wing_r swings -6 to 6 degrees, p_wing_l the opposite, 1.6 s per beat. p_tail sways -4 to 4 over 2.2 s. p_body rises 0.01 of the box on each down beat.",
              "win": "Before the sweep: scale to 1.12, three fast beats (p_wing_r -18 to 14 degrees, p_wing_l mirrored, 220 ms each), p_tail fanned +5, then hand over to the big phoenix."},
    },
}
json.dump(anim, open(os.path.join(os.path.dirname(OUT.rstrip("/")), "premium_anim.json"), "w"), indent=1)
print("premium written", len(L))
