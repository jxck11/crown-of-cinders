"""post.py: cut a rendered sheet into frames; bake ember bloom and contact shadows.
usage: post.py <sheet_dir> <render.png> <frames_dir>"""
import sys, os, json
import numpy as np, cv2


def load(p):
    a = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    a = a.astype(np.float32) / (65535.0 if a.dtype == np.uint16 else 255.0)
    return a[..., [2, 1, 0, 3]]


def save(p, a):
    cv2.imwrite(p, (np.clip(a[..., [2, 1, 0, 3]], 0, 1) * 255 + 0.5).astype(np.uint8))


def glow(a, amount=1.0, scale=1.0, edge=True):
    rgb, al = a[..., :3] * a[..., 3:], a[..., 3]
    hot = np.clip((rgb[..., 0] - 0.8) / 0.2, 0, 1) * np.clip((rgb[..., 0] - rgb[..., 2] - 0.4) / 0.3, 0, 1)
    src = rgb * hot[..., None]
    acc = np.zeros_like(rgb)
    for r, w in ((2.5, 0.5), (8, 0.45), (20, 0.35)):
        acc += cv2.GaussianBlur(src, (0, 0), r * scale) * w
    acc *= amount * np.array([1.0, 0.36, 0.07], np.float32)
    acc = np.clip(acc, 0, 1)
    # the bloom must die before the frame edge, or the cut-out shows as a box
    h, w = al.shape; e = max(4.0, min(h, w) * 0.06)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    win = np.clip(np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / e, 0, 1)
    if edge:
        acc *= (win * win * (3 - 2 * win))[..., None]
    out = 1 - (1 - rgb) * (1 - acc)
    al2 = np.clip(al + acc.max(-1) * (1 - al), 0, 1)
    return np.dstack([np.where(al2[..., None] > 1e-4, out / np.maximum(al2[..., None], 1e-4), 0), al2])


def shadow(a, blur=5.0, off=(2, 4), strength=0.6):
    al = a[..., 3]
    sh = cv2.GaussianBlur(al, (0, 0), blur)
    M = np.float32([[1, 0, off[0]], [0, 1, off[1]]])
    sh = cv2.warpAffine(sh, M, (al.shape[1], al.shape[0])) * strength
    al2 = al + sh * (1 - al)
    rgb = a[..., :3] * (al / np.maximum(al2, 1e-5))[..., None]
    return np.dstack([rgb, al2])


def seamless(a, ov):
    """cross-fade the last `ov` columns into the first so the tile (width - ov) repeats"""
    w = a.shape[1] - ov
    t = np.linspace(0, 1, ov, dtype=np.float32)[None, :, None]
    out = a[:, :w].copy()
    out[:, :ov] = a[:, w:w + ov] * (1 - t) + a[:, :ov] * t
    return out


def run(sheet_dir, render, outdir):
    os.makedirs(outdir, exist_ok=True)
    meta = json.load(open(os.path.join(sheet_dir, 'sheet.json')))
    img = load(render)
    k = img.shape[1] / meta['W']
    if abs(k - 1) > 1e-3:
        img = cv2.resize(img, (meta['W'], meta['H']), interpolation=cv2.INTER_AREA)
    mpath = os.path.join(outdir, '_meta.json')
    allmeta = json.load(open(mpath)) if os.path.exists(mpath) else {}
    for name, f in meta['frames'].items():
        if name == '_fonts':
            allmeta.setdefault('_fonts', {}).update(f); continue
        a = img[f['y']:f['y'] + f['h'], f['x']:f['x'] + f['w']].copy()
        if f.get('seamless'):
            a = seamless(a, f['seamless'])
        if f.get('glow'):
            a = glow(a, f.get('glow_amount', 0.9), edge=not f.get('seamless'))
        if f.get('shadow'):
            a = shadow(a)
        a[..., :3] *= (a[..., 3:] > 0.004)
        save(os.path.join(outdir, name + '.png'), a)
        allmeta[name] = {k_: v for k_, v in f.items() if k_ not in ('x', 'y')}
        allmeta[name]['w'], allmeta[name]['h'] = a.shape[1], a.shape[0]
    json.dump(allmeta, open(mpath, 'w'), indent=1, ensure_ascii=False)
    print('frames ->', outdir, len(meta['frames']))


if __name__ == '__main__':
    run(*sys.argv[1:4])
