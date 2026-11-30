# Pixel edit for issue 78. Run from the repo root: python3 <this file> out.png
from PIL import Image
import sys
R='docs/design/visual/approved/'
pal=Image.open(R+'palette-a-clean.png').convert('RGB')
cols=[]
for x in range(256):
    c=pal.getpixel((x,4))
    if c not in cols: cols.append(c)
L={(chr(97+i) if i<26 else chr(65+i-26)):c for i,c in enumerate(cols)}
im=Image.open(R+'recruit/a-clean/diagonal-walk-01.png').convert('RGBA')
px=im.load()
for y in range(46,57):
    for x in range(0,32): px[x,y]=(0,0,0,0)
P={}
def run(y,x0,s):
    for i,ch in enumerate(s): P[(x0+i,y)]=ch
# outline above stock / receiver / handguard / barrel
run(43,28,"aaaa")
run(44,24,"aaaa"); run(44,28,"pppi")
run(45,21,"aaa"); run(45,24,"mmmm"); run(45,28,"llli")
run(46,17,"aaaa"); run(46,21,"nnn"); run(46,24,"ccc"); run(46,27,"xx"); run(46,29,"koj")
run(47,16,"a"); run(47,17,"hhhh"); run(47,21,"eee"); run(47,24,"aa"); run(47,26,"a"); run(47,27,"up"); run(47,29,"jkj")
run(48,16,"aaaaa"); run(48,21,"xxp"); run(48,24,"aaaaaaaa")
run(49,20,"a"); run(49,21,"up"); run(49,23,"okkok"); run(49,28,"aaaa")
run(50,21,"aa"); run(50,23,"jgjkj"); run(50,28,"okqkoko")
run(51,22,"aaaaaa"); run(51,28,"jgjjgj")
run(52,28,"aaaa")
for (x,y),ch in P.items():
    px[x,y]=(0,0,0,0) if ch=='.' else L[ch]+(255,)
im.save(sys.argv[1] if len(sys.argv)>1 else 'out.png')
