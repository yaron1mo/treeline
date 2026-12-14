"""Helmet masks by a brim line per column (hand-read from the grid zooms). White = helmet region."""
from PIL import Image
import numpy as np
from scipy import ndimage
BRIM={'diagonal':lambda x:34 if x<=27 else (43 if x<=43 else 33),
      'straight':lambda x:33 if x<=29 else (43 if x<=50 else 33)}
for v,br in BRIM.items():
    a=np.array(Image.open(f'look/{v}-ready.png'))
    op=a[...,3]>0
    m=np.zeros(op.shape,bool)
    for x in range(80):
        for y in range(80):
            if op[y,x] and y<=br(x): m[y,x]=True
    m=ndimage.binary_dilation(m,iterations=1)&(~op|m)  # 1 px into transparency only
    Image.fromarray((m*255).astype('uint8')).convert('RGB').save(f'src/mask-helmet-{v}.png')
    print(v,m.sum())
