import json, sys
from PIL import Image, ImageFilter, ImageChops
R='/home/runner/work/treeline/treeline/'
OUT=R+'docs/design/visual/candidates/issue-159/'
ready=Image.open(R+'docs/design/visual/approved/recruit/final/straight-ready-01.png').convert('RGBA')
walk=Image.open(R+'docs/design/visual/approved/recruit/a-clean/straight-walk-01.png').convert('RGBA')
C={'#':'#262017','u':'#78654A','U':'#8A6D4C','d':'#5B443A','D':'#4E352C','p':'#F58985','P':'#CB877C','q':'#AB584A',
   'g':'#78816F','G':'#555E50','b':'#D6D1A2','B':'#AAA48C','m':'#625F5F','M':'#827666','k':'#383125','h':'#5F5A42','H':'#444132'}
def rgb(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))+(255,)
def sketch(rows):
    w=max(len(r) for r in rows); im=Image.new('RGBA',(w,len(rows)),(0,0,0,0))
    for y,r in enumerate(rows):
        for x,ch in enumerate(r):
            if ch!='.': im.putpixel((x,y),rgb(C[ch]))
    return im
def reddish(p): return p[3] and p[0]>p[1]+30 and p[0]>90
NAMES=['helmet','head','destroyed-head','neck-stump','upper-body-with-rifle','lower-body','arm-left','arm-right','leg','rifle']+\
 ['chunk-%02d'%i for i in range(1,9)]+['goo-splat-%02d'%i for i in range(1,4)]+['rib-cage','leg-bone']+['wound-%02d'%i for i in range(1,4)]
parts={}   # name -> (image, changed-mask image (L), source offset in 80x80 frame or None)
# ---- helmet: approved dome, ears replaced by flat helmet blocks
src=ready.crop((22,19,59,46)).copy(); ch=Image.new('L',src.size,0)
for y in range(src.height):
    for x in range(src.width):
        X,Y=x+22,y+19; p=src.getpixel((x,y))
        if Y>=34:
            ch.putpixel((x,y),255)
            if X<25 or X>55 or Y>44: src.putpixel((x,y),(0,0,0,0))
            elif X in (25,55) or Y==44: src.putpixel((x,y),rgb(C['#']))
            elif Y==43: src.putpixel((x,y),rgb(C['H']))
            elif reddish(p) or (p[3] and sum(p[:3])<90): src.putpixel((x,y),rgb(C['h'] if 28<X<52 else C['H']))
            elif not p[3]: src.putpixel((x,y),rgb(C['H']))
parts['helmet']=(src,ch,None)
# ---- head (whole head with helmet): approved rows 19-50, body/rifle below rim removed, torn neck under snout
src=ready.crop((22,20,59,53)).copy(); ch=Image.new('L',src.size,0)
for y in range(src.height):
    for x in range(src.width):
        X,Y=x+22,y+20; p=src.getpixel((x,y))
        if Y>=45:
            snout = 35<=X<=47 and Y<=50
            ear = (X<=29 or X>=50) and Y<=46
            if not (snout or ear):
                if p[3] or Y>=50: ch.putpixel((x,y),255)
                src.putpixel((x,y),(0,0,0,0))
neck=['#gGgggggGg#','.g#g.g#g.g.']
src.alpha_composite(sketch(neck),(37-22,51-20))
for y in range(49-20,src.height):
    for x in range(34-22,50-22): ch.putpixel((x,y),255)
parts['head']=(src,ch,(22,20))
# ---- upper body with rifle: approved rows 42-62, head removed, flat neck stump + shoulders
src=ready.crop((20,42,56,64)).copy(); ch=Image.new('L',src.size,0)
for y in range(src.height):
    for x in range(src.width):
        X,Y=x+20,y+42; p=src.getpixel((x,y))
        head = Y<=44 or (35<=X<=47 and Y<=51) or (reddish(p) and Y<=46 and (X<=29 or X>=50))
        if head:
            ch.putpixel((x,y),255); src.putpixel((x,y),(0,0,0,0))
        if Y>=62: ch.putpixel((x,y),255); src.putpixel((x,y),(0,0,0,0))
