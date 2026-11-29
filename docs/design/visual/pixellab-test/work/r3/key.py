import sys
from PIL import Image
src='A-clean/straight-walk-01.png'
im=Image.open(src).convert('RGBA'); W,H=im.size
px=im.load()
K=(0,0,0,255); D0=(0x26,0x20,0x17,255); D1=(0x38,0x31,0x25,255); D2=(0x44,0x41,0x32,255); G=(0x52,0x52,0x3f,255)
C5=(0x6b,0x53,0x43,255); C3=(0x78,0x65,0x4a,255); C4=(0x97,0x7b,0x62,255); C8=D1
SK=(0xac,0x7a,0x5d,255); SKd=(0x96,0x5e,0x4b,255); SKl=(0xcf,0xb6,0xa5,255)
T=(0,0,0,0)
# 1. head lean: shift rows 17..46 one px to viewer-left
src_im=im.copy(); sp=src_im.load()
for y in range(17,47):
  for x in range(W):
    px[x,y]=sp[x+1,y] if x+1<W else T
# 2. remove hanging viewer-left forearm (rows 55..61) and outer stub
for y in range(55,62):
  for x in range(24,31):
    px[x,y]=T
# close torso edge on left at rows 55-57 for x=30/31 -> dark outline
for y in range(55,58):
  if px[31,y][3]: px[30,y]=K
# trim viewer-right outer forearm part rows 52-54 x 51-54 -> outline
for y in range(52,56):
  for x in range(50,56): 
    if px[x,y][3]: px[x,y]=T
for y in range(51,55):
  px[49,y]=K if px[49,y][3] else px[49,y]
def put(pts,c):
  for x,y in pts: px[x,y]=c
# 3. left forearm (pig's left, viewer-right) from right shoulder across chest to handguard
sleeve=[(47,51),(46,51),(45,52),(44,52),(43,53),(42,53),(41,54),(40,54),(39,55),(38,55)]
for x,y in sleeve:
  px[x,y-1]=K; px[x,y]=C4; px[x,y+1]=C5; px[x,y+2]=K
for x,y in [(46,51),(43,53),(40,54)]: px[x,y]=C4
# 4. rifle: stock at viewer-left shoulder, toward viewer and a little down
# outline box first then fill
body=[]
# stock (wide) rows 46-49, x 27-30
for y in range(46,50):
  for x in range(27,31): body.append((x,y))
# receiver rows 50-54 x 29-32
for y in range(50,55):
  for x in range(29,33): body.append((x,y))
# barrel/handguard rows 55-58 x 31-33
for y in range(55,59):
  for x in range(31,34): body.append((x,y))
bs=set(body)
for x,y in body:
  for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
    q=(x+dx,y+dy)
    if q not in bs: px[q]=K
for x,y in body: px[x,y]=D1
# highlights: top edge line (light from top-left)
LG=(0x82,0x76,0x66,255); SP=(0xaa,0xa4,0x8c,255)
put([(27,46),(28,46),(29,46),(30,46),(27,47),(27,48),(29,50),(29,51),(29,52),(30,53),(31,55),(31,56),(31,57)],LG)
put([(28,46),(29,50),(31,55)],SP)
put([(30,49),(32,50),(32,54),(33,57)],D0)
# muzzle: dark hole with grey rim at end
put([(32,58),(33,58)],K); put([(31,58)],LG); put([(34,58)],D2); put([(31,59),(32,59),(33,59)],K)
# 5. hands
# right hand (viewer-left) on the grip near stock
put([(28,51),(28,52)],SK); put([(29,52),(29,53)],SKd); put([(27,51),(27,52),(28,53),(28,50)],K)
# left hand (viewer-right) under the handguard
put([(34,56),(35,56),(34,57)],SK); put([(35,57),(36,56)],SKd); put([(34,58),(35,58),(36,57),(37,56)],K)
put([(37,55)],C5)
im.save(sys.argv[1])
