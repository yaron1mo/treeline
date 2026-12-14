from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import json
here=Path(__file__).resolve().parent
root=here.parent
files={k:root/'astra-fit-pass1'/(k+'.png') for k in ('front','diagonal','studio')}
for i,k in enumerate(('front','diagonal')):
    files['ref-'+k]=root/'recruit-v2'/f'ref{i}.png'
    files['overlay-'+k]=root/'astra-fit-pass1'/f'overlay-{k}.png'
def source(k):
    override=here/'renders'/(k+'.png')
    return override if not k.startswith('ref-') and override.is_file() else files[k]
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/':
            content=(here/'index.html').read_bytes(); kind='text/html; charset=utf-8'
        elif path=='/state':
            content=json.dumps({k:str(source(k).stat().st_mtime_ns) for k in files}).encode();kind='application/json'
        elif path.startswith('/img/') and path[5:] in files:
            content=source(path[5:]).read_bytes();kind='image/png'
        else:
            self.send_error(404);return
        self.send_response(200);self.send_header('Content-Type',kind);self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(content)));self.end_headers();self.wfile.write(content)
ThreadingHTTPServer(('0.0.0.0',3000),Handler).serve_forever()
