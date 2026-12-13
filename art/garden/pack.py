"""Packs the rendered pictures of the cinder garden style into the files the game loads.
usage: python3 pack.py <build dir> <the theme's static folder>
Sprites are trimmed to what is drawn; the sheet records the full size, so a sprite's anchor still
refers to the untrimmed picture (0.5,0.5 is the point a piece was drawn around)."""
import json, os, sys, glob
from PIL import Image

B, OUT = sys.argv[1], sys.argv[2]
SPR = os.path.join(OUT, "assets", "sprites")
SYM = os.path.join(OUT, "assets", "symbols")
UI = os.path.join(OUT, "assets", "ui")
for d in (SPR, SYM, UI):
    os.makedirs(d, exist_ok=True)
SYMS = ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'W', 'S', 'P']


def load(path, scale=None):
    im = Image.open(path).convert("RGBA")
    if scale and scale != 1:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    return im


def atlas(name, items, width=2048, pad=4, quality=92):
    """items: [(frame name, image)]. Trims each, packs tallest first on shelves."""
    trimmed = []
    for n, im in items:
        box = im.getbbox() or (0, 0, 1, 1)
        x0, y0, x1, y1 = max(0, box[0] - 1), max(0, box[1] - 1), min(im.width, box[2] + 1), min(im.height, box[3] + 1)
        trimmed.append((n, im.crop((x0, y0, x1, y1)), x0, y0, im.width, im.height))
    trimmed.sort(key=lambda t: -t[1].height)
    x = y = rowh = 0
    pos = []
    for n, im, ox, oy, fw, fh in trimmed:
        if x + im.width + pad > width:
            x = 0; y += rowh + pad; rowh = 0
        pos.append((n, im, x, y, ox, oy, fw, fh)); x += im.width + pad; rowh = max(rowh, im.height)
    H = y + rowh
    sheet = Image.new("RGBA", (width, H), (0, 0, 0, 0))
    frames = {}
    for n, im, px, py, ox, oy, fw, fh in pos:
        sheet.paste(im, (px, py))
        frames[n + ".png"] = {"frame": {"x": px, "y": py, "w": im.width, "h": im.height}, "rotated": False, "trimmed": True,
                              "spriteSourceSize": {"x": ox, "y": oy, "w": im.width, "h": im.height}, "sourceSize": {"w": fw, "h": fh}}
    sheet.save(os.path.join(SPR, name + ".webp"), quality=quality, alpha_quality=96, method=6)
    json.dump({"frames": frames, "meta": {"image": name + ".webp", "format": "RGBA8888", "size": {"w": width, "h": H}, "scale": "1"}},
              open(os.path.join(SPR, name + ".json"), "w"))
    print(name, width, H, len(frames), "frames", os.path.getsize(os.path.join(SPR, name + ".webp")) // 1024, "KB")


# symbols and effects
fx = sorted(os.path.basename(f)[:-4] for f in glob.glob(f"{B}/fx_png/g_*.png"))
atlas("game", [(n, load(f"{B}/sym/{n}.png")) for n in SYMS] + [(n, load(f"{B}/fx_png/{n}.png")) for n in fx])
for n in SYMS:
    load(f"{B}/sym/{n}.png").resize((256, 256), Image.LANCZOS).save(os.path.join(SYM, n + ".webp"), quality=92, alpha_quality=96, method=6)

# the garden: every loose piece, and the bed under the board by day and by night
pieces = sorted(os.path.basename(f)[:-4] for f in glob.glob(f"{B}/scene_png/*.png") if not os.path.basename(f).startswith(("bg_", "board_bed")))
atlas("scene", [(n, load(f"{B}/scene_png/{n}.png")) for n in pieces] + [("bed_day", load(f"{B}/scene_png/board_bed.png")), ("bed_night", load(f"{B}/scene_png/board_bed_night.png"))], quality=88)
for n in ("bg_base", "bg_feature"):
    load(f"{B}/scene_png/{n}.png").convert("RGB").save(os.path.join(SPR, n + ".webp"), quality=86, method=6)

# the Ash King
joints = json.load(open(f"{B}/king_joints.json"))
names = list(joints["joints"].keys())
atlas("king", [(n, load(f"{B}/king_png/{n}.png")) for n in names])
dx, dy = joints["frame"]["dx"], joints["frame"]["dy"]
ox, oy = joints["origin"]
sample = load(f"{B}/king_png/{names[0]}.png")
rig = {"note": "Pixels at scale 1, measured from the point between his feet. Each part's anchor is its joint.",
       "parts": {n + ".png": {"anchor": [round((j[0] + dx) / sample.width, 5), round((j[1] + dy) / sample.height, 5)], "at": [j[0] - ox, j[1] - oy]}
                 for n, j in joints["joints"].items()},
       "neck": [joints["neck"][0] - ox, joints["neck"][1] - oy],
       "hand_l": [joints["hand_l"][0] - ox, joints["hand_l"][1] - oy], "hand_r": [joints["hand_r"][0] - ox, joints["hand_r"][1] - oy],
       "crown_fire": [[f[0] - ox, f[1] - oy, f[2], f[3]] for f in joints["crown_fire"]], "poker_tip": joints["poker_tip"]}
json.dump(rig, open(os.path.join(SPR, "king_rig.json"), "w"))

# loose files
for n in ("load_track", "load_fill"):
    load(f"{B}/fx_png/{n}.png").save(os.path.join(SPR, n + ".webp"), quality=90, alpha_quality=96, method=6)
for n in ("btn_gold", "btn_dark", "buy_ember", "buy_freespins", "buy_inferno", "buy_phoenix"):
    load(f"{B}/fx_png/{n}.png").save(os.path.join(UI, n + ".webp"), quality=90, alpha_quality=96, method=6)
load(f"{B}/scene_png/logo.png").save(os.path.join(SPR, "logo.webp"), quality=92, alpha_quality=96, method=6)
icon = load(f"{B}/fx_png/icon.png")
icon.save(os.path.join(SPR, "icon.png"))
icon.resize((64, 64), Image.LANCZOS).save(os.path.join(OUT, "favicon.png"))
print("packed")
