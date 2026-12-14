"""Build the standalone review page from the accepted PNGs. No external files or server."""
from proof import *
from base64 import b64encode
from io import BytesIO
import json
def png(a):
    s=BytesIO()
    a.save(s,format='PNG')
    return 'data:image/png;base64,'+b64encode(s.getvalue()).decode()
def figure(a,v):
    return [png(rgba(a/'layers'/v/(k+'.png'))) for k in ('body','weapon','helmet')]
def bundle(i):
    if i==0:return {'anchor':[[png(fixbase(rgba(anchor/(v+'-ready-01.png'))))] for v in views]}
    path=Path('M%d'%i)
    return dict(A=[figure(path,v) for v in views],B=[figure(path/'B',v) for v in views],
                strip=png(rgba(path/'beats.png')))
html="""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Treeline · Recruit study</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#1a1e1c;color:#eee9d9;font:15px system-ui,sans-serif}
main{width:min(1216px,96%);margin:24px auto}header,.bar,footer,.group,figcaption{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
header,footer,figcaption{justify-content:space-between}h1{font-size:clamp(23px,3vw,34px);font-weight:620;letter-spacing:-.04em;margin:0}
small,figcaption,.mono{font:600 13px Consolas,monospace;text-transform:uppercase;letter-spacing:.08em}
small{color:#daca94}button,select{background:#2c332e;border:1px solid #52594d;color:inherit;padding:10px 14px;font:inherit;border-radius:4px;cursor:pointer}
button:hover,select:hover{border-color:#ebe2bb}button[aria-pressed=true]{color:#1a1c17;background:#e7d59b;border-color:#e7d59b}
.bar{margin:19px 0 15px;border-top:1px solid #424b40;padding:15px 0 0;justify-content:space-between}
input{accent-color:#ddc886;cursor:pointer}input[type=range]{width:clamp(110px,22vw,360px)}
#grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,358px),1fr));gap:15px}
figure{margin:0;background:#2c332e;min-width:0}figcaption{padding:10px 14px;min-height:40px}
.stage{display:grid;place-items:center;min-height:246px;background:#8a8b70}
canvas{display:block;max-width:100%;height:auto;image-rendering:pixelated}
p,footer{color:#bfc3b5;font-size:14px;line-height:1.55}.mono{color:#dacb98}
[hidden]{display:none!important}.compact #grid{grid-template-columns:repeat(auto-fit,minmax(170px,1fr))}
.compact .stage{min-height:145px}#scale{gap:20px;margin-top:12px;color:#ddd5bc}
#ruler{height:10px;border:solid currentColor;border-width:0 2px 2px}label{cursor:pointer}
@media(max-width:600px){main{margin:12px auto}.stage{min-height:184px}.group,.bar{gap:8px}button,select{padding:9px 10px}}
</style>
<main>
<header><div><small>Treeline &nbsp; / &nbsp; Study 01</small><h1>Recruit</h1></div>
<div class="group"><button id="still" aria-pressed="true">Ready</button><button id="motion" aria-pressed="false">Head hit</button></div></header>
<div class="bar"><div class="group" id="dress">
<button id="a" aria-pressed="true">A</button><button id="b" aria-pressed="false">B</button>
<label><input id="helmet" type="checkbox" checked> Helmet</label>
<label><input id="gear" type="checkbox" checked> Weapon</label></div>
<div class="group" id="transport" hidden><button id="play">Play</button>
<input id="time" type="range" min="0" max="23" value="0" aria-label="Frame"><output class="mono" id="tick">01 / 24</output>
<select aria-label="Playback speed" id="speed"><option value="1">Full speed</option><option value="2">Half speed</option><option value="4">Quarter speed</option></select></div>
<select id="zoom" aria-label="Size"><option value="4">4× detail</option><option value="1">1× native</option><option value="0">Phone · 6.5 mm</option></select></div>
<div class="group" id="scale" hidden>Match this bar to 20 mm on a ruler
<div id="ruler"></div><input id="calibrate" aria-label="Calibration" type="range" min="40" max="240" value="76"></div>
<p id="note">The approved pair stays dressed. Compare the five numbered studies before revealing their names.</p>
<section id="grid"></section>
<footer><span id="hint">A and B use the same poses. Toggle the gear to see the bare drawings.</span>
<button id="reveal">Reveal methods</button></footer>
</main>
<script>
const data=DATA_HERE, names=NAME_HERE;
const $=s=>document.getElementById(s);
let animated=false,mode='A',timer=0,revealed=false;
const cache=new Map();
function read(src){if(!cache.has(src)){const img=new Image();img.onload=draw;img.src=src;cache.set(src,img)}return cache.get(src)}
const panels=data.map((entry,i)=>{
 const f=document.createElement('figure');
 f.innerHTML='<figcaption><span>'+(i?'0'+i:'Approved')+'</span><span class="mono"></span></figcaption><div class="stage"><canvas></canvas></div>';
 $('grid').append(f);
 return f;
});
function draw(){
 const z=+$('zoom').value,scale=z||+$('calibrate').value*.325/50;
 document.body.classList.toggle('compact',z!==4);
 $('scale').hidden=!!z;
 $('ruler').style.width=$('calibrate').value+'px';
 const t=+$('time').value;
 $('tick').textContent=String(t+1).padStart(2,'0')+' / 24';
 panels.forEach((f,i)=>{
  f.hidden=animated&&!i;
  if(f.hidden)return;
  f.querySelector('.mono').textContent=i&&revealed?names[i-1]:'';
  const c=f.querySelector('canvas'),ctx=c.getContext('2d');
  c.width=animated?80:92;c.height=animated?80:62;c.style.width=c.width*scale+'px';
  ctx.imageSmoothingEnabled=false;
  if(animated){
   const im=read(data[i].strip);
   if(im.complete)ctx.drawImage(im,t%6*80,Math.floor(t/6)*80,80,80,0,0,80,80);
  }else{
   data[i][i?mode:'anchor'].forEach((stack,j)=>stack.forEach((src,k)=>{
    if((k===1&&!$('gear').checked)||(k===2&&!$('helmet').checked))return;
    const im=read(src);
    if(im.complete)ctx.drawImage(im,17,17,46,62,j*46,0,46,62);
   }));
  }
 });
}
function pause(){clearInterval(timer);timer=0;$('play').textContent='Play'}
function run(){pause();$('play').textContent='Pause';timer=setInterval(()=>{$('time').value=(+$('time').value+1)%24;draw()},80*+$('speed').value)}
function press(id,state){$(id).setAttribute('aria-pressed',String(state))}
function change(m){
 animated=m;pause();press('still',!m);press('motion',m);
 $('dress').hidden=m;$('transport').hidden=!m;
 $('note').textContent=m?'One hit per study, shown on look A. Drag the timeline to compare the same instant.':'The approved pair stays dressed. Compare the five numbered studies before revealing their names.';
 $('hint').textContent=m?'24 frames at 12.5 fps. Arrow keys step through the fall.':'A and B use the same poses. Toggle the gear to see the bare drawings.';
 $('time').value=0;draw();if(m)run();
}
$('still').onclick=()=>change(false);$('motion').onclick=()=>change(true);
$('play').onclick=()=>timer?pause():run();
$('speed').onchange=()=>{if(timer)run()};
$('time').oninput=()=>{pause();draw()};
for(const k of ['zoom','helmet','gear','calibrate'])$(k).oninput=draw;
for(const k of ['a','b'])$(k).onclick=()=>{mode=k.toUpperCase();press('a',k==='a');press('b',k==='b');draw()};
$('reveal').onclick=()=>{revealed=!revealed;$('reveal').textContent=revealed?'Hide methods':'Reveal methods';draw()};
document.onkeydown=e=>{
 if(!animated||!['ArrowLeft','ArrowRight'].includes(e.key)||['INPUT','SELECT'].includes(e.target.tagName))return;
 e.preventDefault();pause();$('time').value=(+$('time').value+(e.key==='ArrowRight'?1:23))%24;draw();
};
draw();
</script></html>"""
labels=['Layer edit','Mesh','Voxels','Sheet redraw','Painted mesh']
page=html.replace('DATA_HERE',json.dumps([bundle(i) for i in [0]+order])).replace('NAME_HERE',json.dumps(['M%d / %s'%(i,labels[i-1]) for i in order]))
Path('review.html').write_text(page,encoding='utf-8')
