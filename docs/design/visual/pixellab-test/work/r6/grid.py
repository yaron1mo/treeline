import sys
from PIL import Image, ImageDraw
f,x0,y0,x1,y1,out=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]
S=24
im=Image.open(f).convert('RGBA').crop((x0,y0,x1,y1))
bg=Image.new('RGBA',im.size,(107,122,74,255)); bg.alpha_composite(im)
big=bg.resize((im.width*S,im.height*S),Image.NEAREST)
c=Image.new('RGBA',(big.width+30,big.height+20),(255,255,255,255)); c.paste(big,(30,20))
d=ImageDraw.Draw(c)
for i in range(im.width+1):
    d.line([(30+i*S,20),(30+i*S,c.height)],fill=(0,0,0,60) if (x0+i)%5 else (255,0,0,200))
    if (x0+i)%5==0 and i<im.width: d.text((30+i*S+2,4),str(x0+i),fill=(0,0,0,255))
for j in range(im.height+1):
    d.line([(30,20+j*S),(c.width,20+j*S)],fill=(0,0,0,60) if (y0+j)%5 else (255,0,0,200))
    if (y0+j)%5==0 and j<im.height: d.text((2,20+j*S+6),str(y0+j),fill=(0,0,0,255))
c.save(out)
