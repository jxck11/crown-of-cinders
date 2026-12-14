"""Cut the graded square hall render into the game backgrounds.
usage: python crops.py <graded.png> <out_wide.png> <out_tall.png>
Crop boxes are in raw (1536 px square) pixels; they are also used by MANIFEST/fire positions."""
import sys, numpy as np
from PIL import Image, ImageFilter
RAW = 1536
WIDE_BOX = (0, 20, 1536, 884)          # -> 2048 x 1152  (scale 4/3)
TALL_BOX = (408, 256, 1128, 1536)      # -> 1152 x 2048  (scale 1.6)


def cut(im, box, size, focus, calm=0.5, tint=(0.80, 0.97, 1.30)):
    k = im.size[0] / RAW
    c = im.crop(tuple(int(round(b * k)) for b in box)).resize(size, Image.LANCZOS)
    c = c.filter(ImageFilter.UnsharpMask(radius=2.0, percent=45, threshold=0))
    a = np.asarray(c).astype(np.float32)
    W, H = size
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # calm, darker, softer centre where the board sits (board ~ 0.40 W x 0.60 H on wide, 0.87 W x 0.41 H on tall)
    rx, ry = (0.25 * W, 0.40 * H) if W > H else (0.52 * W, 0.26 * H)
    d = np.sqrt(((xx - focus[0] * W) / rx) ** 2 + ((yy - focus[1] * H) / ry) ** 2)
    m = np.clip(1.25 - d, 0, 1); m = (m * m * (3 - 2 * m))[..., None]
    soft = np.asarray(c.filter(ImageFilter.GaussianBlur(5))).astype(np.float32)
    a = a * (1 - 0.6 * m) + soft * 0.6 * m
    a *= 1 - calm * m
    if tint is not None:
        L = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        hl = np.clip((L - 60) / 90, 0, 1)[..., None] * m          # clipped haze goes grey when dimmed: put the colour back
        a = a * (1 - hl) + L[..., None] * np.array(tint, np.float32) * hl
    # vignette
    r = np.hypot((xx / W - 0.5), (yy / H - 0.5))
    t = np.clip((r - 0.36) / 0.36, 0, 1)
    a *= (1 - 0.5 * t * t * (3 - 2 * t))[..., None]
    rng = np.random.default_rng(7)
    a += (rng.random(a.shape[:2] + (1,)).astype(np.float32) - 0.5) * 5.0      # grain hides the upscale and stops banding
    return Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8))


def to_wide(x, y):
    s = 2048 / (WIDE_BOX[2] - WIDE_BOX[0]); return (x - WIDE_BOX[0]) * s, (y - WIDE_BOX[1]) * s


def to_tall(x, y):
    s = 1152 / (TALL_BOX[2] - TALL_BOX[0]); return (x - TALL_BOX[0]) * s, (y - TALL_BOX[1]) * s


if __name__ == '__main__':
    im = Image.open(sys.argv[1]).convert('RGB')
    tint = (1.45, 0.80, 0.35) if len(sys.argv) > 4 and sys.argv[4] == 'feature' else (0.80, 0.97, 1.30)
    cut(im, WIDE_BOX, (2048, 1152), (0.5, 0.47), tint=tint).save(sys.argv[2])
    cut(im, TALL_BOX, (1152, 2048), (0.5, 0.42), tint=tint).save(sys.argv[3])
