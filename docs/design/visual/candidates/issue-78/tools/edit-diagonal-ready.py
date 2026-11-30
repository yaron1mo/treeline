# Pixel edit for issue 78, attempt 2. Run from the repo root: python3 <this file> out.png
# Letters = colours of palette-a-clean.png in order (a = first colour). '.' = transparent.
from PIL import Image
import sys
R='docs/design/visual/approved/'
pal=Image.open(R+'palette-a-clean.png').convert('RGB')
cols=[]
for x in range(pal.width):
    c=pal.getpixel((x,pal.height//2))
    if c not in cols: cols.append(c)
L={(chr(97+i) if i<26 else chr(65+i-26)):c for i,c in enumerate(cols)}
im=Image.open(R+'recruit/a-clean/diagonal-walk-01.png').convert('RGBA')
px=im.load()
# 1. remove the old rifle (all pixels left of the body edge)
for y in range(45,58):
    for x in range(0,32): px[x,y]=(0,0,0,0)
P={}
def put(y,x0,s):
    for i,ch in enumerate(s):
        if ch!='_': P[(x0+i,y)]=ch
# 2. rifle: stock at the right shoulder with a grey butt plate (x 33), muzzle at x 13
put(44,28,"aaaa")
put(45,22,"aaaaaa"); put(45,28,"ttttt"); put(45,33,"ha")
put(46,18,"aaaaa"); put(46,23,"mmmmm"); put(46,28,"ppppl"); put(46,33,"ha")
put(47,13,"aaaaaa"); put(47,19,"nnnn"); put(47,23,"ccc"); put(47,26,"a"); put(47,30,"aaa"); put(47,33,"ha")
put(48,13,"a"); put(48,14,"hhhhh"); put(48,19,"eeee"); put(48,23,"aaaa")
put(49,13,"aaaaaa")
# 3. right hand on the grip (outline left and below), right sleeve into the body
put(47,27,"DDx"); put(48,27,"Dxu"); put(49,26,"a"); put(49,27,"xuu")
put(48,30,"qoko"); put(49,30,"jkjg"); put(50,30,"bbbbb")
# 4. left hand under the handguard
put(49,18,"a"); put(49,19,"DDxx")
put(50,18,"a"); put(50,19,"xxuu")
put(51,18,"aaaaa")
# 5. left forearm: from the wrist, down to the right across the vest, to the elbow
put(49,23,"aaa"); put(50,23,"qtq"); put(51,23,"jkj"); put(52,22,"aaaa")
put(50,26,"aaaa"); put(51,26,"qtqoqt"); put(52,26,"jgjkjg"); put(53,26,"aaaaaa")
put(51,32,"aaaaaa"); put(52,32,"qtqoqt"); put(53,32,"jgjjkj"); put(54,32,"aaaaaa")
put(52,38,"aaaaa"); put(53,38,"tqoqt"); put(54,38,"jgjkg"); put(55,38,"aaaaa")
# 6. upper arm down from the shoulder sleeve, elbow bend at rows 53-55
put(49,42,"a"); put(49,43,"qtqo")
put(50,42,"a"); put(50,43,"qoto")
put(51,42,"a"); put(51,43,"oqok")
put(52,43,"qoko")
put(53,43,"ojko")
put(54,43,"gjkj")
put(55,43,"cgjg")
put(56,42,"aaaaa")
# 7. remove the old hanging forearm; outline at the vest edge
for y in range(49,57): P[(47,y)]='a'
for y in range(50,58):
    for x in (48,49,50): P[(x,y)]='.'
P[(47,57)]='a'
# body outline at x 31 where nothing new covers it
for y in range(45,58):
    if (31,y) not in P and px[32,y][3] and y<52: P[(31,y)]='a'
for (x,y),ch in P.items():
    px[x,y]=(0,0,0,0) if ch=='.' else L[ch]+(255,)
im.save(sys.argv[1] if len(sys.argv)>1 else 'out.png')