stump=['....#####....','..##gbbbg##..','.#uugGbGguu#.','#uuuugGguuuud','#uUuuu#uuuudd','#uUuuuuuuuudd','#uuuuuuuuuddd','#uuuuuuuuudd#']
src.alpha_composite(sketch(stump),(35-20,44-42))
sh=['.####.','#uUuu#','#uuuu#','#uuud#']
src.alpha_composite(sketch(sh),(23-20,44-42)); src.alpha_composite(sketch(sh),(48-20,44-42))
src.alpha_composite(sketch(['#g#gG#g#Gg#g#g#']),(29-20,62-42)); src.alpha_composite(sketch(['.g...g..g.g....']),(29-20,63-42))
for y in range(0,11):
    for x in range(1,35): ch.putpixel((x,y),255)
parts['upper-body-with-rifle']=(src,ch,(20,42))
# ---- lower body: approved rows 62-73, torn top with bone stubs
src=ready.crop((27,59,53,75)).copy(); ch=Image.new('L',src.size,0)
for y in range(src.height):
    for x in range(src.width):
        X,Y=x+27,y+59
        if Y<=63:
            ch.putpixel((x,y),255)
            if Y<=61: src.putpixel((x,y),(0,0,0,0))
top=['..#b#......#b#....','.#gbg#####gbg#.#..','#gGgGgGgGgGgGgGg#.','#uuuuuuuuuuuuuuud#']
src.alpha_composite(sketch(top),(30-27,60-59))
parts['lower-body']=(src,ch,(27,59))
S={}
S['destroyed-head']=['..###########..','.#gpppppppppg#.','#ggpPpPPpPppgg#','#gGpp#pp#ppGgg#','#gGGppppppGGgg#','.#gGG#####GGg#.','..#ggGGGGGgg#..','...##gbbbg##...','....#gbbg#.....','....g.#b#.g....','......#.#......']
S['neck-stump']=['........#####.........','.......#gbbbg#........','....###gGbBbGg###.....','..##uuu#gGGGg#uuu##...','.#uUuuuu#ggg#uuuudu#..','#uUUuuuuu###uuuuuddu#.','#uUuuuuuuuuuuuuuuddu#.','#g#g#g##gg##g#g#g#g#..','.g...g...g....g...g...']
arm=['...###...','..#gbg#..','.#gGgGu#.','.#uuUuu#.','#uuUuuu#.','#uuUuud#.','#uuuuud#.','#uuuudd#.','.#uuudd#.','.#####d#.','#pppp##..','#pPPpp#..','#ppPpq#..','.#####...']
S['arm-right']=arm; S['arm-left']=[r[::-1] for r in arm]
S['leg']=['..#.###.','.#gbg#g#','#gGbGgg#','#uUuuud#','#uUuuud#','#uUuuud#','#uuuuud#','#uuuudd#','.#uuudd#','.#uuudd#','.#DDDDD#','#DDDDDD#','#DkkkkD#','########']
S['rifle']=['....................#..','..##..############.##..','##MM##mMMMMMMMMMMm####.','#MmmmmmmmmmmmmmmmmmmmM#','#mmmm#kmmmmk#######.##.','.###.#kk#mm#...........','......#kk##m#..........','.......##..#m#.........','............##.........']
S['chunk-01']=['.##.###...','#gg#ggg##.','#gGggGgg#.','#gGGgggg#.','.#ggGgg#..','.#g#g#g#..','..g...g...']
S['chunk-02']=['.##....','#bb#...','#bbb#..','.#bbb#.','..#bbb#','...#bb#','....##.']
S['chunk-03']=['.#.##.#...','#u#uu#u##.','#uUuuuuud#','#uUUuuudd#','.#uuuuud#.','.#u#ug#d#.','..#..g.#..']
S['chunk-04']=['.######.','#pppppp#','#p#pp#p#','#pPppPp#','.#gggg#.','..g..g..']
S['chunk-05']=['..####.##...','.#gggg#gg#..','#gGgggggggg#','#gGGgggGggg#','#gGgggGGggg#','.#ggGggggg#.','.#g#gg#g#g#.','..g..g...g..']
S['chunk-06']=['.##..','#bb#.','#bbb#','.#b#.','..#..']
S['chunk-07']=['.#.###.#..','#u#uDu#u#.','#uuuDuuud#','#uUuuDuud#','.#uuuDud#.','.#g#ugD#..','..g..g....']
S['chunk-08']=['.##.##.','#gg#gg#','#gGggg#','.#gGg#.','..#g#..']
S['goo-splat-01']=['...GGGG.....','.GGggggGG..G','GgggGgggG...','.GGgggGG....','...GGG...G..']
S['goo-splat-02']=['..G...GGGG.......','.....GggggGG..GG.','..GGGggGgggGGGgG.','GGgggggggGgggggG.','.GGggGggggggGGG..','...GGGggggGG...G.','G.....GGGG.......']
S['goo-splat-03']=['....G......GG..........','.......GGGGggGG....G...','..GG.GGggggggggGG......','.GgGGgggGgggggggGGGG...','GGggggggggggGgggggggG..','.GGgggGgggggggggGGGG..G','...GGggggggGgggGG......','..G..GGGGggggGG....G...','.........GGGG..........']
S['rib-cage']=['.###.......','#bbb#####..','#bbbbbbbb#.','#bb######b#','#bb#....#b#','#bb#####b#.','#bbbbbbb#..','#bb#####b#.','#bb#...#b#.','#bb####b#..','#bbbbbb#...','#bb###b#...','#bb#.#b#...','#bbb##.....','.###.......']
S['leg-bone']=['.#..#.','#b##b#','#bbbb#','.#bb#.','.#bb#.','.#bb#.','.#bb#.','.#bb#.','.#bb#.','.#bb#.','.#bb#.','#bbbb#','#b##b#','.#..#.']
S['wound-01']=['..g..','.GkG.','gk#kg','.GkG.','..g..']
S['wound-02']=['.g..g.','.GGkG.','gk##kG','Gk##kg','.GkGG.','..g...']
S['wound-03']=['.g..g..','..GGkG.','gGk#kGg','.k###k.','gGk#kGG','.GkkGg.','..g..g.']
for n,rows in S.items():
    im=sketch(rows); parts[n]=(im,Image.new('L',im.size,255),None)
