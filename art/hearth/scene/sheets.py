"""Contact sheets for review. usage: python sheets.py <sprites dir> <frames_scene dir> <fx frames dir> <fires.json> <out scene-sheet.png>"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw
import crops

SPR, FS, FX, FIRES, OUT = sys.argv[1:6]
MULTS = [2, 4, 8, 16, 32, 64, 128, 256]
L = {'desktop': dict(W=1422, H=800, tall=False, b=(1.0, 0.5, 0.41)),
     'tablet': dict(W=1000, H=1000, tall=False, b=(0.98, 0.5, 0.48)),
     'portrait': dict(W=800, H=1422, tall=True, b=(1.16, 0.5, 0.42))}
fires = json.load(open(FIRES))['fires']


def add(dst, spr, cx, cy, scale=1.0, anchor=(0.5, 0.5), alpha=1.0):
    """additive paste of an RGBA sprite"""
    s = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.LANCZOS)
    x0, y0 = int(cx - s.width * anchor[0]), int(cy - s.height * anchor[1])
    box = (max(0, x0), max(0, y0), min(dst.width, x0 + s.width), min(dst.height, y0 + s.height))
    if box[2] <= box[0] or box[3] <= box[1]:
        return
    a = np.asarray(s.crop((box[0] - x0, box[1] - y0, box[2] - x0, box[3] - y0))).astype(np.float32)
    d = np.asarray(dst.crop(box)).astype(np.float32)
    d[..., :3] = np.clip(d[..., :3] + a[..., :3] * a[..., 3:] / 255 * alpha, 0, 255)
    dst.paste(Image.fromarray(d.astype(np.uint8)), box[:2])


def scene(name, feature=False, k=1.0, board=True, frame=7):
    d = L[name]; W, H = d['W'], d['H']
    bgname = ('bg_feature' if feature else 'bg_base') + ('_portrait' if d['tall'] else '') + '.webp'
    bg = Image.open(os.path.join(SPR, bgname)).convert('RGB')
    fx_, fy_ = (0.5, 0.42) if d['tall'] else (0.5, 0.47)
    sc_, bx, by = d['b']
    X, Y = bx * W, by * H
    s = max(X / (fx_ * bg.width), (W - X) / ((1 - fx_) * bg.width), Y / (fy_ * bg.height), (H - Y) / ((1 - fy_) * bg.height))
    # flames on the braziers (background pixel coords -> screen)
    bgc = bg.convert('RGBA')
    flame = Image.open(os.path.join(FX, 'fx_flame_%02d.png' % frame))
    conv = crops.to_tall if d['tall'] else crops.to_wide
    box = crops.TALL_BOX if d['tall'] else crops.WIDE_BOX
    for i, (nm, f) in enumerate(fires.items()):
        x, y = conv(f['x'], f['y'])
        if not (0 < x < bg.width and 0 < y < bg.height):
            continue
        fs = f['scale'] * 7.4 * bg.width / (box[2] - box[0]) * (1.5 if feature else 1.0)
        fl = Image.open(os.path.join(FX, 'fx_flame_%02d.png' % ((frame + i * 5) % 24)))
        add(bgc, fl, x, y, fs, (0.5, 0.9))
    big = bgc.resize((int(bg.width * s * k), int(bg.height * s * k)), Image.LANCZOS)
    im = Image.new('RGBA', (int(W * k), int(H * k)), (0, 0, 0, 255))
    im.paste(big, (int((X - fx_ * bg.width * s) * k), int((Y - fy_ * bg.height * s) * k)))
    if board:
        bed = Image.open(os.path.join(SPR, 'scene_bed_feature.webp' if feature else 'scene_bed.webp')).convert('RGBA')
        # a few ember cells (slab + additive glow) and a win highlight, drawn at authoring scale then scaled with the bed
        for (c, r, m) in ((0, 4, 2), (1, 1, 4), (2, 3, 8), (3, 0, 16), (3, 2, 32), (4, 4, 64), (5, 1, 128), (4, 2, 256)):
            e = Image.open(os.path.join(FS, 'scene_ember_x%d.png' % m))
            bed.alpha_composite(e, (160 + c * 200 - 28, 160 + r * 200 - 28))
        for (c, r, m) in ((0, 4, 2), (1, 1, 4), (2, 3, 8), (3, 0, 16), (3, 2, 32), (4, 4, 64), (5, 1, 128), (4, 2, 256)):
            g = Image.open(os.path.join(FS, 'scene_ember_glow_x%d.png' % m))
            add(bed, g, 160 + c * 200 + 100, 160 + r * 200 + 100)
        wn = Image.open(os.path.join(FS, 'scene_cell_win.png'))
        for (c, r) in ((0, 0), (1, 0), (2, 0)):
            add(bed, wn, 160 + c * 200 + 100, 160 + r * 200 + 100)
        bw, bh = int(760 * sc_ * k), int(660 * sc_ * k)
        b2 = bed.resize((bw, bh), Image.LANCZOS)
        im.alpha_composite(b2, (int(X * k - bw / 2), int(Y * k - bh / 2)))
    return im.convert('RGB')


def ember_strip():
    sh = Image.new('RGB', (8 * 210 + 46, 256), (22, 25, 34))
    for i, m in enumerate(MULTS):
        a = Image.open(os.path.join(FS, 'scene_ember_x%d.png' % m))
        sh.paste(a, (i * 210, 0), a)
        add(sh, Image.open(os.path.join(FS, 'scene_ember_glow_x%d.png' % m)), i * 210 + 128, 128)
    return sh


if __name__ == '__main__':
    P = 12
    wb = Image.open(os.path.join(SPR, 'bg_base.webp')).convert('RGB').resize((1024, 576), Image.LANCZOS)
    wf = Image.open(os.path.join(SPR, 'bg_feature.webp')).convert('RGB').resize((1024, 576), Image.LANCZOS)
    tb = Image.open(os.path.join(SPR, 'bg_base_portrait.webp')).convert('RGB').resize((324, 576), Image.LANCZOS)
    tf = Image.open(os.path.join(SPR, 'bg_feature_portrait.webp')).convert('RGB').resize((324, 576), Image.LANCZOS)
    c169 = scene('desktop', k=0.72); csq = scene('tablet', k=0.576); c916 = scene('portrait', k=0.405)
    c169f = scene('desktop', True, k=0.72)
    desk = scene('desktop', k=1920 / 1422.0)                # 1920 x 1080
    port = scene('portrait', k=1080 / 800.0)                # 1080 x 1920
    portf = scene('portrait', True, k=1080 / 800.0).resize((607, 1080), Image.LANCZOS)
    es = ember_strip()
    W = 1920 + 1080 + 3 * P
    row1 = 576; row2 = 576; row3 = 1920
    sheet = Image.new('RGB', (W, P + row1 + P + row2 + P + row3 + P + es.height + P), (12, 13, 18))
    x = P
    for im in (wb, wf, tb, tf):
        sheet.paste(im, (x, P)); x += im.width + P
    x = P; y = 2 * P + row1
    for im in (c169, csq, c916, c169f):
        sheet.paste(im, (x, y)); x += im.width + P
    y += row2 + P
    sheet.paste(desk, (P, y)); sheet.paste(port, (P + 1920 + P, y))
    sheet.paste(portf, (P, y + 1080 + P))
    sheet.paste(es.resize((int(es.width * 0.72), int(es.height * 0.72)), Image.LANCZOS), (P + 607 + P, y + 1080 + P))
    dbf = scene('desktop', True, k=1.0, board=True).resize((1138, 640), Image.LANCZOS)
    sheet.paste(dbf, (P + 607 + P, y + 1080 + P + 200))
    sheet.paste(es, (P, y + row3 + P))
    sheet.save(OUT)
    print('sheet', sheet.size)
