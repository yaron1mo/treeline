import json, base64, sys, os, time, urllib.request
OUT='/home/runner/work/treeline/treeline/docs/design/visual/candidates/issue-159/'
TOK=os.environ['PIXELLAB_SECRET']
def req(method,path,body=None):
    r=urllib.request.Request('https://api.pixellab.ai/v2'+path,method=method,data=json.dumps(body).encode() if body else None,
        headers={'Authorization':'Bearer '+TOK,'Content-Type':'application/json'})
    with urllib.request.urlopen(r,timeout=120) as f: return json.load(f)
def png64(p): return base64.b64encode(open(p,'rb').read()).decode()
DESC=("Pixel art, separate zombie pig recruit parts, 1 px dark outlines, two-tone shading, straight front view, slight top-down tilt. "
"Finish each marked shape in place. Match the recruit above: pink skin, olive cloth, shoulder-held rifle. Show torn grey-green "
"fibres, pale bones, open rib gaps and flat goo splats. Keep each silhouette clear at game size.")
seed=int(sys.argv[1]); v=sys.argv[2]; n=sys.argv[3]
body={'description':DESC,
 'inpainting_image':{'image':{'base64':png64(OUT+'guide.png')},'size':{'width':256,'height':256}},
 'mask_image':{'image':{'base64':png64(OUT+'mask.png')},'size':{'width':256,'height':256}},
 'no_background':True,'crop_to_mask':True,'seed':seed}
j=req('POST','/inpaint-v3',body)
jid=j.get('background_job_id') or j.get('job_id') or j.get('id')
print('job',seed,jid, {k:v for k,v in j.items() if k not in ('image',)} )
for i in range(120):
    time.sleep(5)
    s=req('GET','/background-jobs/%s'%jid)
    st=s.get('status')
    if st in ('completed','failed','error'): break
json.dump({k:(v if k!='last_response' else '…') for k,v in s.items()} if False else s, open('/tmp/w/job-%s.json'%v,'w'))
print('status',st)
def find_img(o):
    if isinstance(o,dict):
        if 'base64' in o and isinstance(o['base64'],str) and len(o['base64'])>100: return o['base64']
        for x in o.values():
            r=find_img(x)
            if r: return r
    if isinstance(o,list):
        for x in o:
            r=find_img(x)
            if r: return r
b=find_img(s)
if b:
    if b.startswith('data:'): b=b.split(',',1)[1]
    open(OUT+'variant-%s-attempt-%s-raw.png'%(v,n),'wb').write(base64.b64decode(b)); print('saved')
def strip(o):
    if isinstance(o,dict): return {k:(strip(x) if not (isinstance(x,str) and len(x)>200) else '<b64>') for k,x in o.items()}
    if isinstance(o,list): return [strip(x) for x in o]
    return o
print(json.dumps(strip(s))[:800])
