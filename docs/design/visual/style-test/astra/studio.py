"""Run from the folder containing this file. Coordinates are zero based."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from scipy import ndimage as ndi

anchor = Path('../../approved/recruit/final')
views = ['straight','diagonal']
# Ash, patinated metal, field green, canvas, skin and bone.
ramps = ['151317 272127 392e2a 4f3d34 705144 986c54 c69268',
         '2b3033 424445 62615e 89877a b8b6a1',
         '30332a 414431 56583c 6b6d48 8a8959 aba776 d7c995',
         '44342a 62482f 826142 9e7954 ba946b d2b38b edd2a3',
         '522b2a 773733 a74b41 c76a56 e58a70 f9ac88 ffc79b',
         'a99e80 e6d9ac fff2cc fffef2',
         '262d29 394336 50604a 738661 a1b379 c2ce8b e0e7ae']
palette=np.array([list(bytes.fromhex(c)) for r in ramps for c in r.split()],np.uint8)
P=[tuple(int(t) for t in c)+(255,) for c in palette]
def blank(size=(80,80)): return Image.new('RGBA',size)
def rgba(f): return Image.open(f).convert('RGBA')
def put(bg,img,x=0,y=0):
    bg.alpha_composite(img,(int(round(x)),int(round(y))))
    return bg
def combine(*imgs):
    out=blank(imgs[0].size)
    for img in imgs: put(out,img)
    return out
def move(img,x,y): return put(blank(img.size),img,x,y)
def mask(im): return np.array(im.getchannel('A'))>125
def cut(im,m):
    a=np.array(im)
    a[~m]=0
    return Image.fromarray(a)
def poly(points,size=(80,80)):
    i=Image.new('L',size)
    ImageDraw.Draw(i).polygon(points,255)
    return np.array(i)>0
def quant(im,allowed=None):
    a=np.array(im)
    m=mask(im)
    col=palette if allowed is None else palette[allowed]
    dist=((a[m,:3].astype(float)[:,None]-col[None])**2*[1,1.15,.85]).sum(2)
    a[m,:3]=col[dist.argmin(1)]
    a[m,3]=255
    a[~m]=0
    return Image.fromarray(a)
def ink(im,outer=False):
    a=np.array(im)
    m=mask(im)
    if outer: a[ndi.binary_dilation(m)&~m]=P[0]
    else:
        edge=m&~ndi.binary_erosion(m)
        a[edge & (a[:,:,1]<80)]=P[0]
    return Image.fromarray(a)
def stamp(im,x,y,s):
    for j,row in enumerate(s.split('/')):
        for i,k in enumerate(row):
            if k!='.': im.putpixel((x+i,y+j),P[int(k,36)] if k!='-' else (0,0,0,0))
    return im
def fixbase(im):
    x,y,r,b=im.getbbox()
    return move(im,0,75-b)
def export(path,v,layers):
    out=path/'layers'/v
    out.mkdir(exist_ok=True,parents=True)
    for name,i in layers.items(): i.save(out/(name+'.png'))
    combined=combine(*layers.values())
    assert combined.getbbox()[3]==75,(path,combined.getbbox())
    assert not np.any(ndi.binary_fill_holes(mask(layers['body'])) & ~mask(layers['body']) & mask(layers['helmet']))
    combined.save(path/(v+'.png'))
    print(path,v,combined.getbbox(),len(combined.getcolors(4096))-1)
    return combined
def font(size):
    for f in ['C:/Windows/Fonts/consolab.ttf','DejaVuSansMono-Bold.ttf']:
        try: return ImageFont.truetype(f,size)
        except OSError: pass
    return ImageFont.load_default()
def label(im,xy,s,sz=15,color='#efe7cb',anchor='mm'):
    ImageDraw.Draw(im).text(xy,s,font=font(sz),fill=color,anchor=anchor)
def field(width,height,seed=860,detail=True):
    rng=np.random.default_rng(seed)
    a=np.zeros((height,width,3),float)+[138,139,112]
    if detail:
        for amp,w in [(6,14),(3,4),(1.6,1)]:
            haze=rng.normal(size=(height//w+2,width//w+2))
            a+=amp*ndi.zoom(haze,w,order=1)[:height,:width,None]
    return Image.fromarray(a.astype('uint8'),'RGB').convert('RGBA')
def plate(path):
    out=Image.new('RGB',(888,600),'#232522')
    d=ImageDraw.Draw(out)
    for j,view in enumerate(views):
        x=24+432*j
        label(out,(x,28),('SOUTH','SOUTH WEST')[j],17,anchor='lm')
        for k,img in enumerate([rgba(anchor/(view+'-ready-01.png')),rgba(path/(view+'.png'))]):
            u=x+210*k
            label(out,(u+102,60),['ANCHOR','TEST'][k],15,'#d7c995')
            cutout=fixbase(img).crop((14,11,66,79))
            out.paste(field(52,68,detail=False).resize((208,272),0),(u,80))
            def place(z,xx,yy):
                sprite=cutout.resize((52*z,68*z),0)
                out.paste(sprite,(xx,yy),sprite)
            place(4,u,80)
            out.paste(field(208,162,detail=False),(u,377))
            place(1,u+14,444)
            place(2,u+86,380)
            label(out,(u+40,559),'1x',14)
            label(out,(u+138,559),'6.5 mm*',14)
    label(out,(444,365),'4x',13)
    label(out,(444,586),'* 100 px at 391 ppi   /   view at native resolution',14,'#ABA991')
    out.save(path/'compare.png',dpi=(391,391))