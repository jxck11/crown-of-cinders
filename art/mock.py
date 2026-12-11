"""Mock game screens for review (not shipped)."""
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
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
def screen(out, feature):
    W,H=1920,1080
    bg=Image.open(f"{B}/scene_png/{'bg_feature' if feature else 'bg_base'}.png").convert('RGBA').resize((1920,1920),Image.LANCZOS).crop((0,420,1920,1500))
    k=1.5; fw,fh=int(708*k),int(608*k); cx,cy=W//2,H//2+20
    for n in ('frame_bg','frame_edge'):
        paste(bg, Image.open(f"{B}/scene_png/{n}.png").convert('RGBA'), cx, cy, fw, fh)
        if n=='frame_bg':
            board=[['H2','L1','L4','H4','L2'],['L5','H1','L2','L3','H3'],['L2','L4','S','L1','L5'],['H3','L3','L1','W','L4'],['L4','H2','L5','L3','H1'],['L1','L5','H4','L2','L3']]
            if feature: board[2][1]='P'; board[1][3]='S'; board[4][0]='S'
            embers={(0,1):('low','x2'),(1,1):('low','x3'),(2,1):('mid','x8'),(3,2):('low','x2')} if not feature else {(c,r):(('high','x64') if (c+r)%5==0 else ('mid','x16') if (c*2+r)%3==0 else ('low','x4')) for c in range(6) for r in range(5) if (c*7+r*3)%4!=1}
            f=ImageFont.truetype('build/fonts/Cinzel-Black.ttf',34)
            for c in range(6):
                for r in range(5):
                    x=cx+(c-2.5)*100*k; y=cy+(r-2)*100*k
                    if (c,r) in embers:
                        t,txt=embers[(c,r)]
                        paste(bg, Image.open(f"{B}/extras_png/ember_{t}.png").convert('RGBA'), x, y, 118*k)
                    s=RATIO[board[c][r]]*100*k
                    paste(bg, Image.open(f"{B}/png2x/{board[c][r]}.png").convert('RGBA'), x, y, s)
                    if (c,r) in embers:
                        d=ImageDraw.Draw(bg); d.text((x+50*k-12,y+50*k-10),embers[(c,r)][1],font=f,fill=(255,243,190),anchor='rs',stroke_width=5,stroke_fill=(42,13,6))
    if feature:
        g=Image.open(f"{B}/scene_png/frame_glow.png").convert('RGBA').resize((fw,fh),Image.LANCZOS)
        bg=add(bg,g,(cx-fw//2,cy-fh//2)).convert('RGBA')
        ph=Image.open(f"{B}/extras_png/phoenix_full.png").convert('RGBA')
        paste(bg, ph, cx+10, cy-40, 760)
        paste(bg, Image.open(f"{B}/extras_png/win_rebirth.png").convert('RGBA'), cx, 900, 900)
        d=ImageDraw.Draw(bg); d.text((cx,930),'REBIRTH   5,280x',font=ImageFont.truetype('build/fonts/Cinzel-Black.ttf',70),fill=(255,233,160),anchor='mm',stroke_width=6,stroke_fill=(42,13,6))
    paste(bg, Image.open(f"{B}/extras_png/logo.png").convert('RGBA'), 215, 190, 380)
    if not feature:
        x=1700
        for i,n in enumerate(('buy_freespins','buy_inferno','buy_phoenix')):
            paste(bg, Image.open(f"{B}/extras_png/{n}.png").convert('RGBA'), x, 230+i*300, 210)
    bg.convert('RGB').save(out, quality=92)
screen(sys.argv[1], False); screen(sys.argv[2], True)
