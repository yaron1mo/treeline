"""Death palette = shared look palette + 12 goo/bone colours from the approved gore set."""
from PIL import Image
import numpy as np
G='../../../approved/recruit/gore/'
cols=set()
for f in ['splat-01.png','splat-02.png','splat-03.png','chunk-02-bone.png','chunk-06-bone.png','wound-01.png','chunk-01.png','chunk-05.png']:
    a=np.array(Image.open(G+f).convert('RGBA')); cols|=set(map(tuple,a[a[...,3]>127][:,:3]))
pal=[tuple(c) for c in np.array(Image.open('look/palette.png').convert('RGB')).reshape(-1,3)]
gore=Image.fromarray(np.array(sorted(cols),dtype='uint8').reshape(1,-1,3)).quantize(12,method=Image.MEDIANCUT,dither=Image.NONE)
allp=pal+[tuple(c) for c in np.array(gore.getpalette()[:36]).reshape(-1,3)]
im=Image.new('RGBA',(len(allp),1))
for i,c in enumerate(allp): im.putpixel((i,0),tuple(int(v) for v in c)+(255,))
im.save('look/palette-death.png'); print(len(allp))
