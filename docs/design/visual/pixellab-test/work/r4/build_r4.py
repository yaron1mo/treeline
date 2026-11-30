# Round 4 outputs: south frames from the PixelLab ZIP, GIFs (3x, 8 fps, bg #6b7a4a), compare4.png (4x).
# The south-west frames come from the workbench edits (work/r4/sw-workbench-frames.png: fix_sw.py / sw-ops.json, then the blue eye map).
# Run from docs/design/visual/pixellab-test/.
from PIL import Image, ImageDraw
BG=(0x6b,0x7a,0x4a,255)
for i in range(8):
    Image.open('work/r4/zip/Idle/animations/ready-walk/south/frame_%03d.png'%i).convert('RGBA').save('ready/south-walk-%02d.png'%(i+1))
def flat(im,s):
    b=Image.new('RGBA',im.size,BG); b.alpha_composite(im); return b.convert('RGB').resize((im.width*s,im.height*s),Image.NEAREST)
rows={}
for v in ['south','south-west']:
    fs=[Image.open('ready/%s-walk-%02d.png'%(v,i)).convert('RGBA') for i in range(1,9)]
    rows[v]=fs
    for i,f in enumerate(fs): print(v,i+1,f.getbbox(),'h',f.getbbox()[3]-f.getbbox()[1],'w',f.getbbox()[2]-f.getbbox()[0])
    g=[flat(f,3) for f in fs]
    g[0].save('ready/%s-walk.gif'%v,save_all=True,append_images=g[1:],duration=125,loop=0,disposal=1)
ac=lambda v:[Image.open('A-clean/%s-walk-%02d.png'%(v,i)).convert('RGBA') for i in range(1,9)]
R=[('A-clean straight walk',ac('straight')),('ready south walk',rows['south']),
   ('A-clean diagonal walk',ac('diagonal')),('ready south-west walk',rows['south-west'])]
S=4; cw=80*S; pad=8; lab=20
W=Image.new('RGB',(pad+8*(cw+pad),pad+len(R)*(cw+lab+pad)),(40,40,40)); d=ImageDraw.Draw(W)
for r,(name,fs) in enumerate(R):
    y=pad+r*(cw+lab+pad); d.text((pad,y+4),name,fill=(230,230,230))
    for i,f in enumerate(fs): W.paste(flat(f,S),(pad+i*(cw+pad),y+lab))
W.save('compare4.png'); print(W.size)