# ---- assemble the 256x256 guide
guide=Image.new('RGBA',(256,256),(0,0,0,0)); mask=Image.new('L',(256,256),0)
guide.alpha_composite(ready,(0,0)); guide.alpha_composite(walk,(80,0))
layout={}
for i,n in enumerate(NAMES):
    r,c=divmod(i,6); cx,cy=2+42*c,80+35*r
    im,chm,off=parts[n]
    assert im.width<=40 and im.height<=33,(n,im.size)
    x0=cx+(42-im.width)//2; y0=cy+(35-im.height)//2
    guide.alpha_composite(im,(x0,y0))
    # changed region: changed pixels -> dilate 2 (5x5 max filter), clipped to cell inset by 1
    m=Image.new('L',(256,256),0)
    region=ImageChops.multiply(chm, Image.new('L',chm.size,255))
    m.paste(region,(x0,y0))
    m=m.filter(ImageFilter.MaxFilter(5))
    clip=Image.new('L',(256,256),0); clip.paste(255,(cx+1,cy+1,cx+41,cy+34))
    m=ImageChops.multiply(m,clip)
    mask=ImageChops.lighter(mask,m)
    layout[n]={'cell':[cx,cy,42,35],'pos':[x0,y0],'size':list(im.size),'src_offset':off}
guide.save(OUT+'guide.png'); mask.convert('RGB').save(OUT+'mask.png')
json.dump(layout,open('/tmp/w/layout.json','w'),indent=1)
S4=Image.new('RGBA',(256,256),(107,122,74,255)); S4.alpha_composite(guide); S4.resize((1024,1024),Image.NEAREST).save('/tmp/w/guide4.png')
Image.blend(S4.convert('RGB'),mask.convert('RGB'),0.4).resize((1024,1024),Image.NEAREST).save('/tmp/w/maskov.png')
print('ok')
