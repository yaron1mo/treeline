import json,base64,os,time,urllib.request,sys
T=os.environ['PIXELLAB_SECRET']; W='/tmp/w'
def b64(p): return base64.b64encode(open(p,'rb').read()).decode()
def req(method,url,body=None):
    r=urllib.request.Request(url,method=method,headers={'Authorization':'Bearer '+T,'Content-Type':'application/json'},data=json.dumps(body).encode() if body else None)
    try:
        with urllib.request.urlopen(r,timeout=120) as f: return json.load(f)
    except urllib.error.HTTPError as e: print('HTTP',e.code,e.read()[:500].decode()); raise
DESC="Pixel art, 1 px dark outline, 2–3 tones, dirty helmeted pig recruit facing the viewer, slight top-down tilt, upper-left light. A broad olive carrier curves over a very fat belly. Dull shoulder plates end above bent elbows. Empty pink hands hang beside the hips. A short groin plate hangs below the belly. Heavy forward stance, clear at small size, unarmed."
G,M,C=b64(W+'/guide.png'),b64(W+'/mask.png'),b64(sys.argv[1])
for seed in [10201,10202,10203]:
    body={"description":DESC,
      "inpainting_image":{"image":{"base64":G},"size":{"width":80,"height":80}},
      "mask_image":{"image":{"base64":M},"size":{"width":80,"height":80}},
      "context_image":{"image":{"base64":C},"size":{"width":80,"height":80}},
      "crop_to_mask":True,"no_background":True,"seed":seed}
    r=req('POST','https://api.pixellab.ai/v2/inpaint-v3',body)
    jid=r.get('background_job_id'); print(seed,'job',jid,{k:v for k,v in r.items() if k!='background_job_id'})
    while True:
        time.sleep(8)
        j=req('GET','https://api.pixellab.ai/v2/background-jobs/'+jid)
        if j.get('status') in ('completed','failed','error'): break
    json.dump(j,open(f'{W}/job-{seed}.json','w'))
    print(seed,j.get('status'),json.dumps({k:v for k,v in j.items() if k!='last_response'})[:300])
    lr=j.get('last_response') or {}
    print(' keys',list(lr.keys()) if isinstance(lr,dict) else type(lr), json.dumps(lr.get('usage')) if isinstance(lr,dict) else '')
