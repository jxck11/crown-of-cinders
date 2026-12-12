"""What the shared packer does not write: the loose images the bonus page uses, the scene points for the background
animation and the theme's title font. usage: python finish.py <build dir> <static dir>"""
import os, shutil, sys
from PIL import Image

B, OUT = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
ui = os.path.join(OUT, "assets", "ui")
fonts = os.path.join(OUT, "assets", "fonts")
os.makedirs(ui, exist_ok=True); os.makedirs(fonts, exist_ok=True)
for n in ("btn_gold", "btn_dark", "buy_ember", "buy_freespins", "buy_inferno", "buy_phoenix"):
    Image.open(f"{B}/extras_png/{n}.png").save(os.path.join(ui, n + ".webp"), quality=92, alpha_quality=96, method=6)
shutil.copy(f"{B}/scene.json", os.path.join(OUT, "assets", "sprites", "scene.json"))
for f in ("DelaGothicOne.woff2", "DelaGothicOne-OFL.txt", "RocknRollOne.woff2", "RocknRollOne-OFL.txt"):
    shutil.copy(os.path.join(here, "fonts", f), os.path.join(fonts, f))
print("finished", OUT)
