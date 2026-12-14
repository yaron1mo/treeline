"""compare.png: anchor | look A (this run) | look B, both views, at 1x, 4x and phone size (0.5x, body ~25 px ~ 0.65 cm
on a ~96 dpi screen), plus the death strip. Labels are neutral (no model names) for a blind first look."""
from PIL import Image, ImageDraw
import glob
BG=(98,116,72,255)
A='../../../approved/recruit/final/'
rows=[('straight',A+'straight-ready-01.png','look/straight-ready.png','lookB/straight-ready.png'),
      ('diagonal','src/anchor-diagonal-feet74.png','look/diagonal-ready.png','lookB/diagonal-ready.png')]
def tile(f,s,rs=Image.NEAREST):
    im=Image.open(f).convert('RGBA'); c=Image.new('RGBA',im.size,BG); c.alpha_composite(im)
    w=round(80*s); return c.resize((w,w),rs)
W=3*(80+320+40)+40*4; H=2*(320+30)+30+11*0+ 2*320//4*0
death=sorted(glob.glob('death/frames/*.png'))
DS=2; dw=11*80*DS; dh=2*80*DS
W=max(W,dw+40); H=60+2*350+40+dh+40
S=Image.new('RGBA',(W,H),(40,44,36,255)); d=ImageDraw.Draw(S)
d.text((20,10),'columns: anchor (approved) | A: improved recruit | B: "pulled out of a trough" variant ; each: 1x | 4x | phone 0.5x',fill=(230,230,210))
x0=20
for r,(name,*fs) in enumerate(rows):
    y=40+r*350; d.text((20,y),name,fill=(230,230,210)); x=x0
    for lab,f in zip(('anchor','A','B'),fs):
        d.text((x,y+14),lab,fill=(230,230,210))
        S.alpha_composite(tile(f,1),(x,y+30)); S.alpha_composite(tile(f,4),(x+90,y+30)); S.alpha_composite(tile(f,0.5,Image.LANCZOS),(x+420,y+30))
        x+=470
y=40+2*350+10; d.text((20,y),'death: sniper head hit, diagonal, 22 frames at 15 fps (2x)',fill=(230,230,210))
for i,f in enumerate(death):
    S.alpha_composite(tile(f,DS),(20+(i%11)*80*DS,y+20+(i//11)*80*DS))
S.save('compare.png'); print(S.size)
