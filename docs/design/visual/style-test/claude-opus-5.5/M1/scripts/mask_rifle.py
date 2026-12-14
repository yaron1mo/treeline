"""Rifle region masks (hand-read from grid zooms): a band along the rifle line (+ magazine box in the diagonal)."""
from PIL import Image
import numpy as np
from scipy import ndimage
def band(v,P0,P1,r,box=None,grow=True):
    a=np.array(Image.open(f'look/{v}-ready.png')); op=a[...,3]>0
    P0,P1=np.array(P0,float),np.array(P1,float); m=np.zeros((80,80),bool)
    for y in range(80):
        for x in range(80):
            p=np.array([x,y],float); t=np.clip(np.dot(p-P0,P1-P0)/np.dot(P1-P0,P1-P0),0,1)
            if np.linalg.norm(p-(P0+t*(P1-P0)))<=r or (box and box[0]<=x<=box[1] and box[2]<=y<=box[3]): m[y,x]=True
    m&=ndimage.binary_dilation(op,iterations=1) if grow else op
    Image.fromarray((m*255).astype('uint8')).convert('RGB').save(f'src/mask-rifle-{v}.png'); print(v,m.sum())
band('diagonal',(19,66),(41,53),3.6,box=(31,38,58,70))
band('straight',(28,44),(42,64),3.2,grow=False)
