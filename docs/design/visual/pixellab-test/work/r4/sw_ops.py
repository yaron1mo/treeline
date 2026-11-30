# Round 4: the workbench operations for the south-west walk fix (input: 9-frame join,
# frame 1 = south-west base rotation, frames 2-9 = walk). Same result as fix_sw.py.
import json
from PIL import Image
SRC='work/r4/zip/Idle/animations/ready-walk/south-west/frame_%03d.png'
base=Image.open('work/r4/base/south-west.png').convert('RGBA')
def top(im):
    for y in range(80):
        if sum(1 for x in range(80) if im.getpixel((x,y))[3])>=6: return y
BT=top(base); X0,X1,Y0,Y1=16,33,45,56
hx=lambda p:'#%02x%02x%02x%02x'%p
ops=[]
for f in range(8):
    im=Image.open(SRC%f).convert('RGBA'); t=top(im); dy=t-BT; F=f+2
    spike=[[x,y,hx(im.getpixel((x,y))),'#00000000'] for y in range(t) for x in range(80) if im.getpixel((x,y))[3]]
    r=Y1+dy+1
    # after the copy, the cleanup test needs the copied block; compute on a local copy
    out=im.copy()
    for y in range(Y0,Y1+1):
        for x in range(X0,X1+1): out.putpixel((x,y+dy),base.getpixel((x,y)))
    under=[[x,r,hx(im.getpixel((x,r))),'#00000000'] for x in range(X0,X1+1) if out.getpixel((x,r))[3] and not out.getpixel((x,r+1))[3]]
    if spike: ops.append({"operation":"patch_pixels","layer":"image","frames":[F],"pixels":spike,"reason":"Spike above the helmet (not in the base)."})
    ops.append({"operation":"copy_region","layer":"image","frames":[F],"source_layer":"image","source_frame":1,"region":[0,BT,79,BT],"at":[0,t],"reason":"Helmet top row as in the base."})
    ops.append({"operation":"copy_region","layer":"image","frames":[F],"source_layer":"image","source_frame":1,"region":[X0,Y0,X1,Y1],"at":[X0,Y0+dy],"reason":"Rifle and both hands from the base, moved %d px with the body bob."%dy})
    if under: ops.append({"operation":"patch_pixels","layer":"image","frames":[F],"pixels":under,"reason":"Old arm outline left below the copied block."})
s=json.dumps(ops,separators=(',',':')); open('work/r4/sw-ops.json','w').write(s); print(len(s)); print(s)
