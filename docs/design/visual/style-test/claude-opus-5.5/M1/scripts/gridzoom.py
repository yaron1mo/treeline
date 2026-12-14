"""Zoom a crop with a coordinate grid (for hand-made masks). usage: gridzoom.py img x0 y0 x1 y1 out"""
import sys
from PIL import Image, ImageDraw
f,x0,y0,x1,y1,out=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]
Z=14
im=Image.open(f).convert('RGBA').crop((x0,y0,x1,y1))
bg=Image.new('RGBA',im.size,(98,116,72,255)); bg.alpha_composite(im)
big=bg.resize((im.width*Z,im.height*Z),Image.NEAREST)
C=Image.new('RGB',(big.width+30,big.height+30),(255,255,255)); C.paste(big,(30,30))
d=ImageDraw.Draw(C)
for i in range(im.width+1):
    X=30+i*Z; d.line([(X,30),(X,C.height)],fill=(0,0,0) if (x0+i)%5==0 else (150,150,150),width=1)
    if i<im.width and (x0+i)%2==0: d.text((X+2,2 if (x0+i)%4==0 else 14),str(x0+i),fill=(200,0,0))
for j in range(im.height+1):
    Y=30+j*Z; d.line([(30,Y),(C.width,Y)],fill=(0,0,0) if (y0+j)%5==0 else (150,150,150),width=1)
    if j<im.height: d.text((2,Y+2),str(y0+j),fill=(200,0,0))
C.save(out)
