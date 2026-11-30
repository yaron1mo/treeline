"""Round 6 south-west key frame. Base: A-clean/diagonal-walk-01.png (3/4 front-left view).
Removes the old low rifle and both walk arms, draws the ready pose: rifle stock at the right
shoulder, rifle points forward-left and a little down, right hand on the grip, left arm bent
with the hand under the handguard. Writes work/r6/sw-key.png."""
import numpy as np
from PIL import Image
G=(0,0,0,255)
def c(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))+(255,)
CAMO_D, CAMO, CAMO_L, CAMO_LL = c('#383125'), c('#6b5343'), c('#977b62'), c('#a58e78')
DARK = c('#262017')
SK, SK_D = c('#e78f8b'), c('#cb877c')
GL, GM = c('#a2a8ad'), c('#6d737a')
T = (0,0,0,0)

a = np.array(Image.open('A-clean/diagonal-walk-01.png').convert('RGBA'))
H, W = a.shape[:2]
def put(x,y,col): a[y,x]=col
def get(x,y): return tuple(a[y,x])

# 1. erase the old right arm + low rifle (screen left of the torso)
for y in range(45, 58):
    for x in range(14, 32): put(x,y,T)
# torso left edge, rows 46-51 (was under the old arm): camo with outline at x 32
for y in range(46, 52):
    put(32,y,G)
    for x in (33,34):
        if get(x,y)[3]==0 or get(x,y)[:3]==(0,0,0): put(x,y,CAMO_D)
# 2. erase the lower part of the old left (near) arm, screen right, rows 51-56
for y in range(51, 57):
    for x in range(44, 53): put(x,y,T)
for y in range(51, 57):
    for x in range(40, 47): 
        if get(x,y)[3]==0: put(x,y,CAMO_D if (x+y)%3 else CAMO)
    put(47,y,G)
for y in range(51,57):
    for x in range(48,53): put(x,y,T)

def outline_part(pix, over_body=True):
    s=set(pix)
    for (x,y) in list(s):
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            q=(x+dx,y+dy)
            if q in s: continue
            put(*q,G)
# 3. left (near) arm, drawn by hand: shoulder (43-47, 45), elbow (40-45, 51-53),
#    forearm rows 52-53 to the support hand at x 27-29
P={'G':G,'D':CAMO_D,'C':c('#444132'),'V':CAMO,'F':CAMO_L,'Q':CAMO_LL,'X':c('#78654a'),'Y':c('#5b443a'),'M':c('#8a6d4c'),'.':T}
for y in range(45,58):
    for x in range(47,53):
        if not (y>=57 and x<=48): put(x,y,T)
ARM=[(45,40,"DDCGQFFMG"),(46,40,"DDGFQFVVG"),(47,40,"DGFQFVVG."),(48,40,"DGFQVVG.."),
     (49,40,"GFQFVVG.."),(50,40,"GFFVVYG.."),(51,30,"GGGGGGGGGGGFFVVYG.."),
     (52,30,"FFQFFFFFQFFFVVYDG.."),(53,30,"VVXVVVXVVVVVVYDDG.."),(54,30,"GGGGGGGGGGGGGGDDG.."),
     (55,40,"DCVDDDG.."),(56,44,"DDG..")]
for y,x0,row in ARM:
    for i,ch in enumerate(row): put(x0+i,y,P[ch])

# 4. rifle: stock butt (37,47) to muzzle (19,53)
def yc(x): return int(47 + (37-x)*0.34 + 0.5)
rif={}
for x in range(21, 38):
    y=yc(x)
    if x>=26: rif[(x,y)]=GL; rif[(x,y+1)]=GM
    else: rif[(x,y)]=GM
# magazine under the receiver
for (x,y) in ((31,yc(31)+2),(30,yc(30)+2),(30,yc(30)+3)): rif[(x,y)]=GM
outline_part(rif.keys())
for p,col in rif.items(): put(*p,col)
mx=20; put(mx,yc(mx),G)   # muzzle end (black)

# 5. hands
grip=[(34,yc(34)+2),(35,yc(35)+2),(34,yc(34)+3)]
sup=[(27,yc(27)+1),(28,yc(28)+1),(27,yc(27)+2),(28,yc(28)+2),(29,yc(29)+2)]
for hp in (grip,sup):
    s=set(hp)
    for (x,y) in hp:
        for dx,dy in ((1,0),(-1,0),(0,1)):
            q=(x+dx,y+dy)
            if q not in s and get(*q) not in (GL,GM): put(*q,G)
    for i,p in enumerate(hp): put(*p, SK if i%2==0 else SK_D)
Image.fromarray(a).save('work/r6/sw-key.png')
print('muzzle', mx, yc(mx))
