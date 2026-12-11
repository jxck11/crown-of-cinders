"""Fits the 1000x Games publisher mark (art/studio/*.svg, from the logo work) into the two files the game loads.
The canvases keep the sizes the game already expects. usage: python studio_logo.py <png dir> <static dir>"""
import os, sys
from PIL import Image
B, OUT = sys.argv[1], os.path.join(sys.argv[2], "assets", "sprites")
for src, name, (w, h), pad in (("square", "studio_logo", (600, 428), 6), ("lockup", "studio_lockup", (600, 230), 6)):
    im = Image.open(f"{B}/{src}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    k = min((w - 2 * pad) / im.width, (h - 2 * pad) / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    c.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    c.save(os.path.join(OUT, name + ".webp"), quality=92, alpha_quality=96, method=6)
    print(name, c.size)
