"""GIFs of the death: 4x, and phone size (body 50 px -> about 0.65 cm; on a ~96 dpi PC screen that is ~25 px, so 0.5x).
Frame time 67 ms (15 fps); first frame held 400 ms, corpse held 1200 ms before the loop."""
import glob
from PIL import Image
BG=(98,116,72,255)
fs=sorted(glob.glob('death/frames/*.png'))
def make(scale,out,resample):
    ims=[]
    for f in fs:
        im=Image.open(f).convert('RGBA'); c=Image.new('RGBA',im.size,BG); c.alpha_composite(im)
        w=max(1,round(80*scale)); ims.append(c.resize((w,w),resample).convert('P',palette=Image.ADAPTIVE,colors=255))
    d=[400]+[67]*(len(ims)-2)+[1200]
    ims[0].save(out,save_all=True,append_images=ims[1:],duration=d,loop=0,disposal=1)
make(4,'death/diagonal-headshot-4x.gif',Image.NEAREST)
make(0.5,'death/diagonal-headshot-phone.gif',Image.LANCZOS)
make(1,'death/diagonal-headshot-1x.gif',Image.NEAREST)
print(len(fs))
