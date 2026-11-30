# Round 4: compute the south-west walk fix (spike above helmet removed,
# rifle+hands block copied from the base rotation, moved by the body bob).
# Writes work/r4/sw-changes.json (pixelart_workbench edit) and work/r4/sw-fixed/ (local preview).
# Run from docs/design/visual/pixellab-test/.
import json, os
from PIL import Image
SRC='work/r4/zip/Idle/animations/ready-walk/south-west/frame_%03d.png'
base=Image.open('work/r4/base/south-west.png').convert('RGBA')
def top(im):
    for y in range(80):
        xs=[x for x in range(80) if im.getpixel((x,y))[3]]
        if len(xs)>=6: return y
BT=top(base)
X0,X1,Y0,Y1=16,33,45,56          # rifle and hands block in the base
hx=lambda p:'#%02x%02x%02x%02x'%p
changes=[]; os.makedirs('work/r4/sw-fixed',exist_ok=True)
for f in range(8):
    im=Image.open(SRC%f).convert('RGBA'); out=im.copy()
    t=top(im); dy=t-BT
    for y in range(t):                       # spike above the helmet
        for x in range(80):
            if im.getpixel((x,y))[3]: out.putpixel((x,y),(0,0,0,0))
    for x in range(80):                      # helmet top row = base top row
        out.putpixel((x,t),base.getpixel((x,BT)))
    for y in range(Y0,Y1+1):                 # rifle block
        for x in range(X0,X1+1):
            out.putpixel((x,y+dy),base.getpixel((x,y)))
    r=Y1+dy+1                                # old arm outline left under the block
    for x in range(X0,X1+1):
        if out.getpixel((x,r))[3] and not out.getpixel((x,r+1))[3]:
            out.putpixel((x,r),(0,0,0,0))
    px=[]
    for y in range(80):
        for x in range(80):
            a,b=im.getpixel((x,y)),out.getpixel((x,y))
            if a!=b and not (a[3]==0 and b[3]==0):
                px.append([x,y,hx(a),hx(b) if b[3] else '#00000000'])
    out.save('work/r4/sw-fixed/%02d.png'%(f+1))
    print(f+1,'dy',dy,'changed',len(px))
    changes.append({"operation":"patch_pixels","layer":"image","frames":[f+1],"pixels":px,
      "reason":"Frame %d: remove the spike above the helmet; restore the rifle and both hands from the south-west base (moved %d px with the body); erase the old arm outline below it."%(f+1,dy)})
json.dump(changes,open('work/r4/sw-changes.json','w'))
