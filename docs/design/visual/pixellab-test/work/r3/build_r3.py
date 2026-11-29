# Round 3 outputs: GIF (3x, 8 fps, bg #6b7a4a) and compare3.png (4x).
from PIL import Image, ImageDraw
BG=(0x6b,0x7a,0x4a,255)
fs=[Image.open(f'shoot/straight-shoot-{i:02d}.png').convert('RGBA') for i in range(1,5)]
def flat(im,s):
  b=Image.new('RGBA',im.size,BG); b.alpha_composite(im); return b.convert('RGB').resize((im.width*s,im.height*s),Image.NEAREST)
g=[flat(f,3) for f in fs]
g[0].save('shoot/straight-shoot.gif',save_all=True,append_images=g[1:],duration=125,loop=0,disposal=1)
walk=Image.open('A-clean/straight-walk-01.png').convert('RGBA')
cells=[walk]+fs; labels=['A-clean walk 01','shoot 01 aim','shoot 02 recoil','shoot 03 recover','shoot 04 aim']
S=4; cw=80*S; W=Image.new('RGB',(cw*5+6*8,80*S+28),(40,40,40)); d=ImageDraw.Draw(W)
for i,(c,l) in enumerate(zip(cells,labels)):
  x=8+i*(cw+8); W.paste(flat(c,S),(x,22)); d.text((x+4,6),l,fill=(230,230,230))
W.save('compare3.png')
