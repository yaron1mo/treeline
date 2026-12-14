"""Run from this directory after baking. Generate unlabelled sheets and check the files."""
from studio import *
import struct
order=[3,1,5,4,2]
def prove():
    for method in range(1,6):
        path=Path('M%d'%method)
        for name in ('compare.png','README.md','STRUCTURE.md','corpse.png','beats.png'):assert (path/name).is_file()
        for folder in (path,path/'B'):
            for view in views:
                art=rgba(folder/(view+'.png'))
                assert art.size==(80,80)
                assert set(np.unique(np.asarray(art)[:,:,3]))=={0,255}
                x,y,r,b=art.getbbox()
                assert b==75 and 48<=b-y<=55,(folder,view,(x,y,r,b))
                layers=[rgba(folder/'layers'/view/(item+'.png')) for item in ('body','weapon','helmet')]
                assert all(i.size==art.size and i.getbbox() for i in layers)
                assert np.array_equal(combine(*layers),art)
                body=mask(layers[0])
                assert ndi.label(body,np.ones((3,3)))[1]==1
                assert not np.any((ndi.binary_fill_holes(body)&~body)&mask(layers[-1]))
        strip=rgba(path/'beats.png')
        for s,file in [(2,'death-phone.gif'),(4,'death.gif')]:
            f=Image.open(path/file)
            assert f.n_frames==24 and f.size==(80*s,80*s)
            for k in range(f.n_frames):
                f.seek(k)
                assert f.info['duration']==80
                l,t=k%6*80,k//6*80
                expected=strip.crop((l,t,l+80,t+80))
                assert np.array_equal(f.convert('RGBA').resize((80,80),0),expected)
            assert np.array_equal(expected,rgba(path/'corpse.png'))
        if method in [2,3,5]:
            assert (path/'model.png').is_file()
            if method==3:
                data=(path/'recruit.vox').read_bytes()
                assert data[:4]==b'VOX ' and data[8:12]==b'MAIN'
                assert struct.unpack_from('<I',data,16)[0]==len(data)-20
                pos=20
                tags=[]
                while pos<len(data):
                    tags.append(data[pos:pos+4])
                    size,child=struct.unpack_from('<II',data,pos+4)
                    pos+=12+size+child
                assert pos==len(data) and tags.count(b'XYZI')==tags.count(b'nSHP')==14
            else:
                import trimesh
                scene=trimesh.load_scene(path/'recruit.glb',process=False)
                assert len(scene.geometry)==14
                assert all(m.is_watertight for m in scene.geometry.values())
        print(path,'OK')
def board(alt=False):
    im=Image.new('RGB',(1088,1648),'#1c201f')
    d=ImageDraw.Draw(im)
    label(im,(28,30),'TREELINE     /     RECRUIT',23,'#efe7cb','lm')
    label(im,(1058,30),'STUDY   '+('B' if alt else 'A'),18,'#d7c995','rm')
    for x,s in [(82,'VIEW'),(323,'4×'),(573,'1×'),(723,'6.5 MM*'),(951,'LANDING   3×')]:
        label(im,(x,73),s,16,'#bdbea8')
    for i,method in enumerate([0]+order):
        y=90+250*i
        path=Path('M%d'%method)
        folder=path/'B' if alt else path
        d.rectangle((24,y,1063,y+245),fill='#2c302c')
        label(im,(79,y+120),('%02d'%i if i else 'BASE'),24,'#eee4c5')
        for x,w in [(136,376),(516,114),(634,178)]:
            d.rectangle((x,y+1,x+w-1,y+244),fill='#8a8b70')
        for j,v in enumerate(views):
            a=rgba(folder/(v+'.png')) if method else fixbase(rgba(anchor/(v+'-ready-01.png')))
            crop=a.crop((17,17,63,78))
            for x0,s in [(229,4),(545,1),(680,2)]:
                x=x0+(46*s+2)*j
                b=crop.resize((46*s,61*s),0)
                im.paste(b,(x-b.width//2,y+245-b.height-(4-s)*6),b)
        if method:
            im.paste(rgba(path/'corpse.png').resize((240,240),0),(818,y+3))
        else:
            label(im,(938,y+105),'APPROVED',16,'#d7c995')
            label(im,(938,y+131),'REFERENCE',16,'#d7c995')
    label(im,(27,1615),'*  100 px at 391 ppi for a 50 px figure.   Landing shows the A animation.',16,'#c7c6ac','lm')
    im.save('blind-'+('B' if alt else 'A')+'.png',dpi=(391,391))
if __name__=='__main__':
    prove()
    board()
    board(True)
