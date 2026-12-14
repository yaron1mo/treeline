from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np
from collections import Counter
out=Path(__file__).parent
refdir=out.parent/'recruit-v2'
colors=Counter()
for i in [0,1]:
 for p in Image.open(refdir/f'ref{i}.png').convert('RGBA').getdata():
  if p[3]==255:colors[p[:3]]+=1
pal=np.array([p for p,c in colors.items() if c>=2],float)
for name in ['front','diagonal','mid']:
 s=Image.open(out/(name+'-hi.png')).convert('RGBA').resize((80,80),Image.Resampling.LANCZOS)
 mask=s.getchannel('A').point(lambda a:255 if a>112 else 0)
 ar=np.array(s.filter(ImageFilter.UnsharpMask(.7,110,3)))[:,:,:3].astype(float)
 ar=(ar-74)*1.12+85
 diff=(ar[:,:,None,:]-pal)*[.9,1,.75]
 px=pal[(diff**2).sum(axis=3).argmin(axis=2)].astype('uint8')
 edge=(np.array(mask)>0)&(np.array(mask.filter(ImageFilter.MinFilter(3)))==0)
 px[edge]=np.minimum(px[edge],(56,48,37))
 im=Image.fromarray(px);im.putalpha(mask);im.save(out/(name+'.png'))
