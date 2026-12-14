"""One shared palette for both views: quantize the two chosen views together, map both to it.
usage: palette.py diag.png straight.png ncolours outdir"""
import sys
from PIL import Image
import numpy as np
d,s,n,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
ims=[np.array(Image.open(f).convert('RGBA')) for f in (d,s)]
for a in ims: a[...,3]=np.where(a[...,3]>127,255,0)
both=np.concatenate([a[...,:3] for a in ims],axis=1)
mask=np.concatenate([a[...,3]>0 for a in ims],axis=1)
px=both[mask].reshape(1,-1,3).astype('uint8')
pal_img=Image.fromarray(px).quantize(n,method=Image.MEDIANCUT,dither=Image.NONE)
pal=np.array(pal_img.getpalette()[:3*n]).reshape(-1,3)
def snap(a):
    rgb=a[...,:3].reshape(-1,3).astype(int)
    idx=((rgb[:,None,:]-pal[None])**2).sum(-1).argmin(1)
    o=pal[idx].reshape(a.shape[0],a.shape[1],3)
    r=np.dstack([o,a[...,3]]).astype('uint8'); r[a[...,3]==0]=0; return r
for a,name in zip(ims,('diagonal','straight')):
    Image.fromarray(snap(a)).save(f'{out}/{name}-ready.png')
sw=Image.new('RGBA',(n,1))
for i,c in enumerate(sorted(map(tuple,pal),key=lambda c:sum(c))): sw.putpixel((i,0),c+(255,))
sw.save(f'{out}/palette.png'); print('palette',n)
