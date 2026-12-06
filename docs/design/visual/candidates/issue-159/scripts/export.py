import json
from PIL import Image, ImageDraw, ImageFont
R='/home/runner/work/treeline/treeline/'; OUT=R+'docs/design/visual/candidates/issue-159/'
L=json.load(open('/tmp/w/layout.json'))
sheet=Image.open(OUT+'selected-parts-sheet-palette.png').convert('RGBA')
full=Image.new('RGBA',(256,256),(0,0,0,0)); full.paste(sheet,(0,80))
ready=Image.open(R+'docs/design/visual/approved/recruit/final/straight-ready-01.png').convert('RGBA')
parts={}; info={}
for n,d in L.items():
    cx,cy,w,h=d['cell']; cell=full.crop((cx,cy,cx+w,cy+h)); bb=cell.getbbox()
    p=Image.new('RGBA',(bb[2]-bb[0]+2,bb[3]-bb[1]+2),(0,0,0,0)); p.paste(cell.crop(bb),(1,1))
    p.save(OUT+'straight-%s.png'%n); parts[n]=p
    info[n]=(cx+bb[0]-1,cy+bb[1]-1)  # top-left in guide coords
# assembled recruit: put each part back at its source offset
asm=Image.new('RGBA',(80,80),(0,0,0,0))
for n in ['lower-body','upper-body-with-rifle','head']:
    d=L[n]; gx,gy=info[n]; ox,oy=d['src_offset']; px_,py_=d['pos']
    asm.alpha_composite(parts[n],(gx-px_+ox,gy-py_+oy))
asm.save('/tmp/w/assembled.png')
def bbox_rows(im): b=im.getbbox(); return b
print('ready bbox',ready.getbbox(),'assembled bbox',asm.getbbox())
FIELD=(107,122,74,255)
def checker(w,h,s):
    c=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(c); t=max(2,2*s)
    for y in range(0,h,t):
        for x in range(0,w,t): d.rectangle([x,y,x+t-1,y+t-1],fill=(220,220,220,255) if (x//t+y//t)%2==0 else (40,40,40,255))
    return c
font=ImageFont.load_default()
vest=ready.crop((36,50,52,62))  # copy of the approved vest/chest
def layout(S):
    lab=12; pad=6*S
    W=2*(80*S)+3*pad+30; cellw=max(42*S,110); cellh=35*S+lab
    cols=6; W2=W+cols*(cellw+pad)+pad; H=max(80*S+40, 5*(cellh+pad)+pad+ (35*S+lab+pad))+20
    img=Image.new('RGBA',(W2,H),(250,250,250,255)); d=ImageDraw.Draw(img)
    d.text((4,2),'%dx'%S,fill=(0,0,0),font=font)
    y0=16
    for i,(im,t) in enumerate([(ready,'approved ready'),(asm,'assembled: head+upper+lower')]):
        x0=20+i*(80*S+pad)
        bg=Image.new('RGBA',(80*S,80*S),FIELD); bg.alpha_composite(im.resize((80*S,80*S),Image.NEAREST)); img.paste(bg,(x0,y0))
        d.text((x0,y0+80*S+2),t,fill=(0,0,0),font=font)
    # row marks in margin: crown row 20, sole row 73, ground point x=40,y=74
    for row,t,col in [(20,'crown',(200,0,200)),(73,'sole',(0,0,220))]:
        yy=y0+row*S; d.line([(8,yy),(20+2*80*S+pad+6,yy)],fill=col,width=1); d.text((W-28,yy-6),t,fill=col,font=font)
    gx,gy=40,74
    for i in range(2):
        x0=20+i*(80*S+pad); d.ellipse([x0+gx*S-3,y0+gy*S-3,x0+gx*S+3,y0+gy*S+3],outline=(255,0,0))
    d.text((4,y0+gy*S-6),'gp',fill=(255,0,0),font=font)
    for k,n in enumerate(L):
        r,c=divmod(k,cols); x=W+pad+c*(cellw+pad); y=y0+r*(cellh+pad)
        img.paste(checker(cellw,35*S,S),(x,y))
        p=parts[n].resize((parts[n].width*S,parts[n].height*S),Image.NEAREST)
        img.alpha_composite(p,(x+(cellw-p.width)//2,y+(35*S-p.height)//2))
        d.text((x,y+35*S+1),n,fill=(0,0,0),font=font)
    # wounds on copies of the approved vest
    y=y0+5*(cellh+pad)
    for k in range(3):
        v=vest.copy(); w=parts['wound-%02d'%(k+1)]; v.alpha_composite(w,((v.width-w.width)//2,(v.height-w.height)//2))
        bg=Image.new('RGBA',v.size,FIELD); bg.alpha_composite(v); bg=bg.resize((v.width*S,v.height*S),Image.NEAREST)
        x=W+pad+k*(cellw+pad); img.paste(bg,(x,y)); d.text((x,y+bg.height+1),'wound-%02d on vest'%(k+1),fill=(0,0,0),font=font)
    return img
def variants(S):
    ims=[('start',ready)]+[('guide',Image.open(OUT+'guide.png'))]+[('v%d'%v+(' (selected)' if v==3 else ''),Image.open(OUT+'variant-%d-attempt-1-raw.png'%v)) for v in (1,2,3)]
    W=sum(im.width*S+10 for _,im in ims)+10; H=256*S+30
    img=Image.new('RGBA',(W,H),(250,250,250,255)); d=ImageDraw.Draw(img); x=10
    d.text((2,2),'start | guide | v1 | v2 | v3  %dx'%S,fill=(0,0,0),font=font)
    for t,im in ims:
        bg=Image.new('RGBA',im.size,FIELD); bg.alpha_composite(im.convert('RGBA')); bg=bg.resize((im.width*S,im.height*S),Image.NEAREST)
        img.paste(bg,(x,16)); d.text((x,16+bg.height+2),t,fill=(0,0,0),font=font); x+=bg.width+10
    return img
blocks=[layout(1),layout(4),variants(1),variants(4)]
W=max(b.width for b in blocks); H=sum(b.height+10 for b in blocks)
comp=Image.new('RGBA',(W,H),(250,250,250,255)); y=0
for b in blocks: comp.paste(b,(0,y)); y+=b.height+10
comp.convert('RGB').save(OUT+'compare.png'); print(comp.size)
