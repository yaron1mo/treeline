from PIL import Image, ImageDraw
D='docs/design/visual/candidates/issue-106/'
BG=(0x6b,0x7a,0x4a,255); G=16
def sheet(files, out, labels=None):
    n=len(files); W=n*80*4+(n+1)*G
    top=20 if labels else 0
    H=top+G+80+G+320+G
    s=Image.new('RGBA',(W,H),BG); d=ImageDraw.Draw(s)
    for k,f in enumerate(files):
        im=Image.open(f).convert('RGBA'); x=G+k*(320+G)
        if labels: d.text((x,4),labels[k],fill=(255,255,255,255))
        s.alpha_composite(im,(x,top+G))                                   # 1x row
        s.alpha_composite(im.resize((320,320),Image.NEAREST),(x,top+G+80+G))  # 4x row
    s.save(out)
REC='docs/design/visual/approved/recruit/final/straight-ready-01.png'
sheet([REC,D+'straight-ready-01.png'],D+'compare.png')
sheet([REC,D+'guide.png']+[D+'variant-%d-attempt-1-reduced.png'%i for i in (1,2,3)],D+'compare-variants-attempt-1.png',
      ['start (recruit)','guide','v1 seed 10601','v2 seed 10602 (chosen)','v3 seed 10603'])
sheet([REC,D+'guide.png']+[D+'variant-%d-attempt-1-raw.png'%i for i in (1,2,3)],D+'compare-variants-attempt-1-raw.png',
      ['start (recruit)','guide','v1 raw','v2 raw','v3 raw'])
