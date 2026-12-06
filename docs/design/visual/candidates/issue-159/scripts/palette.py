import json, base64, os, urllib.request, io
from PIL import Image
OUT='/home/runner/work/treeline/treeline/docs/design/visual/candidates/issue-159/'
sel=Image.open(OUT+'variant-3-attempt-1-raw.png').convert('RGBA')
sheet=sel.crop((0,80,256,256)); sheet.save(OUT+'selected-parts-sheet.png')
sw='#262017 #383125 #444132 #52523F #625F5F #827666 #4E352C #5B443A #6B5343 #78654A #8A6D4C #977B62 #A58E78 #AAA48C #7B3F36 #AB584A #CB877C #F58985 #555E50 #78816F #D6D1A2'.split()
pal=Image.new('RGB',(len(sw)*4,4))
for i,h in enumerate(sw): pal.paste(tuple(int(h[j:j+2],16) for j in (1,3,5)),(i*4,0,i*4+4,4))
pal.save(OUT+'parts-palette.png')
b=lambda p: base64.b64encode(open(p,'rb').read()).decode()
body={'images':[{'base64':b(OUT+'selected-parts-sheet.png')}],'palette_image':{'base64':b(OUT+'parts-palette.png')},'dithering':'none'}
r=urllib.request.Request('https://api.pixellab.ai/v2/reduce-colors',method='POST',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+os.environ['PIXELLAB_SECRET'],'Content-Type':'application/json'})
j=json.load(urllib.request.urlopen(r,timeout=180))
img=j['images'][0]['base64']; img=img.split(',',1)[1] if img.startswith('data:') else img
open(OUT+'selected-parts-sheet-palette.png','wb').write(base64.b64decode(img))
print({k:v for k,v in j.items() if k not in ('images','palette')})
