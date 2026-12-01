import json,base64,io,os,urllib.request
from PIL import Image
W='/tmp/w'; T=os.environ['PIXELLAB_SECRET']
src=Image.open(os.sys.argv[1]).convert('RGBA'); mask=Image.open(W+'/mask.png').convert('L')
frames=[]
for v in (1,2,3):
    raw=Image.open(f'{W}/variant-{v}-attempt-1-raw.png').convert('RGBA')
    f=src.copy()
    for y in range(80):
        for x in range(80):
            if mask.getpixel((x,y))>127: f.putpixel((x,y),raw.getpixel((x,y)))  # transparent gaps kept
    f.save(f'{W}/frame-{v}.png'); b=io.BytesIO(); f.save(b,'PNG'); frames.append({"base64":base64.b64encode(b.getvalue()).decode()})
pal=base64.b64encode(open(os.sys.argv[2],'rb').read()).decode()
body={"images":frames,"palette_image":{"base64":pal},"dithering":"none"}
r=urllib.request.Request('https://api.pixellab.ai/v2/reduce-colors',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+T,'Content-Type':'application/json'})
j=json.load(urllib.request.urlopen(r,timeout=120))
print({k:v for k,v in j.items() if k not in('images','palette')})
for v,im in zip((1,2,3),j['images']):
    Image.open(io.BytesIO(base64.b64decode(im['base64'].split(',')[-1]))).convert('RGBA').save(f'{W}/conv-{v}.png')
