// Make the review sheets from the game files. Do not rescale individual units.
const fs=require('node:fs')
const {GIFEncoder}=require('gifenc')
const {read,json,blank,each,get,put,blit,bounds,zoom,views}=require('./art.cjs')
const {PNGcopy}=require('./export.cjs')
const ids=['recruit','old_tank','buggy','modern_tank','ifv','mrap','motorbike','van','recon_uav','fpv','one_way_drone','helicopter']
const cache=new Map()
function load(f){
  if(!cache.has(f))cache.set(f,read(f))
  return cache.get(f)
}
const info=Object.fromEntries(ids.slice(1).map(k=>[k,json(k+'/meta')]))
const ink=0x24271fff, paper=0xf5e4b7ff, gold=0xefb95dff, dim=0x545845ff
const glyphs={
 A:'699f99',B:'e9e99e',C:'788887',D:'e9999e',E:'f8e88f',F:'f8e888',G:'78b997',H:'99f999',
 I:'e4444e',J:'711196',K:'9aca99',L:'88888f',M:'9ff999',N:'9ddbb9',O:'699996',P:'e99e88',
 Q:'6999b7',R:'e99ea9',S:'78611e',T:'f44444',U:'999996',V:'999966',W:'999ff9',X:'996699',
 Y:'996444',Z:'f1248f','0':'699996','1':'4c444e','2':'69168f','3':'e1611e','4':'99f111',
 '5':'f8e11e','6':'68e996','7':'f11244','8':'696996','9':'699716','-':'000f00','/':'112488'
}
function label(p,s,x,y,c=paper,center=false){
  if(center)x-=Math.floor(s.length*5/2)
  for(const a of s.toUpperCase()){
    const glyph=glyphs[a]
    if(glyph)for(let j=0;j<6;j++)for(let i=0;i<4;i++)if(parseInt(glyph[j],16)&(8>>i))put(p,x+i,y+j,c)
    x+=5
  }
}
function rect(p,x,y,w,h,c){
  for(let j=0;j<h;j++)for(let i=0;i<w;i++)put(p,x+i,y+j,c)
}
function board(w,h,title,sub,texture=true){
  const p=blank(w,h), field=load('../camera-test/source/field')
  each(p,(x,y)=>{
    const tone=texture?Math.floor(((get(field,x%field.width,y%field.height)>>>24)-216)/7):0
    put(p,x,y,0xb7ac89ff+tone*0x01010100)
  })
  rect(p,0,0,w,25,ink)
  rect(p,10,7,3,11,gold)
  label(p,title,20,10)
  label(p,sub,w-10-5*sub.length,10,gold)
  return p
}
function place(dst,id,v,cx,cy,time=0,turn){
  const m=info[id], base=id+'/unit_'+id+'_'
  const pose=load(id==='recruit'?'../attack-infantry/recruit/diagonal':id+'/layers/'+v+'/pose')
  const [l,t,w,h]=bounds(pose)
  const x=Math.round(cx-l-w/2),y=Math.round(cy-t-h/2)
  if(!m)return blit(dst,pose,x,y)
  const n=m.frame_size,f=Math.floor(time*m.fps+1e-6)%4
  const p=blank(n)
  PNGcopy(load(base+v+'_move'),p,f)
  if(m.turret_pivot){
    const d=turn||['s','sw','w'][views.indexOf(v)]
    const [a,b]=m.hull_pivot[v]
    blit(p,load(base+'turret_'+d),a-n/2,b-n/2+m.body_y[f])
  }
  if(m.flight_height_px){
    each(load(base+'shadow'),(i,j,c)=>{
      if(!(c&255))return
      const u=x+i,r=y+j+m.flight_height_px, bg=get(dst,u,r)
      const alpha=(c&255)/255
      const mix=shift=>Math.round((bg>>>shift&255)*(1-alpha)+(c>>>shift&255)*alpha)
      put(dst,u,r,mix(24)*0x1000000+mix(16)*0x10000+mix(8)*256+255)
    })
  }
  const [a,b,c,d]=bounds(p)
  if(x+a<0||x+a+c>dst.width||y+b<25||y+b+d>dst.height)throw Error('Clipped '+id)
  blit(dst,p,x,y)
}
function lineup(time=0,texture=true){
  const p=board(640,582,'TREELINE  /  ATTACKERS','50 DEG  /  SOUTHWEST',texture)
  const centers=[[66,202,339,504],[77,230,370,517],[61,160,262,486]]
  for(let row=0;row<3;row++){
    const y=[25,180,320][row],h=[155,140,262][row]
    rect(p,0,y,640,1,dim)
    for(let i=0;i<4;i++){
      const id=ids[row*4+i],x=centers[row][i]
      const text=id.replaceAll('_',' ')
      const baseline=y+h-17
      label(p,text,x,baseline,ink,true)
      place(p,id,'diagonal',x,y+Math.floor((h-17)/2),time)
    }
  }
  return p
}
function allViews(){
  const heights=[143,89,149,119,108,66,91,121,92,110,282]
  const p=board(876,48+heights.reduce((s,n)=>s+n),'TREELINE  /  ATTACKERS','50 DEG  /  ALL VIEWS')
  rect(p,0,25,p.width,23,dim)
  const centers=[125,410,715]
  views.forEach((v,i)=>label(p,v,centers[i],33,paper,true))
  let y=48
  ids.slice(1).forEach((id,j)=>{
    rect(p,0,y,p.width,1,dim)
    const h=heights[j]
    label(p,id.replaceAll('_',' '),10,y+6,ink)
    views.forEach((v,i)=>place(p,id,v,centers[i],y+Math.floor(h/2)))
    y+=h
  })
  return p
}
function turntable(d){
  const p=board(690,659,'TREELINE  /  TURRETS','50 DEG  /  '+d.toUpperCase(),false)
  const names=['old_tank','modern_tank','ifv']
  names.forEach((id,j)=>{
    const y=[25,245,485][j],h=[220,240,174][j]
    rect(p,0,y,690,1,dim)
    label(p,id.replaceAll('_',' '),8,y+7,ink)
    views.forEach((v,i)=>{
      const m=info[id],pose=load(id+'/layers/'+v+'/pose')
      const [x,t,w,k]=bounds(pose),[a,b]=m.hull_pivot[v]
      place(p,id,v,115+i*230+x+w/2-a,y+h/2+t+k/2-b,0,d)
    })
  })
  return p
}
function gif(name,frames){
  const encoder=GIFEncoder(),map=new Map(),palette=[[0,0,0]]
  let last
  for(const [make,delay] of frames){
    const p=make(),w=p.width,h=p.height, data=new Uint8Array(w*h*4)
    each(p,(x,y,c)=>{
      if(last&&get(last,x,y)===c)return
      if(!map.has(c)){
        map.set(c,palette.length)
        palette.push([c>>>24,c>>>16&255,c>>>8&255])
      }
      const k=4*w*y+2*x,r=map.get(c)
      data[k]=data[k+1]=data[k+2*w]=data[k+2*w+1]=r
    })
    if(palette.length>256)throw Error('GIF palette')
    encoder.writeFrame(data,w*2,h*2,{palette,delay,transparent:true,transparentIndex:0,dispose:1,repeat:0})
    last=p
  }
  encoder.finish()
  fs.writeFileSync(name+'.gif',encoder.bytes())
}
module.exports={lineup,turntable}
if(require.main===module){
const save=(name,p)=>fs.writeFileSync(name+'.png',require('pngjs').PNG.sync.write(p))
save('lineup',zoom(lineup(),4))
save('lineup-phone',zoom(lineup(),2))
save('lineup-views',zoom(allViews(),2))
const ticks=Array.from({length:49},(_,i)=>i).filter(i=>i%3===0||i%4===0)
const ms=k=>Math.round(k*100/48)*10
gif('move',ticks.slice(0,-1).map((v,i)=>[()=>lineup(v/48,false),ms(ticks[i+1])-ms(v)]))
gif('turret',['n','ne','e','se','s','sw','w','nw'].map(d=>[()=>turntable(d),260]))
}
