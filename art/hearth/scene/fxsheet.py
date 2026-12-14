"""FX contact sheet. usage: python fxsheet.py <framesdir> <out.png>"""
import sys, os, glob
from PIL import Image, ImageDraw
D, OUT = sys.argv[1], sys.argv[2]
BG = (16, 18, 26)
names = sorted(os.path.basename(p)[:-4] for p in glob.glob(D + '/fx_*.png'))
groups = [('fx_flame_', 12, 1.0), ('fx_burst_', 12, 0.5), ('fx_wipe_', 8, 0.75)]
rows = []
used = set()
for pre, cols, sc in groups:
    g = [n for n in names if n.startswith(pre)]
    used |= set(g)
    for i in range(0, len(g), cols):
        rows.append([(n, sc) for n in g[i:i + cols]])
rest = [n for n in names if n not in used]
big = [n for n in rest if Image.open(f'{D}/{n}.png').size[0] >= 200]
small = [n for n in rest if n not in big]
rows.append([(n, 0.75 if n != 'fx_heat_column' else 0.36) for n in big])
rows.append([(n, 2.0) for n in small])
ims = []
W = 0; H = 0
for row in rows:
    line = []
    for n, sc in row:
        im = Image.open(f'{D}/{n}.png').convert('RGBA')
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
        line.append((n, im))
    ims.append(line)
    W = max(W, sum(im.width + 10 for _, im in line) + 10)
    H += max(im.height for _, im in line) + 26
sheet = Image.new('RGB', (W, H + 10), BG)
dr = ImageDraw.Draw(sheet)
y = 8
for line in ims:
    x = 10
    hh = max(im.height for _, im in line)
    for n, im in line:
        if 'ash' in n or 'debris' in n or 'smoke' in n or 'fog' in n:
            dr.rectangle((x, y, x + im.width, y + im.height), fill=(70, 78, 100))
        sheet.paste(im, (x, y), im)
        dr.text((x, y + hh + 2), n.replace('fx_', ''), fill=(150, 160, 180))
        x += im.width + 10
    y += hh + 26
sheet.save(OUT)
print(sheet.size)
