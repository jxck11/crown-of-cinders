"""Packs the rendered PNGs into the files the game loads. usage: python pack.py <build dir> <static dir of the game app>"""
import json, os, sys
from PIL import Image

B, OUT = sys.argv[1], sys.argv[2]
SPR = os.path.join(OUT, "assets", "sprites")
SYM = os.path.join(OUT, "assets", "symbols")
os.makedirs(SPR, exist_ok=True); os.makedirs(SYM, exist_ok=True)
SYMS = ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'W', 'S', 'P']


def load(path, size=None):
    im = Image.open(path).convert("RGBA")
    if size and im.size != size:
        im = im.resize(size, Image.LANCZOS)
    return im


def atlas(name, items, width=2048, pad=4):
    """items: list of (frame name, image). Simple shelf packing, tallest first within the given order groups."""
    x = y = rowh = 0
    pos = []
    for n, im in items:
        if x + im.width + pad > width:
            x = 0; y += rowh + pad; rowh = 0
        pos.append((n, im, x, y)); x += im.width + pad; rowh = max(rowh, im.height)
    H = y + rowh
    sheet = Image.new("RGBA", (width, H), (0, 0, 0, 0))
    frames = {}
    for n, im, px, py in pos:
        sheet.paste(im, (px, py))
        frames[n + ".png"] = {"frame": {"x": px, "y": py, "w": im.width, "h": im.height}, "rotated": False, "trimmed": False,
                              "spriteSourceSize": {"x": 0, "y": 0, "w": im.width, "h": im.height}, "sourceSize": {"w": im.width, "h": im.height}}
    sheet.save(os.path.join(SPR, name + ".webp"), quality=92, alpha_quality=96, method=6)
    json.dump({"frames": frames, "meta": {"image": name + ".webp", "format": "RGBA8888", "size": {"w": width, "h": H}, "scale": "1"}}, open(os.path.join(SPR, name + ".json"), "w"))
    print(name, width, H, len(frames), "frames")


# ---- game atlas: the original frame names and sizes, plus new particles and the flame strip ----
SYM_PX = 384  # symbols are drawn at up to 1.2 cells of 100 units, so this stays sharp on 3x screens
FX = f"{B}/fx_png"
items = [(n, load(f"{B}/relit/{n}.png", (SYM_PX, SYM_PX))) for n in SYMS]
for n in ['ember_low', 'ember_mid', 'ember_high', 'win_frame', 'spark', 'glow', 'flame', 'panel', 'ash', 'streak', 'smoke', 'ring', 'ray', 'antic_chevron', 'antic_frame', 'antic_heat', 'cell_tile'] + [f'flame_{i}' for i in range(8)]:
    painted = n == 'win_frame' or n.startswith('flame_')
    items.append((n, load(f"{FX if painted else B + ('/scene_png' if n == 'cell_tile' else '/extras_png')}/{n}.png")))
atlas("game", items)
for n in SYMS:
    load(f"{B}/relit/{n}.png", (256, 256)).save(os.path.join(SYM, n + ".webp"), quality=92, alpha_quality=96, method=6)

# ---- fx atlas: painted effects used by the win, burst and big win animations ----
atlas("fx", [(n, load(f"{FX}/{n}.png")) for n in [f'burst_{i}' for i in range(12)] + [f'coin_{i}' for i in range(8)] + ['shock', 'flare', 'rays', 'puff', 'shard']])

load(f"{FX}/fog.png").save(os.path.join(SPR, "fog.webp"), quality=80, alpha_quality=80, method=6)

# ---- ui atlas ----
ui = ['win_smoulder', 'win_blaze', 'win_inferno', 'win_rebirth', 'win_max', 'buy_ember', 'buy_freespins', 'buy_inferno', 'buy_phoenix', 'btn_gold', 'btn_dark', 'btn_round', 'panel9']
atlas("ui", [(n, load(f"{B}/extras_png/{n}.png")) for n in ui])

# ---- intro atlas: the bonus description page ----
atlas("intro", [(n, load(f"{B}/extras_png/{n}.png")) for n in ('intro_embers', 'intro_rebirth', 'intro_phoenix', 'intro_seal', 'intro_volatility')])

