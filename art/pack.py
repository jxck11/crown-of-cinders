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
items = [(n, load(f"{B}/png2x/{n}.png", (256, 256))) for n in SYMS]
for n in ['ember_low', 'ember_mid', 'ember_high', 'win_frame', 'spark', 'glow', 'flame', 'panel', 'ash', 'streak', 'smoke', 'ring', 'ray', 'antic_chevron', 'antic_frame', 'antic_heat'] + [f'flame_{i}' for i in range(8)]:
    items.append((n, load(f"{B}/extras_png/{n}.png")))
atlas("game", items)
for n in SYMS:
    load(f"{B}/png2x/{n}.png", (256, 256)).save(os.path.join(SYM, n + ".webp"), quality=92, alpha_quality=96, method=6)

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

# ---- single images ----
for n in ('bg_base', 'bg_feature'):
    load(f"{B}/scene_png/{n}.png").convert("RGB").save(os.path.join(SPR, n + ".webp"), quality=84, method=6)
for n in ('frame_bg', 'frame_edge', 'frame_glow'):
    load(f"{B}/scene_png/{n}.png", (1416, 1216)).save(os.path.join(SPR, n + ".webp"), quality=92, alpha_quality=96, method=6)
load(f"{B}/extras_png/logo.png").save(os.path.join(SPR, "logo.webp"), quality=92, alpha_quality=96, method=6)
load(f"{B}/extras_png/logo_wide.png").save(os.path.join(SPR, "logo_wide.webp"), quality=92, alpha_quality=96, method=6)
for n in ("load_track", "load_fill"):
    load(f"{B}/extras_png/{n}.png").save(os.path.join(SPR, n + ".webp"), quality=92, alpha_quality=96, method=6)
# loading background: the base scene, blurred and darkened, small because it is loaded first
from PIL import ImageFilter, ImageEnhance
lb = load(f"{B}/scene_png/bg_base.png").convert("RGB").resize((1024, 1024), Image.LANCZOS).filter(ImageFilter.GaussianBlur(9))
ImageEnhance.Brightness(lb).enhance(.8).save(os.path.join(SPR, "loading_bg.webp"), quality=80, method=6)
load(f"{B}/extras_png/icon.png").save(os.path.join(SPR, "icon.png"))
load(f"{B}/extras_png/icon.png", (64, 64)).save(os.path.join(OUT, "favicon.png"))
print("packed into", OUT)
