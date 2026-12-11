import sys
from PIL import Image, ImageDraw, ImageFont
names=[('H1','Ash King'),('H2','Burning Sceptre'),('H3','Flame Chalice'),('H4','Cinder Ring'),('S','Crown (scatter)'),('P','Phoenix'),('W','Ash Wild'),('L1','Ruby'),('L2','Amber'),('L3','Topaz'),('L4','Garnet'),('L5','Obsidian')]
cols,cell,lab=4,520,70
rows=3; W=cols*cell+80; H=rows*(cell+lab)+200
im=Image.new('RGBA',(W,H),(16,10,18,255))
d=ImageDraw.Draw(im)
ft=ImageFont.truetype('build/fonts/Cinzel-Bold.ttf',64); fs=ImageFont.truetype('build/fonts/Cinzel-Bold.ttf',34)
d.text((W/2,90),'CROWN OF CINDERS  ·  SYMBOLS, FIRST LOOK',font=ft,fill=(255,211,74),anchor='mm')
for i,(n,l) in enumerate(names):
    s=Image.open(f"build/png2x/{n}.png").convert('RGBA').resize((cell-60,cell-60),Image.LANCZOS)
    x=40+(i%cols)*cell; y=170+(i//cols)*(cell+lab)
    d.rounded_rectangle((x+8,y+8,x+cell-8,y+cell+lab-14),28,fill=(26,18,30,255),outline=(70,44,40,255),width=2)
    im.alpha_composite(s,(x+30,y+24))
    d.text((x+cell/2,y+cell+10),l,font=fs,fill=(230,220,235),anchor='mm')
im.convert('RGB').save(sys.argv[1])
