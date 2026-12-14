"""WebP export of the single images. usage: python finish.py <work> <sprites dir> [bed]"""
import sys, os
import numpy as np
from PIL import Image
import crops
WORK, SPR = sys.argv[1], sys.argv[2]
Q = dict(quality=88, method=6)
if len(sys.argv) > 3 and sys.argv[3] == 'bed':
    for n in ('scene_bed', 'scene_bed_feature'):
        Image.open(os.path.join(WORK, 'out', n + '.png')).save(os.path.join(SPR, n + '.webp'), quality=90, method=6, exact=True)
    sys.exit(0)
for n in ('bg_base', 'bg_base_portrait', 'bg_feature', 'bg_feature_portrait'):
    Image.open(os.path.join(WORK, 'out', n + '.png')).convert('RGB').save(os.path.join(SPR, n + '.webp'), **Q)
# loading background: the same hall with the throne uncovered (no calm centre)
im = Image.open(os.path.join(WORK, 'g_base.png')).convert('RGB')
crops.cut(im, crops.WIDE_BOX, (2048, 1152), (0.5, 0.47), calm=0.0, tint=None).save(os.path.join(SPR, 'loading_bg.webp'), **Q)
crops.cut(im, crops.TALL_BOX, (1152, 2048), (0.5, 0.42), calm=0.0, tint=None).save(os.path.join(SPR, 'loading_bg_portrait.webp'), **Q)
# icon: white-hot ember slab among cold ones
p = os.path.join(WORK, 'icon_raw.png')
if os.path.exists(p):
    a = np.asarray(Image.open(p).convert('RGBA')).astype(np.float32) / 255
    rgb, al = a[..., :3] * a[..., 3:], a[..., 3]
    from lib2d import blur, smooth
    hot = rgb * smooth(rgb.max(-1), 0.45, 0.9)[..., None]
    g = (blur(hot, 6) * 0.5 + blur(hot, 22) * 0.5 + blur(hot, 60) * 0.5) * np.array([1.0, 0.7, 0.45], np.float32)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    r = np.hypot(xx - a.shape[1] / 2, yy - a.shape[0] / 2) / (a.shape[0] / 2)
    back = np.array([0.030, 0.034, 0.048], np.float32) * (1.25 - 0.8 * np.clip(r, 0, 1.2))[..., None]
    out = back * (1 - al[..., None]) + rgb
    out = 1 - (1 - np.clip(out, 0, 1)) * (1 - np.clip(g, 0, 1))
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(SPR, 'loading_icon.webp'), quality=92, method=6)
print('finished', sys.argv[3:] or 'backgrounds')
