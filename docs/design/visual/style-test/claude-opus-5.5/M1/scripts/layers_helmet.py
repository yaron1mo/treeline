"""Helmet layer cut. base = bald inpaint (snapped to the shared palette inside the mask),
helmet = original pixels that differ from base. Test: base + helmet == original (0 px)."""
import sys
from PIL import Image
import numpy as np
pal=np.array(Image.open('look/palette.png').convert('RGB')).reshape(-1,3).astype(int)
def snap(a):
    rgb=a[...,:3].reshape(-1,3).astype(int)
    idx=((rgb[:,None,:]-pal[None])**2).sum(-1).argmin(1)
    o=pal[idx].reshape(a.shape[0],a.shape[1],3)
    r=np.dstack([o,np.where(a[...,3]>127,255,0)]).astype('uint8'); r[r[...,3]==0]=0; return r
for v,g in (('diagonal','gen/bald-diag-2201.png'),('straight','gen/bald-str-2202.png')):
    orig=np.array(Image.open(f'look/{v}-ready.png'))
    bald=snap(np.array(Image.open(g).convert('RGBA')))
    m=np.array(Image.open(f'src/mask-helmet-{v}.png').convert('L'))>127
    base=orig.copy(); base[m]=bald[m]
    diff=((orig!=base).any(-1)|m)&(orig[...,3]>0)  # whole helmet region, no holes
    helm=np.zeros_like(orig); helm[diff]=orig[diff]
    # where orig is transparent but base is not, the helmet cannot hide it -> make base transparent there
    bad=diff&(orig[...,3]==0); base[bad]=0
    comp=Image.fromarray(base); comp.alpha_composite(Image.fromarray(helm))
    nd=(np.array(comp)!=orig).any(-1).sum()
    Image.fromarray(base).save(f'look/{v}-body-nohelmet.png'); Image.fromarray(helm).save(f'look/{v}-helmet.png')
    # loose helmet: add the missing 1 px outline (used when it flies off)
    from scipy import ndimage
    op=helm[...,3]>0; ring=ndimage.binary_dilation(op)&~op
    loose=helm.copy(); loose[ring]=(30,24,22,255); Image.fromarray(loose).save(f'look/{v}-helmet-loose.png')
    print(v,'helmet px',int((helm[...,3]>0).sum()),'base px fixed',int(bad.sum()),'composite diff px',int(nd))
