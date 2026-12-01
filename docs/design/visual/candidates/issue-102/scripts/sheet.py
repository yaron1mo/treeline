import sys,shutil
from PIL import Image, ImageDraw, ImageFont
R=sys.argv[1]; OUT=sys.argv[2]; W='/tmp/w'
BG=(0x6b,0x7a,0x4a,255)
src=Image.open(R+'/docs/design/visual/approved/recruit/final/straight-ready-01.png').convert('RGBA')
res=Image.open(W+'/conv-2.png').convert('RGBA')
pal=set(Image.open(R+'/docs/design/visual/approved/palette-a-clean.png').convert('RGB').getdata())
F=ImageFont.load_default(size=14)
def meas(im):
    a=im.getchannel('A').point(lambda v:255 if v>=128 else 0); x0,y0,x1,y1=a.getbbox()
    # boots: opaque pixels in rows 64..73 inside x 31..48
    xs=[x for y in range(64,80) for x in range(31,49) if im.getpixel((x,y))[3]>=128]
    gx=(min(xs)+max(xs))/2
    px=[p for p in im.getdata() if p[3]>0]
    return dict(top=y0,sole=y1-1,left=x0,right=x1-1,w=x1-x0,h=y1-y0,gx=gx,gy=y1-1,
        cols=len(set(p[:3] for p in px)),off=sum(1 for p in px if p[:3] not in pal),
        semi=sum(1 for p in px if p[3]<255),size=im.size,transparent=im.getpixel((0,0))[3]==0)
ms,mr=meas(src),meas(res)
def on(im,s):
    t=Image.new('RGBA',im.size,BG); t.alpha_composite(im); return t.resize((im.width*s,im.height*s),Image.NEAREST)
def lab(d,xy,t,c=(255,255,255)): d.text(xy,t,font=F,fill=c)
SW=1720
# section 1 clean pair 1x + 4x
s1=Image.new('RGBA',(SW,420),BG); d=ImageDraw.Draw(s1)
lab(d,(10,6),'Clean pair: approved start (left) | selected result, variant 2, seed 10202 (right). 1x and 4x, nearest neighbour.')
s1.paste(on(src,1),(20,40)); s1.paste(on(res,1),(120,40))
s1.paste(on(src,4),(240,40)); s1.paste(on(res,4),(580,40))
lab(d,(20,125),'1x'); lab(d,(240,370),'start 4x'); lab(d,(580,370),'result 4x')
# section 2 marked pair 4x
s2=Image.new('RGBA',(SW,500),BG); d=ImageDraw.Draw(s2)
lab(d,(10,6),'Marked pair 4x: cyan = top row, yellow = lowest sole row, magenta = width, red cross = ground point')
for i,(im,m,name) in enumerate([(src,ms,'start'),(res,mr,'result')]):
    ox,oy=20+i*420,40; s2.paste(on(im,4),(ox,oy))
    d.line([ox-10,oy+m['top']*4,ox+330,oy+m['top']*4],fill=(0,255,255),width=1)
    d.line([ox-10,oy+(m['sole']+1)*4,ox+330,oy+(m['sole']+1)*4],fill=(255,255,0),width=1)
    yw=oy+330; d.line([ox+m['left']*4,yw,ox+(m['right']+1)*4,yw],fill=(255,0,255),width=2)
    gx=ox+int((m['gx']+0.5)*4); gy=oy+(m['gy']+1)*4
    d.line([gx-6,gy,gx+6,gy],fill=(255,0,0),width=2); d.line([gx,gy-6,gx,gy+6],fill=(255,0,0),width=2)
    for k,t in enumerate([f"{name}: top row {m['top']}, sole row {m['sole']}, height {m['h']} px",
        f"width {m['w']} px (x {m['left']}-{m['right']}), ground x {m['gx']} row {m['gy']}",
        f"{m['size'][0]} x {m['size'][1]}, transparent bg: {'yes' if m['transparent'] else 'no'}",
        f"visible colours {m['cols']}, off-palette px {m['off']}, semi-alpha px {m['semi']}"]):
        lab(d,(ox,yw+8+k*18),t)
lab(d,(20,470),'Values measured on the PNG files before the sheet background. Palette: palette-a-clean.png (31 colours + black).')
# section 3 strip start | guide | v1 | v2 | v3 raw, 4x and 1x
names=['start','guide','v1 raw 10201','v2 raw 10202','v3 raw 10203']
ims=[src,Image.open(W+'/guide.png').convert('RGBA')]+[Image.open(f'{W}/variant-{v}-attempt-1-raw.png').convert('RGBA') for v in (1,2,3)]
conv=[None,Image.open(W+'/mask.png').convert('RGBA')]+[Image.open(f'{W}/conv-{v}.png') for v in (1,2,3)]
s3=Image.new('RGBA',(SW,920),BG); d=ImageDraw.Draw(s3)
lab(d,(10,6),'Strip: start | guide | 3 raw PixelLab variants (row 1, 4x and 1x). Row 2: mask | variants after mask merge + palette conversion.')
for i,(im,n) in enumerate(zip(ims,names)):
    ox=10+i*340; s3.paste(on(im,4),(ox,30)); lab(d,(ox,355),n+'  (4x | 1x:)'); s3.paste(on(im,1),(ox+240,345))
for i,im in enumerate(conv):
    if im is None: continue
    ox=10+i*340; s3.paste(on(im,4),(ox,450))
    lab(d,(ox,775),'mask (white = change)' if i==1 else f'v{i-1} converted'+(' (SELECTED)' if i==3 else '')); s3.paste(on(im,1),(ox+240,800))
lab(d,(10,895),'All large panels are 4x, small panels are 1x, nearest neighbour, background #6b7a4a.')
sheet=Image.new('RGBA',(SW,s1.height+s2.height+s3.height),BG)
sheet.paste(s1,(0,0)); sheet.paste(s2,(0,s1.height)); sheet.paste(s3,(0,s1.height+s2.height))
sheet.convert('RGB').save(OUT+'/compare.png')
res.save(OUT+'/straight-ready-01.png')
for f in ['guide.png','mask.png']+[f'variant-{v}-attempt-1-raw.png' for v in (1,2,3)]: shutil.copy(f'{W}/{f}',OUT+'/'+f)
for v in (1,2,3): shutil.copy(f'{W}/conv-{v}.png',f'{OUT}/variant-{v}-attempt-1-converted.png')
print(ms); print(mr)
