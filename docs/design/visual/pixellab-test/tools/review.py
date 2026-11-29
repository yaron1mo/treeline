import sys, glob, os
from PIL import Image, ImageDraw
root, out, scale = sys.argv[1], sys.argv[2], int(sys.argv[3])
rows=[]
for d in ['south','south-west']:
    for a in ['walk','shoot']:
        fs=sorted(glob.glob(f'{root}/Idle/animations/{a}/{d}/frame_*.png'))
        ims=[Image.open(f).convert('RGBA') for f in fs]
        print(d,a,[ (im.getbbox()[2]-im.getbbox()[0], im.getbbox()[3]-im.getbbox()[1]) for im in ims])
        rows.append(ims)
W=max(im.width for r in rows for im in r); H=max(im.height for r in rows for im in r)
s=Image.new('RGBA',(W*8,H*4),(107,122,74,255))
dr=ImageDraw.Draw(s)
for y,r in enumerate(rows):
    for x,im in enumerate(r): s.alpha_composite(im,(x*W,y*H)); dr.rectangle([x*W,y*H,x*W+W-1,y*H+H-1],outline=(80,90,55,255))
s.resize((s.width*scale,s.height*scale),Image.NEAREST).save(out)