# ---- phoenix atlas: parts trimmed to their own bounds, pivots adjusted to match ----
piv = json.load(open(f"{B}/phoenix_pivots.json"))
body = piv["pivots"]["phoenix_body"]
parts, meta = [], {}
for n in piv["order"]:
    im = load(f"{B}/extras_png/{n}.png")
    x0, y0, x1, y1 = im.getbbox()
    x0, y0 = max(0, x0 - 2), max(0, y0 - 2); x1, y1 = min(im.width, x1 + 2), min(im.height, y1 + 2)
    crop = im.crop((x0, y0, x1, y1))
    p = piv["pivots"][n]
    px, py = p["x"] - x0, p["y"] - y0
    meta[n + ".png"] = {"size": {"w": crop.width, "h": crop.height}, "pivot": {"x": px, "y": py},
                        "anchor": {"x": round(px / crop.width, 4), "y": round(py / crop.height, 4)},
                        "position": {"x": p["x"] - body["x"], "y": p["y"] - body["y"]}}
    parts.append((n, crop))
atlas("phoenix", parts)
json.dump({"note": "Draw the parts in this order with each sprite's anchor set to 'anchor' and its position set to 'position' (pixels, relative to the bird's centre at 0,0). Rotating a sprite then swings it about its joint. Scale the whole container to size the bird; at scale 1 it is about 1000 px wide.",
           "order": [n + ".png" for n in piv["order"]], "parts": meta, "flap": piv["flap"]}, open(os.path.join(SPR, "phoenix_parts.json"), "w"), indent=1)

# ---- king atlas: the Ash King puppet, parts trimmed, positions measured from his base point ----
rig = json.load(open(f"{B}/king_rig.json"))
org = rig["origin"]
kparts, kmeta = [], {}
for n in ["king_wing", "king_dais", "king_cape", "king_torso", "king_tabard", "king_hand", "king_sleeve", "king_shoulder_l", "king_shoulder_r", "king_chain", "king_heat", "king_head", "king_mouth", "king_jaw",
          "king_eyes", "king_eye_flare", "king_crown", "king_arm"]:
    im = load(f"{B}/king_png/{n}.png")
    x0, y0, x1, y1 = im.getbbox()
    x0, y0 = max(0, x0 - 2), max(0, y0 - 2); x1, y1 = min(im.width, x1 + 2), min(im.height, y1 + 2)
    crop = im.crop((x0, y0, x1, y1))
    p = rig["pivots"][n]
    kmeta[n + ".png"] = {"size": {"w": crop.width, "h": crop.height},
                         "anchor": {"x": round((p["x"] - x0) / crop.width, 4), "y": round((p["y"] - y0) / crop.height, 4)},
                         "position": {"x": round(p["x"] - org["x"], 1), "y": round(p["y"] - org["y"], 1)}}
    kparts.append((n, crop))
kparts.sort(key=lambda t: -t[1].height)
atlas("king", kparts)
rel = lambda p: {**p, "x": round(p["x"] - org["x"], 1), "y": round(p["y"] - org["y"], 1)}
tr = ("root.x", "root.y", "head.x", "head.y", "jaw.y", "crown.y", "shoulders.y", "arm.x", "arm.y", "hand.x", "hand.y")
def to_px(d):
    return {k: ([[t, round(v * rig["scale"], 1)] for t, v in val] if isinstance(val, list) and isinstance(val[0], list)
                else [round(val[0] * rig["scale"], 1), val[1]] if isinstance(val, list) else round(val * rig["scale"], 1)) if k in tr else val
            for k, val in d.items()}
