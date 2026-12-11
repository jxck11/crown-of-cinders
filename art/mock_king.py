"""Mock screens with the Ash King beside the board (review only, not shipped). usage: python mock_king.py <out dir>"""
import sys, os
from PIL import Image, ImageOps
from mock_lib import add, paste, RATIO, B

KS = 0.6                       # pixels per design unit in the pose renders
BASE = (750, 1320)             # the king's base point inside a pose render


def scene(W, H, cx, cy, k, feature, cover=0.0):
    side = max(W, H)
    bg = Image.open(f"{B}/scene_png/{'bg_feature' if feature else 'bg_base'}.png").convert('RGBA').resize((side, side), Image.LANCZOS)
    bg = bg.crop(((side - W) // 2, (side - H) // 2, (side - W) // 2 + W, (side - H) // 2 + H))
    return bg


def board(bg, cx, cy, k, feature):
    fw, fh = int(708 * k), int(608 * k)
    cells = [['H2','L1','L4','H4','L2'],['L5','H1','L2','L3','H3'],['L2','L4','S','L1','L5'],['H3','L3','L1','W','L4'],['L4','H2','L5','L3','H1'],['L1','L5','H4','L2','L3']]
    paste(bg, Image.open(f"{B}/scene_png/frame_bg.png").convert('RGBA'), cx, cy, fw, fh)
    for c in range(6):
        for r in range(5):
            x = cx + (c - 2.5) * 100 * k; y = cy + (r - 2) * 100 * k
            if feature and (c * 7 + r * 3) % 4 != 1:
                paste(bg, Image.open(f"{B}/extras_png/ember_{'high' if (c + r) % 5 == 0 else 'mid' if (c * 2 + r) % 3 == 0 else 'low'}.png").convert('RGBA'), x, y, 118 * k)
            paste(bg, Image.open(f"{B}/png2x/{cells[c][r]}.png").convert('RGBA'), x, y, RATIO[cells[c][r]] * 100 * k)
    paste(bg, Image.open(f"{B}/scene_png/frame_edge.png").convert('RGBA'), cx, cy, fw, fh)
    if feature:
        g = Image.open(f"{B}/scene_png/frame_glow.png").convert('RGBA').resize((fw, fh), Image.LANCZOS)
        bg = add(bg, g, (int(cx - fw / 2), int(cy - fh / 2))).convert('RGBA')
    return bg


def king(bg, pose, x, y, scale, flip=False):
    """Draw a pose with its base point at x, y. scale = screen pixels per design unit."""
    im = Image.open(f"{B}/king_png/pose_{pose}.png").convert('RGBA')
    bx = BASE[0]
    if flip:
        im = ImageOps.mirror(im); bx = im.width - bx
    f = scale / KS
    im = im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS)
    layer = Image.new('RGBA', bg.size, (0, 0, 0, 0))
    layer.paste(im, (int(x - bx * f), int(y - BASE[1] * f)))
    bg.alpha_composite(layer)


out = sys.argv[1]; os.makedirs(out, exist_ok=True)
# desktop: the game's 1422x800 stage at 1.35, board scale 0.97 at (0.5, 0.405)
m = 1.35; W, H = 1920, 1080
shots = []
for pose, feature in (("rest", False), ("near_miss", False), ("win_big", False), ("free_spins", True)):
    bg = scene(W, H, 0, 0, 0, feature)
    king(bg, pose, 305, 1085, 0.36, flip=True)
    bg = board(bg, 711 * m, 324 * m, 0.97 * m, feature)
    pk = 0.97 * m * 330 / 900          # the plaque is 330 board units wide, centred 37 units above the board's top edge
    paste(bg, Image.open(f"{B}/extras_png/logo_plaque.png").convert('RGBA'), 711 * m, (324 - (250 + 37) * 0.97) * m, 900 * pk)
    shots.append(bg.convert('RGB'))
sheet = Image.new('RGB', (W * 2, H * 2))
for i, s in enumerate(shots):
    sheet.paste(s, ((i % 2) * W, (i // 2) * H))
sheet.save(f"{out}/king-desktop.jpg", quality=90)
# portrait: 800x1422 stage at 1.35, board scale 1.16 at (0.5, 0.42); he rises behind the top of the frame
W, H = 1080, 1920
shots = []
for pose, feature in (("rest", False), ("win_big", False), ("free_spins", True)):
    bg = scene(W, H, 0, 0, 0, feature)
    king(bg, pose, 400 * m, (597 - 304 * 1.16 + 215) * m, 0.235 * m)
    bg = board(bg, 400 * m, 597 * m, 1.16 * m, feature)
    shots.append(bg.convert('RGB'))
sheet = Image.new('RGB', (W * 3, H))
for i, s in enumerate(shots):
    sheet.paste(s, (i * W, 0))
sheet.save(f"{out}/king-portrait.jpg", quality=90)
print("mocks written")
