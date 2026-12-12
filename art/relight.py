"""Gives the flat vector symbols volume: a height field is built from each drawing's outline and its own
light and dark shapes, then lit with a key light, a warm fire light from below and a tight specular.
usage: python relight.py <png dir in> <png dir out> [size]"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def relight(im, out_size=384, bevel=.055, bump=1.0, spec=.55, rim=.5, ao=.45, body=None):
    a = np.asarray(im.convert("RGBA")).astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]
    n = al.shape[0]
    # the solid part of the drawing: soft halos and glows are left as they are
    solid = al > .92 if body is None else body
    solid = ndi.binary_opening(solid, iterations=2)
    dist = ndi.distance_transform_edt(solid)
    r = bevel * n
    t = np.clip(dist / r, 0, 1)
    dome = np.sqrt(1 - (1 - t) ** 2) * r                       # rounded edge, flat top
    lum = rgb @ np.array([.299, .587, .114], np.float32)
    detail = ndi.gaussian_filter(lum, n / 400) - ndi.gaussian_filter(lum, n / 40)
    h = ndi.gaussian_filter(dome, n / 300) + detail * bump * n * .02
    h = ndi.gaussian_filter(h, n / 500)
    gy, gx = np.gradient(h)
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
    nx, ny = -gx * nz, -gy * nz

    def light(lx, ly, lz):
        l = np.array([lx, ly, lz], np.float32); l /= np.linalg.norm(l)
        return nx * float(l[0]) + ny * float(l[1]) + nz * float(l[2]), l

    key, lk = light(-.55, -.75, .65)
    fill, _ = light(.5, .9, .35)                              # fire light from below right
    m = solid.astype(np.float32)
    m = ndi.gaussian_filter(m, 1.2)
    # diffuse: darken away from the key light, never brighten flat areas
    diff = np.clip(key / float(lk[2]), 0, 1.6)
    shade = .62 + .38 * diff
    out = rgb * (1 + (shade - 1) * m)[..., None]
    # ambient occlusion in creases of the drawing
    occ = np.clip(ndi.gaussian_filter(h, n / 60) - h, 0, None) / (r + 1e-6)
    out *= (1 - np.clip(occ * ao * 4, 0, .5) * m)[..., None]
    # specular (Blinn) with the eye straight on
    hv = lk + np.array([0, 0, 1], np.float32); hv /= np.linalg.norm(hv)
    sdot = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0, 1)
    sp = sdot ** 48 * spec + sdot ** 10 * spec * .22
    out = out + (1 - out) * (sp * m)[..., None] * np.array([1, .97, .88], np.float32)
    # warm rim from the fire below
    edge = (1 - nz) * np.clip(fill, 0, 1)
    out = out + (rim * edge * m)[..., None] * np.array([1.0, .52, .18], np.float32) * (1 - out * .5)
    # cool sky rim on the top left edge
    edge2 = (1 - nz) * np.clip(key, 0, 1)
    out = out + (.35 * edge2 * m)[..., None] * np.array([1, .95, .85], np.float32) * (1 - out)
    # a little more depth of colour
    out = np.clip(out, 0, 1)
    out = out ** 1.06
    res = np.dstack([np.clip(out, 0, 1), al])
    img = Image.fromarray((res * 255 + .5).astype(np.uint8), "RGBA")
    return img.resize((out_size, out_size), Image.LANCZOS) if out_size else img


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    size = int(sys.argv[3]) if len(sys.argv) > 3 else 384
    os.makedirs(dst, exist_ok=True)
    only = sys.argv[4].split(",") if len(sys.argv) > 4 else None     # other files are only resized
    for f in sorted(os.listdir(src)):
        if f.endswith(".png"):
            im = Image.open(os.path.join(src, f))
            if only and f[:-4] not in only:
                im.convert("RGBA").resize((size, size), Image.LANCZOS).save(os.path.join(dst, f))
            else:
                relight(im, size).save(os.path.join(dst, f))
    print("relit", src)
