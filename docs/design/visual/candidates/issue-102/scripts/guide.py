from PIL import Image, ImageDraw
import sys
src=Image.open(sys.argv[1]).convert('RGBA'); out=sys.argv[2]
W=H=80
def protected(x,y):
    r,g,b,a=src.getpixel((x,y))
    if a<128: return False
    if y<=46: return True                      # helmet, ears, eyes
    if 44<=y<=51 and 35<=x<=46 and r>g+30: return True   # pink snout
    if y>=64 and 31<=x<=48: return True         # boots / soles
    return False
prot=Image.new('L',(W,H),0)
for y in range(H):
    for x in range(W):
        if protected(x,y): prot.putpixel((x,y),255)
# snout: also outline pixels touching snout pink
g=src.copy(); d=ImageDraw.Draw(g)
# remove old torso/rifle (rows 47..63 not protected)
for y in range(47,64):
    for x in range(W):
        if not prot.getpixel((x,y)): g.putpixel((x,y),(0,0,0,0))
OLIVE=(82,82,63,255); METAL=(98,95,95,255); BROWN=(107,83,67,255)
SLEEVE=(138,109,76,255); PINK=(203,135,124,255); LEG=(91,68,58,255)
# legs between belly and boots
d.rectangle([32,58,38,64],fill=LEG); d.rectangle([41,58,47,64],fill=LEG)
# belly: ellipse widest just above hips (row ~58), x 18..61 (44 px)
d.ellipse([18,45,61,61],fill=OLIVE)
# groin plate below belt
d.rectangle([35,58,45,62],fill=BROWN)
# arms: upper arm, elbow bend, forearm, hand outside hips
d.rectangle([15,51,20,56],fill=SLEEVE); d.rectangle([13,56,18,60],fill=SLEEVE)
d.rectangle([59,51,64,56],fill=SLEEVE); d.rectangle([61,56,66,60],fill=SLEEVE)
d.rectangle([12,60,16,63],fill=PINK); d.rectangle([63,60,67,63],fill=PINK)
# shoulder plates (end above elbow at row 56)
d.rectangle([14,46,23,52],fill=METAL); d.rectangle([56,46,65,52],fill=METAL)
# restore protected head and boots on top
for y in range(H):
    for x in range(W):
        if prot.getpixel((x,y)): g.putpixel((x,y),src.getpixel((x,y)))
g.save(out+'/guide.png')
# mask: changed area = old opaque non-protected + new guide area, dilated 2, minus protected
chg=Image.new('L',(W,H),0)
for y in range(H):
    for x in range(W):
        a0=src.getpixel((x,y))[3]; a1=g.getpixel((x,y))[3]
        if (a0>=128 or a1>=128) and not prot.getpixel((x,y)): chg.putpixel((x,y),255)
m=Image.new('L',(W,H),0)
for y in range(H):
    for x in range(W):
        if any(chg.getpixel((x+dx,y+dy)) for dx in range(-2,3) for dy in range(-2,3) if 0<=x+dx<W and 0<=y+dy<H) and not prot.getpixel((x,y)):
            m.putpixel((x,y),255)
m.convert('RGB').save(out+'/mask.png')
prot.save(out+'/protect.png')