poses = {n: {k: (to_px(v) if isinstance(v, dict) else v) for k, v in pz.items()} for n, pz in rig["poses"].items()}
json.dump({
    "note": "The Ash King as a puppet. Everything is in pixels at container scale 1, measured from his base point (0,0): bottom centre of the figure, "
            "about 720 px below the crown tips, at the level of his belt; his boots and the foot of the sceptre stand at 'floor', 390 px lower. "
            "king_dais is the step he stands on: draw it first and do not move it with the poses. king_sleeve is one sleeve hanging down from its anchor: "
            "stretch one copy from each 'sleeve.shoulder' to the matching elbow (elbow_l follows king_hand, elbow_r follows king_arm). "
            "Draw the sprites in 'order', each with its 'anchor' and 'position'. king_wing_l is king_wing.png with scale.x = -1 and position.x negated. "
            "Sprites in 'head_group' sit in one container that pivots on 'head_pivot'. king_heat and king_eye_flare use additive blending. "
            "crown_flames and staff_flame are not sprites here: play the flame_0..7 strip from game.json at those points (anchor 0.5,1), scaled to 'height'; "
            "crown flames belong to the head group, the staff flame follows king_arm. Angles are degrees, positive is clockwise.",
    "channels": {"root.x/y/rotation/scale": "the whole figure, about the base point", "head.rotation/y": "the head container",
                 "jaw.y": "king_jaw moves down this far, king_mouth half as far", "crown.y": "king_crown and the crown flames",
                 "shoulders.y": "both shoulders; king_chain moves half as far", "arm.rotation/x/y": "king_arm (sceptre arm, turns about the fist) and the staff flame",
                 "hand.rotation/x/y": "king_hand (free arm, turns about the elbow)", "cape.skew": "king_cape leans this many degrees about the neck",
                 "tabard.rotation": "king_tabard swings from the belt", "torso.scale": "king_torso stretches upward from the floor", "head.x": "the head container",
                 "wings.alpha/rotation": "both wings; the left wing turns the opposite way", "eyes.alpha": "king_eyes",
                 "flare.alpha": "king_eye_flare", "heat.alpha": "king_heat", "flames.scale": "height of the crown and staff flames"},
    "order": [n if n in ("crown_flames", "staff_flame", "king_wing_l", "king_wing_r", "king_sleeve_l", "king_sleeve_r") else n + ".png" for n in rig["order"]],
    "sleeve": {"length": rig["sleeve"]["length"], **{k: rel(v) for k, v in rig["sleeve"].items() if k != "length"}},
    "floor": rel(rig["floor"]), "staff_foot": rel(rig["staff_foot"]), "hand_tip": rel(rig["hand_tip"]),
    "head_group": [n if n == "crown_flames" else n + ".png" for n in rig["head_group"]],
    "parts": kmeta, "head_pivot": rel(rig["head_pivot"]), "crown_flames": [rel(f) for f in rig["crown_flames"]], "staff_flame": rel(rig["staff_flame"]),
    "rest": to_px(rig["rest"]), "poses": poses, "crown_fire": rig.get("crown_fire", True),
}, open(os.path.join(SPR, "king_rig.json"), "w"), indent=1)

# ---- premium atlas: layers for animating the Ash King, Crown, Wild and Phoenix symbols ----
import shutil
pl = ["h1_back", "h1_head", "h1_mouth", "h1_jaw", "h1_eyes", "h1_flare", "s_back", "s_crown", "s_hot", "w_back", "w_plate", "w_text", "w_hot",
      "p_back", "p_tail", "p_wing_l", "p_wing_r", "p_body"]
atlas("premium", [(n, load(f"{B}/premium_relit/{n}.png", (SYM_PX, SYM_PX))) for n in pl], width=1944)
shutil.copy(f"{B}/premium_anim.json", os.path.join(SPR, "premium_anim.json"))

# ---- single images ----
for n in ('bg_base', 'bg_feature'):
    load(f"{B}/scene_png/{n}.png").convert("RGB").save(os.path.join(SPR, n + ".webp"), quality=84, method=6)
for n in ('frame_bg', 'frame_edge', 'frame_glow'):
    load(f"{B}/scene_png/{n}.png", (1416, 1216)).save(os.path.join(SPR, n + ".webp"), quality=92, alpha_quality=96, method=6)
load(f"{B}/extras_png/logo.png").save(os.path.join(SPR, "logo.webp"), quality=92, alpha_quality=96, method=6)
load(f"{B}/extras_png/logo_wide.png").save(os.path.join(SPR, "logo_wide.webp"), quality=92, alpha_quality=96, method=6)
load(f"{B}/extras_png/logo_plaque.png").save(os.path.join(SPR, "logo_plaque.webp"), quality=92, alpha_quality=96, method=6)
for n in ("load_track", "load_fill", "feature_panel"):
    load(f"{B}/extras_png/{n}.png").save(os.path.join(SPR, n + ".webp"), quality=92, alpha_quality=96, method=6)
# loading background: the base scene, blurred and darkened, small because it is loaded first
from PIL import ImageFilter, ImageEnhance
lb = load(f"{B}/scene_png/bg_base.png").convert("RGB").resize((1024, 1024), Image.LANCZOS).filter(ImageFilter.GaussianBlur(9))
ImageEnhance.Brightness(lb).enhance(.8).save(os.path.join(SPR, "loading_bg.webp"), quality=80, method=6)
load(f"{B}/extras_png/icon.png").save(os.path.join(SPR, "icon.png"))
load(f"{B}/extras_png/icon.png", (64, 64)).save(os.path.join(OUT, "favicon.png"))
print("packed into", OUT)
