from PIL import Image,ImageFilter,ImageChops,ImageDraw
from collections import Counter
import numpy as np
def rgba(file):
 return Image.open(file).convert('RGBA')
refs=[rgba('ref0.png'),rgba('ref1.png')]
palette=np.array([p[:3] for p,n in Counter(refs[1].getdata()).items() if p[3]==255],float)
panel=Image.new('RGB',(960,496),'#232522')
d=ImageDraw.Draw(panel)
for i,name in enumerate(['front','diagonal']):
 ref=refs[i];ref=ref.crop(ref.getbbox())
 new=rgba(name+'.png');new=new.crop(new.getbbox())
 h=ref.height-2;new=new.resize((round(new.width*h/new.height),h),Image.Resampling.LANCZOS)
 mask=new.getchannel('A').point(lambda x:255 if x>120 else 0)
 arr=np.array(new)[:,:,:3].astype(float)
 arr=(arr-95)*1.20+95
 pix=Image.fromarray(palette[((arr[:,:,None,:]-palette)**2).sum(axis=3).argmin(axis=2)].astype('uint8')).convert('RGBA');pix.putalpha(mask)
 framed=Image.new('RGBA',(new.width+2,h+2));framed.paste(pix,(1,1));ol=Image.new('RGBA',framed.size,(38,32,23,0));ol.putalpha(framed.getchannel('A').filter(ImageFilter.MaxFilter(3)));ol.alpha_composite(framed)
 for j,img in enumerate([ref,ol]):
  tile=Image.new('RGBA',(80,80),'#727d56');tile.alpha_composite(img,((80-img.width)//2,68-img.height));x=(i*2+j)*240
  panel.paste(tile.resize((240,240),Image.Resampling.NEAREST),(x,75));panel.paste(tile,(x+80,353));d.text((x+12,44),['APPROVED','3D v2'][j]+' / '+name.upper(),fill='white')
panel.crop((0,25,960,445)).save('comparison.png')
sheet=Image.new('RGB',(960,480),'#484b46')
for i,name in enumerate(['studio','back']):
 im=rgba(name+'.png');sheet.paste(im,(480*i,0),im)
sheet.save('model.png')
