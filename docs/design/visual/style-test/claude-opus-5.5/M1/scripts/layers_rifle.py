"""Weapon layer cut, both views. base = no-rifle inpaint inside the rifle mask; weapon = original pixels in the mask.
Layer test: body-nohelmet-norifle + rifle + helmet == original look (0 different px)."""
from PIL import Image
import numpy as np
pal=np.array(Image.open('look/palette.png').convert('RGB')).reshape(-1,3).astype(int)
def snap(a):
    rgb=a[...,:3].reshape(-1,3).astype(int)
    idx=((rgb[:,None,:]-pal[None])**2).sum(-1).argmin(1)
    o=pal[idx].reshape(a.shape[0],a.shape[1],3)
    r=np.dstack([o,np.where(a[...,3]>127,255,0)]).astype('uint8'); r[r[...,3]==0]=0; return r
for v,g in (('diagonal','gen/norifle-diag-4101.png'),('straight','gen/norifle-str-4102.png')):
    orig=np.array(Image.open(f'look/{v}-ready.png'))
    body=np.array(Image.open(f'look/{v}-body-nohelmet.png'))
    gen=snap(np.array(Image.open(g).convert('RGBA')))
    m=np.array(Image.open(f'src/mask-rifle-{v}.png').convert('L'))>127
    base=body.copy(); base[m]=gen[m]
    w=np.zeros_like(orig); sel=m&(orig[...,3]>0); w[sel]=orig[sel]
    base[m&(orig[...,3]==0)]=0
    Image.fromarray(base).save(f'look/{v}-body-nohelmet-norifle.png'); Image.fromarray(w).save(f'look/{v}-rifle.png')
    c=Image.fromarray(base); c.alpha_composite(Image.fromarray(w)); c.alpha_composite(Image.open(f'look/{v}-helmet.png'))
    print(v,'rifle px',int(sel.sum()),'layer test: composite diff px',int((np.array(c)!=orig).any(-1).sum()))
