"""Mock of the bonus start page (review only). usage: python mock_feature.py <out.jpg>"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from mock_lib import paste, B
Bk = lambda s: ImageFont.truetype('build/fonts/Cinzel-Black.ttf', s)
Bd = lambda s: ImageFont.truetype('build/fonts/Cinzel-Bold.ttf', s)
PAGES = [("REBIRTH SPINS", "12", ["EMBERS STAY LIT FOR THE WHOLE FEATURE", "AND GROW UP TO x256"], "S"),
         ("INFERNO SPINS", "10", ["6 CELLS START LIT AT x2 TO x5", "A PHOENIX WITHIN THE FIRST 4 SPINS"], "S"),
         ("PHOENIX RISING", "10", ["6 CELLS START LIT", "A PHOENIX RISES ON EVERY 3RD SPIN"], "P")]
W, H = 1920, 1080
sheet = Image.new('RGB', (W * 3 // 2, H // 2 * 1))
big = None
for i, (title, n, lines, sym) in enumerate(PAGES):
    bg = Image.open(f"{B}/mock/base.jpg").convert('RGBA')
    bg = ImageEnhance.Brightness(bg).enhance(.3)
    cx, cy, k = W / 2, 500, 1.0
    paste(bg, Image.open(f"{B}/extras_png/feature_panel.png").convert('RGBA'), cx, cy, 1200 * k)
    d = ImageDraw.Draw(bg)
    y0 = cy - 450
    def text(t, y, f, fill, sw=6):
        d.text((cx, y0 + y), t, font=f, fill=fill, anchor='mm', stroke_width=sw, stroke_fill=(26, 8, 6))
    text(title, 232, Bk(70), (255, 211, 74))
    paste(bg, Image.open(f"{B}/png2x/{sym}.png").convert('RGBA'), cx - 250, y0 + 420, 210)
    text(n, 400, Bk(170), (255, 251, 232), 8)
    text("FREE SPINS", 520, Bk(50), (255, 176, 32))
    for j, ln in enumerate(lines):
        text(ln, 610 + j * 48, Bd(30), (255, 243, 190), 4)
    text("PRESS TO CONTINUE", 990, Bk(44), (255, 251, 232))
    if i == 0: big = bg.convert('RGB')
    sheet.paste(bg.convert('RGB').resize((W // 2, H // 2), Image.LANCZOS), (i * W // 2, 0))
out = Image.new('RGB', (W, H + H // 3))
out.paste(big, (0, 0)); out.paste(sheet.resize((W, H // 3), Image.LANCZOS), (0, H))
out.save(sys.argv[1], quality=90)
