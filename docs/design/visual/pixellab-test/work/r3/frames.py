# Build aim, recoil (upper body + rifle 1 px back = up the screen), recover, aim from the key frame.
import sys
from PIL import Image
key=Image.open(sys.argv[1]).convert('RGBA'); out=sys.argv[2]
W,H=key.size
def shift_up(im,y0,y1,dy=1):
  # move rows y0..y1 up by dy; the row freed at y1 keeps the original pixels (fills the gap)
  r=im.copy(); s=im.load(); p=r.load()
  for y in range(y0-dy,y1-dy+1):
    for x in range(W): p[x,y]=s[x,y+dy]
  return r
recoil=shift_up(key,17,54)   # head, helmet, shoulders, rifle and hands; legs stay on the ground
# recover: only the head and rifle area half-way = rifle still back, head back in place
rec=key.copy(); rp=rec.load(); rs=recoil.load()
for y in range(40,60):
  for x in range(24,40): rp[x,y]=rs[x,y] if y<55 else rp[x,y]
frames=[key,recoil,key,key]
for i,f in enumerate(frames,1): f.save(f'{out}-{i:02d}.png')
# recover: rifle, hands and shoulders back in place; head still 1 px back (it follows 1 frame later)
rec=key.copy(); rp=rec.load(); rs=recoil.load()
for y in range(16,48):
  for x in range(W): rp[x,y]=rs[x,y]
rec.save(f'{out}-03.png')
