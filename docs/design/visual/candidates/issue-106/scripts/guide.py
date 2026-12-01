# Rough guide sketch: flat colour blocks on a copy of the approved recruit frame.
from PIL import Image
SRC='docs/design/visual/approved/recruit/final/straight-ready-01.png'
OUT='docs/design/visual/candidates/issue-106/'
src=Image.open(SRC).convert('RGBA')
g=src.copy(); _P=g.load()
class _W:
    def __setitem__(self,k,v):
        if not protected(*k): _P[k]=v
    def __getitem__(self,k): return _P[k]
P=_W()
T=(0,0,0,0)
def h(c): return tuple(int(c[i:i+2],16) for i in (1,3,5))+(255,)
OL=h('#262017'); OLV=h('#52523f'); OLV_D=h('#444132'); OLV_L=h('#827666')
PEAK=h('#262017'); BADGE=h('#b79239'); SKIN=h('#cb877c'); SKIN_D=h('#ad594a')
BELT=h('#6b5343'); BUCK=h('#b79239'); RADIO=h('#383125'); ANT=h('#000000'); TUSK=h('#ddc9b9')
PANTS=h('#846043')
M=Image.new('L',(80,80),0); MP=M.load()
def box(x0,y0,x1,y1,c,mask=True):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            if c is not None: P[x,y]=c
            if mask: MP[x,y]=255
def m(x0,y0,x1,y1):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1): MP[x,y]=255
# --- protected zones (black in mask)
def protected(x,y):
    a=src.getpixel((x,y))
    pinkish = a[3] and a[0]>a[1]+40 and a[0]>120
    if 22<=x<=29 and 34<=y<=46 and a[3]: return True   # left ear (its own pixels)
    if 49<=x<=58 and 34<=y<=46 and a[3]: return True   # right ear (its own pixels)
    if 34<=x<=47 and y==45: return True           # eyes
    if 35<=x<=45 and 46<=y<=51: return True       # snout
    if y>=64: return True                         # legs and boots
    return False
# --- mask: old shapes (helmet, vest, rifle, arms) + new shapes, 2 px margin where clear
for y in range(18,64):
    for x in range(20,61):
        if protected(x,y): continue
        if y<20: continue                          # cap top stays at helmet top row
        opaque = src.getpixel((x,y))[3]>0
        near = any(src.getpixel((xx,yy))[3]>0 for xx in range(x-2,x+3) for yy in range(max(20,y-2),min(64,y+3)))
        if opaque or near: MP[x,y]=255
# extra room for the broad crown
m(23,24,56,33)
# --- clear old art inside the mask (except protected) to transparent first
for y in range(20,64):
    for x in range(80):
        if MP[x,y]: P[x,y]=T
# --- cap: broad crown (rows 20-37), band (38-41), dark peak (42-44)
rows={20:(34,45),21:(31,48),22:(29,50),23:(27,52),24:(26,53),25:(25,54),26:(24,55),27:(24,55),28:(24,55),
      29:(24,55),30:(25,54),31:(25,54),32:(26,53),33:(27,52),34:(30,49),35:(30,48),36:(30,48),37:(30,48)}
for y,(a,b) in rows.items():
    for x in range(a,b+1): P[x,y]=OLV
    P[a,y]=OL; P[b,y]=OL
for x in range(34,46): P[x,20]=OL
for y in range(21,27):
    for x in range(rows[y][0]+2, rows[y][0]+8): P[x,y]=OLV_L   # top-left light
for y in range(32,38):
    for x in range(rows[y][0]+1,rows[y][1]): P[x,y]=OLV_D       # crown underside
# head skin under the crown, beside the band and peak
for y in range(38,45):
    for x in range(30,50): P[x,y]=SKIN_D
for y in range(38,42):
    for x in range(33,48): P[x,y]=OLV_D
    P[33,y]=OL; P[47,y]=OL
for y in range(42,45):
    for x in range(33,48): P[x,y]=PEAK
# diamond badge
for (x,y) in [(39,36),(40,36),(38,37),(39,37),(40,37),(41,37),(39,38),(40,38)]: P[x,y]=BADGE
# --- jacket torso (wider), rows 46-60
for y in range(46,61):
    a,b=(27,52) if y<57 else (29,50)
    for x in range(a,b+1):
        if not protected(x,y): P[x,y]=OLV
    P[a,y]=OL; P[b,y]=OL
for y in range(52,57):
    for x in range(40,51): P[x,y]=OLV_D                          # shade, light from top-left
for x in range(29,51): P[x,61]=OL
# belt
for y in (57,58):
    for x in range(29,51): P[x,y]=BELT
for (x,y) in [(39,57),(40,57),(39,58),(40,58)]: P[x,y]=BUCK
# pants between jacket and legs
for y in (62,63):
    for x in range(31,48): P[x,y]=PANTS
    P[30,y]=OL; P[48,y]=OL
# --- tusks (light blocks beside the lower snout, outside the snout)
for (x,y) in [(34,49),(34,50),(46,49),(46,50)]: P[x,y]=TUSK
# --- screen-left arm: shoulder -> elbow close to body -> forearm up -> hand beside snout
for y in range(47,56):
    for x in range(24,29): P[x,y]=OLV
    P[23,y]=OL
for x in range(24,29): P[x,56]=OL
for y in range(49,56):   # forearm diagonal up toward the snout
    xs=28+(55-y)//2
    P[xs-1,y]=OL
    for x in range(xs,xs+3): P[x,y]=OLV_D
    P[xs+3,y]=OL
# hand
for y in range(46,50):
    for x in range(29,34): P[x,y]=SKIN
# radio body + antenna
GREY=h('#625f5f')
for y in range(42,48):
    for x in range(30,34): P[x,y]=GREY if 31<=x<=32 else ANT
for x in range(30,34): P[x,42]=ANT
for y in range(38,42): P[31,y]=ANT
# --- screen-right arm: hangs beside the jacket, empty hand below the cuff
for y in range(47,59):
    for x in range(53,57): P[x,y]=OLV
    P[57,y]=OL
for x in range(53,57): P[x,59]=OLV_D                            # cuff
for y in range(60,63):
    for x in range(53,57): P[x,y]=SKIN
for x in range(53,57): P[x,63]=OL
for y in range(80):
    for x in range(80):
        if g.getpixel((x,y))!=src.getpixel((x,y)):
            assert not protected(x,y),(x,y)
            MP[x,y]=255
g.save(OUT+'guide.png'); M.convert('RGB').save(OUT+'mask.png')
print('mask px', sum(1 for y in range(80) for x in range(80) if MP[x,y]))
