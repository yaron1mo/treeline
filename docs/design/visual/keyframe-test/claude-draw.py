from PIL import Image, ImageDraw
from collections import Counter
H=lambda s: tuple(int(s[i:i+2],16) for i in (1,3,5))+(255,)
im=Image.open('B_straight-shoot-01.png').convert('RGBA'); px=im.load(); W,Hh=im.size
olive={H(c) for c in ['#464532','#51513b','#54553e','#494935','#403f2d','#3c3a2a','#4e4d38','#4d4536','#595a43','#646248','#8e8464','#0f0d08']}
mask=set((x,y) for x in range(W) for y in range(50,84) if px[x,y][3] and px[x,y] in olive)
dark={H(c) for c in ['#1d1a13','#18150d','#221a13','#261e16','#211e18','#1e1611','#26221a','#2c201a','#332e21','#393425']}
for x in range(50,66):
    for y in range(66,84):
        t=58+(x-38)*22/24
        if abs(y-t)<=2.2 and px[x,y][3] and px[x,y] in dark|olive: mask.add((x,y))
# 1. remove rifle: transparent if outside silhouette, else fill from neighbours
for it in range(8):
    new={}
    for (x,y) in list(mask):
        nb=[px[x+dx,y+dy] for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)) if (x+dx,y+dy) not in mask]
        if not nb: continue
        trans=sum(1 for c in nb if c[3]==0)
        if trans>=4 or trans==len(nb): new[(x,y)]=(0,0,0,0)
        else:
            op=[c for c in nb if c[3]]
            new[(x,y)]=Counter(op).most_common(1)[0][0]
    for k,v in new.items(): px[k]=v; mask.discard(k)
    if not mask: break
# re-outline: any opaque pixel touching transparent that is light -> keep; add dark outline where body edge lost it
OUT=H('#1d1a13')
def P(x,y,c): px[x,y]=H(c) if isinstance(c,str) else c
# 2. arms reach in to the rifle
d=ImageDraw.Draw(im)
def sleeve(a,b):
    d.line([a,b],fill=H('#1d1a13'),width=5)
    d.line([a,b],fill=H('#7c613e'),width=3)
    d.line([(a[0],a[1]+1),(b[0],b[1]+1)],fill=H('#5c452f'),width=1)
    d.line([(a[0],a[1]-1),(b[0],b[1]-1)],fill=H('#9b7e54'),width=1)
sleeve((33,57),(41,60))
sleeve((62,58),(53,63))
# 3. rifle, pointing at the viewer (down the screen), seen nearly end-on
cx=47
d.rectangle([cx-3,52,cx+3,58],fill=H('#1d1a13'))      # receiver outline
d.rectangle([cx-2,53,cx+2,57],fill=H('#464532'))      # receiver
d.line([(cx-2,53),(cx+2,53)],fill=H('#646248'))       # top light
d.rectangle([cx-1,51,cx+1,52],fill=H('#18150d'))      # optic
P(cx-1,51,'#8e8464')
d.rectangle([cx+3,56,cx+5,61],fill=H('#1d1a13'))      # magazine outline
d.rectangle([cx+4,57,cx+4,60],fill=H('#3d2e23'))      # magazine
d.rectangle([cx-2,58,cx+2,66],fill=H('#1d1a13'))      # handguard + barrel outline
d.rectangle([cx-1,58,cx+1,65],fill=H('#51513b'))      # handguard
d.line([(cx-1,58),(cx-1,65)],fill=H('#646248'))       # light edge
d.rectangle([cx-2,66,cx+2,69],fill=H('#0f0d08'))      # muzzle (dark, toward the viewer)
d.rectangle([cx-1,67,cx+1,68],fill=H('#221a13'))
P(cx-2,66,'#8e8464'); P(cx+2,66,'#595a43')
# 4. hands
def hand(x,y):
    d.rectangle([x-1,y-1,x+3,y+3],fill=H('#2c201a'))
    d.rectangle([x,y,x+2,y+2],fill=H('#cb8374'))
    P(x,y,'#e59e8e'); P(x+1,y,'#da8e7f'); P(x+2,y+2,'#a86c59'); P(x,y+2,'#a86c59')
hand(40,57)   # grip hand (pig's right)
hand(50,61)   # support hand under the handguard
im.save('claude.png')
bg=Image.new('RGBA',im.size,(107,122,74,255)); bg.alpha_composite(im)
bg.resize((W*6,Hh*6),Image.NEAREST).save('claude-6x.png')
src=Image.open('B_straight-shoot-01.png').convert('RGBA'); b2=Image.new('RGBA',src.size,(107,122,74,255)); b2.alpha_composite(src)
sheet=Image.new('RGBA',(W*12+20,Hh*6),(40,40,40,255)); sheet.paste(b2.resize((W*6,Hh*6),Image.NEAREST),(0,0)); sheet.paste(bg.resize((W*6,Hh*6),Image.NEAREST),(W*6+20,0)); sheet.save('cmp.png')
