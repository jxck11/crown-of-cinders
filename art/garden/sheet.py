"""Contact sheet of rendered PNGs on the ash colour. usage: python3 sheet.py <png dir> <out.png> [cols] [cell]"""
import sys, glob, os
from PIL import Image
d, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 6
cell = int(sys.argv[4]) if len(sys.argv) > 4 else 200
fs = sorted(glob.glob(os.path.join(d, "*.png")))
rows = (len(fs) + cols - 1) // cols
im = Image.new("RGB", (cols * cell, rows * cell), (48, 36, 58))
for i, f in enumerate(fs):
    s = Image.open(f).convert("RGBA")
    s.thumbnail((cell - 8, cell - 8))
    im.paste(s, ((i % cols) * cell + (cell - s.width) // 2, (i // cols) * cell + (cell - s.height) // 2), s)
im.save(out)
