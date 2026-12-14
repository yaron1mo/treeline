from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
from collections import Counter
out=Path(__file__).resolve().parent
prior=out.parent/'contest/astra'; refs=out.parent/'recruit-v2'
def im(f):return Image.open(f).convert('RGBA')
def background(im,bg):
 tile=Image.new('RGBA',im.size,bg);tile.alpha_composite(im);return tile.convert('RGB')
colors=Counter()
for n in ('ref0','ref1'):
 for r,g,b,a in im(refs/(n+'.png')).getdata():
  if a==255:colors[(r,g,b)]+=1
pal=np.array([p for p,v in colors.items() if v>=4 and max(p)>12],float)
for name in ('front','mid','diagonal'):
 src=im(out/(name+'-source.png')).resize((80,80),Image.Resampling.LANCZOS)
 alpha=src.getchannel('A').point(lambda a:255 if a>112 else 0)
 src=src.filter(ImageFilter.UnsharpMask(radius=.75,percent=92,threshold=3))
 ary=np.array(src)[:,:,:3].astype(float);ary=(ary-84)*1.13+91
 dif=(pal-ary[:,:,None,:])*[.85,1,.75];rgb=pal[(dif*dif).sum(axis=-1).argmin(axis=2)].astype('uint8')
 # Ink the outermost edge from the visible alpha boundary.
 edge=(np.array(alpha)!=0)&(np.array(alpha.filter(ImageFilter.MinFilter(3)))==0)
 rgb[edge]=(48,39,33)
 pix=Image.fromarray(rgb);pix.putalpha(alpha);pix.save(out/(name+'.png'))
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
header=ImageFont.truetype(fontpath,22);small=ImageFont.truetype(fontpath,16)
paper='#212620';ink='#efeada';muted='#c4c6b5';green='#717b56'
sheet=Image.new('RGB',(800,492),paper);d=ImageDraw.Draw(sheet)
for i,n in enumerate(['Еталон','Astra · до','Astra · зараз','Розмір 1×']):
 d.text((24+i*195,16),n,fill=ink,font=header)
for j,name in enumerate(('front','diagonal')):
 ims=[im(refs/f'ref{j}.png'),im(prior/(name+'.png')),im(out/(name+'.png'))]
 for i,item in enumerate(ims):sheet.paste(background(item,green).resize((160,160),Image.Resampling.NEAREST),(24+i*195,61+j*214))
 sheet.paste(background(ims[-1],green),(621,101+j*214))
 d.text((24,226+j*214),['Фронт','Діагональ'][j],font=small,fill=muted)
sheet.save(out/'comparison.png')
a=background(im(out/'studio.png'),'#5b6354').resize((552,552),Image.Resampling.LANCZOS)
b=background(im(out/'portrait.png'),'#5b6354').resize((552,552),Image.Resampling.LANCZOS)
hero=Image.new('RGB',(1108,552),paper);hero.paste(a,(0,0));hero.paste(b,(556,0));hero.save(out/'model-review.jpg',quality=93)
