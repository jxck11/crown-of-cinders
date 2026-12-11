"""Helpers shared by the mock scripts."""
import numpy as np
from PIL import Image
B='build'
RATIO={'H1':1.04,'H2':1.04,'H3':1.04,'H4':1.02,'L1':.92,'L2':.92,'L3':.92,'L4':.92,'L5':.92,'W':1.06,'P':1.14,'S':1.12}
def add(base, im, xy):  # additive blend
    a=np.array(base).astype(float); x,y=xy
    g=np.array(im.convert('RGBA')).astype(float)
    h,w=g.shape[:2]
    x0,y0=max(0,x),max(0,y); x1,y1=min(base.width,x+w),min(base.height,y+h)
    if x1<=x0 or y1<=y0: return base
    gg=g[y0-y:y1-y,x0-x:x1-x]
    a[y0:y1,x0:x1,:3]=np.clip(a[y0:y1,x0:x1,:3]+gg[...,:3]*gg[...,3:4]/255,0,255)
    return Image.fromarray(a.astype('uint8'))
def paste(base, im, cx, cy, w=None, h=None):
    if w: im=im.resize((int(w), int(h or w*im.height/im.width)), Image.LANCZOS)
    base.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
