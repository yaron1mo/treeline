"""Remove the motion model's red hit flash / red specks: drop saturated-red pixels and tiny loose islands."""
from PIL import Image
import numpy as np
from scipy import ndimage
import os
os.makedirs('src/fall-clean',exist_ok=True)
for i in [2,3,4,5,6,7,8,9,11]:
    a=np.array(Image.open(f'gen/fall-7101/f{i:02d}.png').convert('RGBA')).astype(int)
    r,g,b,al=a[...,0],a[...,1],a[...,2],a[...,3]
    red=(r>g+55)&(r>b+45)&(al>0)
    a[red]=0
    op=a[...,3]>127
    lab,n=ndimage.label(op); sizes=ndimage.sum(op,lab,range(1,n+1))
    keep=np.isin(lab,1+np.flatnonzero(sizes>=12))
    a[~keep]=0; a[...,3]=np.where(keep,255,0)
    Image.fromarray(a.astype('uint8')).save(f'src/fall-clean/f{i:02d}.png')
    print(i,int(red.sum()))
