"""Prepare anchor inputs: diagonal feet to row 74; straight snapped to its own top colours."""
import sys
from PIL import Image
import numpy as np
A='docs/design/visual/approved/recruit/final/'
out=sys.argv[1]
d=Image.open(A+'diagonal-ready-01.png').convert('RGBA')
bb=d.getchannel('A').getbbox(); dy=74-bb[3]+1
c=Image.new('RGBA',(80,80)); c.alpha_composite(d,(0,dy)); c.save(out+'/anchor-diagonal-feet74.png')
s=Image.open(A+'straight-ready-01.png').convert('RGBA')
a=np.array(s); m=a[...,3]>127
a[...,3]=np.where(m,255,0)
rgb=Image.fromarray(a[...,:3]).quantize(32,method=Image.MEDIANCUT).convert('RGB')
b=np.array(rgb); b=np.dstack([b,a[...,3]]); b[~m]=0
Image.fromarray(b.astype('uint8')).save(out+'/anchor-straight-snap32.png')
print('diag shift',dy, 'straight bbox',s.getchannel('A').getbbox())
