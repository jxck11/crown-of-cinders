"""Layout mock: backgrounds cover-fitted like the game does, with bed and UI boxes. usage: mock.py wide.png tall.png bed.png out_prefix [boxes=1]"""
import sys
from PIL import Image, ImageDraw
wide, tall, bed, out = sys.argv[1:5]
boxes = len(sys.argv) > 5 and sys.argv[5] == '1'
L = {'desktop': dict(W=1422, H=800, bg=wide, f=(0.5, 0.47), b=(1.0, 0.5, 0.41), ui=[(196, 150, 215, 134), (196, 430, 276, 196), (1226, 200, 307, 154), (1226, 400, 307, 154)], bar=(0, 660, 1422, 140)),
     'tablet': dict(W=1000, H=1000, bg=wide, f=(0.5, 0.47), b=(0.98, 0.5, 0.48), ui=[(500, 112, 480, 120)], bar=(0, 790, 1000, 210)),
     'portrait': dict(W=800, H=1422, bg=tall, f=(0.5, 0.42), b=(1.16, 0.5, 0.42), ui=[(400, 150, 430, 269), (158, 1004, 276, 84), (642, 1004, 266, 133)], bar=(0, 1070, 800, 352))}


def compose(name, px_per_unit=1.0, bedim=None):
    d = L[name]; W, H = d['W'], d['H']
    bg = Image.open(d['bg']).convert('RGB')
    fx, fy = d['f']; sc_, bx, by = d['b']
    X, Y = bx * W, by * H
    s = max(X / (fx * bg.width), (W - X) / ((1 - fx) * bg.width), Y / (fy * bg.height), (H - Y) / ((1 - fy) * bg.height))
    k = px_per_unit
    big = bg.resize((int(bg.width * s * k), int(bg.height * s * k)), Image.LANCZOS)
    im = Image.new('RGB', (int(W * k), int(H * k)))
    im.paste(big, (int((X - fx * bg.width * s) * k), int((Y - fy * bg.height * s) * k)))
    if bedim or bed != '-':
        b = Image.open(bedim or bed).convert('RGBA')
        bw, bh = int(760 * sc_ * k), int(660 * sc_ * k)
        b = b.resize((bw, bh), Image.LANCZOS)
        im.paste(b, (int(X * k - bw / 2), int(Y * k - bh / 2)), b)
    if boxes:
        dr = ImageDraw.Draw(im)
        bw, bh = 600 * sc_ * k, 500 * sc_ * k
        dr.rectangle((X * k - bw / 2, Y * k - bh / 2, X * k + bw / 2, Y * k + bh / 2), outline=(0, 255, 0))
        for (cx, cy, w, h) in d['ui']:
            dr.rectangle(((cx - w / 2) * k, (cy - h / 2) * k, (cx + w / 2) * k, (cy + h / 2) * k), outline=(255, 255, 0))
        x, y, w, h = d['bar']; dr.rectangle((x * k, y * k, (x + w) * k, (y + h) * k), outline=(255, 0, 255))
    return im


if __name__ == '__main__':
    for n in L:
        compose(n).save('%s_%s.png' % (out, n))
