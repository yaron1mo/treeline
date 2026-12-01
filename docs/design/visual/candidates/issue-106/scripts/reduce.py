import base64,json,os,io,urllib.request
from PIL import Image
D='docs/design/visual/candidates/issue-106/'
TOK=os.environ['PIXELLAB_SECRET']
def png64(p): return base64.b64encode(open(p,'rb').read()).decode()
body={"images":[{"base64":png64(D+'variant-%d-attempt-1-raw.png'%i)} for i in (1,2,3)],
      "palette_image":{"base64":png64('docs/design/visual/approved/palette-a-clean.png')},"dithering":"none"}
r=urllib.request.Request('https://api.pixellab.ai/v2/reduce-colors',method='POST',data=json.dumps(body).encode(),
   headers={'Authorization':'Bearer '+TOK,'Content-Type':'application/json'})
try: res=json.load(urllib.request.urlopen(r,timeout=300))
except urllib.error.HTTPError as e: print(e.code,e.read().decode()[:1000]); raise
print('usage',res.get('usage'),'n_colors',res.get('n_colors'))
for i,im in enumerate(res['images'],1):
    Image.open(io.BytesIO(base64.b64decode(im['base64'].split(',')[-1]))).save(D+'variant-%d-attempt-1-reduced.png'%i)
