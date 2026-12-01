import base64,json,os,time,urllib.request
D='docs/design/visual/candidates/issue-106/'
TOK=os.environ['PIXELLAB_SECRET']
def png64(p): return base64.b64encode(open(p,'rb').read()).decode()
def frame(p): return {"image":{"base64":png64(p)},"size":{"width":80,"height":80}}
def req(method,path,body=None):
    r=urllib.request.Request('https://api.pixellab.ai/v2'+path,method=method,
        data=json.dumps(body).encode() if body else None,
        headers={'Authorization':'Bearer '+TOK,'Content-Type':'application/json'})
    try:
        return json.load(urllib.request.urlopen(r,timeout=300))
    except urllib.error.HTTPError as e:
        print('HTTP',e.code,e.read().decode()[:2000]); raise
DESC="Pixel art, dark 1 px outline, 2–3 tones, pink boar officer, front view, slight top-down tilt. Broad dirty-olive peaked cap, diamond badge, two small tusks, wider olive jacket, brown belt. Screen-left hand holds a dark rectangular radio beside snout, short antenna upright. Screen-right arm hangs naturally, hand empty. Unarmed, clear silhouette at small size."
style='docs/design/visual/approved/recruit/a-clean/straight-walk-01.png'
log={}
jobs={}
for seed in (10601,10602,10603):
    body={"description":DESC,"inpainting_image":frame(D+'guide.png'),"mask_image":frame(D+'mask.png'),
          "context_image":frame(style),"seed":seed,"no_background":True,"crop_to_mask":True}
    r=req('POST','/inpaint-v3',body); print(seed,{k:v for k,v in r.items()}); jobs[seed]=r['background_job_id']; log[seed]={'submit':r}
for seed,j in jobs.items():
    while True:
        r=req('GET','/background-jobs/'+j)
        if r.get('status') not in ('processing','pending','queued'): break
        time.sleep(8)
    lr=r.get('last_response') or {}
    print(seed,r.get('status'),list(lr.keys()) if isinstance(lr,dict) else type(lr), r.get('usage'))
    json.dump(r,open('/tmp/art/job_%d.json'%seed,'w'))
