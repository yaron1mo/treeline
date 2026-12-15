// Run from this directory. Use integer pixel centres for all offsets.
const fs = require('node:fs'), {PNG} = require('pngjs')
const read = f => PNG.sync.read(fs.readFileSync(f+'.png'))
const json = f => JSON.parse(fs.readFileSync(f+'.json','utf8').replace(/^\uFEFF/,''))
const save = (f,p) => {
  fs.mkdirSync(require('node:path').dirname(f),{recursive:true})
  fs.writeFileSync(f+'.png',PNG.sync.write(p))
}
const blank = (width,height=width) => new PNG({width,height})
const get = (p,x,y) => x<0 || y<0 || x>=p.width || y>=p.height ? 0 : p.data.readUInt32BE((x+y*p.width)*4)
function put(p,x,y,c){
  if(x>=0 && y>=0 && x<p.width && y<p.height) p.data.writeUInt32BE(c,(x+y*p.width)*4)
}
function each(p,fn){
  for(let y=0;y<p.height;y++) for(let x=0;x<p.width;x++) fn(x,y,get(p,x,y))
}
function blit(p,q,dx=0,dy=0){
  each(q,(x,y,c)=>{if(c&255)put(p,x+dx,y+dy,c)})
  return p
}
const copy = p=>blit(blank(p.width,p.height),p)
const pal = [...new Set(new Uint32Array(read('../attack-infantry/palette').data.swap32().buffer))]
const rgb = c=>[c>>>24,c>>>16&255,c>>>8&255]
function closest(c){
  let [r,g,b]=rgb(c), best=Infinity, out
  for(const k of pal){
    const [a,d,e]=rgb(k), dist=(r-a)**2+1.3*(g-d)**2+(b-e)**2
    if(dist<best){best=dist;out=k}
  }
  return out
}
function bounds(p){
  let l=p.width,t=p.height,r=-1,b=-1
  each(p,(x,y,c)=>{if(c&255){l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y)}})
  return [l,t,r-l+1,b-t+1]
}
function mask(f){
  const p=read(f)
  each(p,(x,y,c)=>put(p,x,y,c>>>24?0xffffffff:0))
  return p
}
function iou(p,g){
  let both=0,all=0
  each(p,(x,y,c)=>{
    const a=!!(c&255),b=!!(get(g,x,y)&255)
    both+=a&&b; all+=a||b
  })
  return +(both/all).toFixed(5)
}
function components(p){
  const w=p.width,h=p.height,vis=new Uint8Array(w*h),out=[]
  for(let i=0;i<vis.length;i++){
    if(vis[i]||p.data[4*i+3]<128)continue
    let l=w,t=h,r=0,b=0,q=[i];vis[i]=1
    for(let k=0;k<q.length;k++){
      const n=q[k],x=n%w,y=Math.floor(n/w)
      l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y)
      for(let j of [n-w,n-1,n+1,n+w])if(!vis[j] && p.data[4*j+3]>=128){q.push(j);vis[j]=1}
    }
    if(q.length>1000)out.push([l,t,r-l+1,b-t+1])
  }
  return out.sort((a,b)=>a[0]-b[0])
}
function sample(src,rect,target,dest,grid=[[0,0],[0,0]]){
  const [l,t,w,h]=rect, [x0,y0,tw,th]=dest
  const {coords}=require('./fit.cjs')
  const a=coords(tw,l,w,grid[0]),b=coords(th,t,h,grid[1])
  for(let j=0;j<th;j++)for(let i=0;i<tw;i++){
    if(a[i]<l||a[i]>=l+w||b[j]<t||b[j]>=t+h)continue
    const c=get(src,a[i],b[j])
    if((c&255)>=128)put(target,x0+i,y0+j,closest(c))
  }
}
function zoom(p,z){
  const q=blank(p.width*z,p.height*z)
  each(q,(x,y)=>put(q,x,y,get(p,Math.floor(x/z),Math.floor(y/z))))
  return q
}
const views=['straight','diagonal','side']
function draw(id){
  const spec=json(id+'/guide/camera'), src=read(id+'/source/redraw'), n=spec.size
  const settings=json(id+'/source/layout')
  const pieces=components(src)
  const sheet=blank(3*146,settings.crops.length>3?400:140)
  const poses={}
  Object.keys(spec.views).forEach((name,i)=>{
    const guide=read(id+'/guide/'+name), p=blank(n), dest=bounds(guide)
    const input=settings.alt?.[name]?read(id+'/source/'+settings.alt[name]):src
    const rect=settings.crops[i]
    if(process.argv[3]==='fit'){
      settings.grid??=[]
      settings.grid[i]=require('./fit.cjs').fit(input,rect,guide,dest,i<3?5:6)
    }
    sample(input,rect,p,dest,settings.grid?.[i])
    for(const [crop,place] of settings.inserts?.[name]||[]){
      sample(src,crop,p,[place[0]+dest[0],place[1]+dest[1],...place.slice(2)])
    }
    if(i>2 && settings.tube){
      const [length,dy,r,width,height]=settings.tube
      const angle=spec.views[name].yaw*Math.PI/180
      const x0=n/2,y0=n/2-dy,vx=-Math.sin(angle),vy=.766*Math.cos(angle)
      const mag=Math.hypot(vx,vy),ux=vx/mag,uy=vy/mag
      const start=1/Math.hypot(ux/width,uy/height)
      const end=mag*length
      each(p,(x,y,c)=>{
        const u=(x-x0)*ux+(y-y0)*uy, v=(x-x0)*uy-(y-y0)*ux
        if(u<start-1)return
        const tip=u>end-5
        const w=r+(tip?.7:0)
        if(u>end || Math.abs(v)>w){
          if(u>=start+1||Math.abs(v)<r+4)put(p,x,y,0)
          return
        }
        const t=v*((uy-ux)>=0?1:-1)
        const ink=Math.abs(v)>w-1 || u>end-1 || (tip&&u<end-4)
        const k=ink?0:tip?(t<-.35?34:36):t<-.35?(Math.round(u)%19===2?14:6):t<.8?17:2
        put(p,x,y,pal[k])
      })
    }
    for(const [x,y,...colours] of settings.edits?.[name]||[]){
      colours.forEach((k,j)=>put(p,dest[0]+x+j,dest[1]+y,k<0?0:pal[k]))
    }
    poses[name]=p
    const [x,y,w,h]=bounds(p)
    const col=i<3?i:(i-3)%4,row=i<3?0:1+Math.floor((i-3)/4)
    blit(sheet,p,Math.round((col+.5)*sheet.width/(i<3?3:4)-x-w/2),Math.round(row*130+66-y-h/2))
    console.log(name,dest,bounds(p),iou(p,guide))
  })
  save(process.env.TEMP+'/check50',zoom(sheet,3))
  if(process.argv[3]==='fit')fs.writeFileSync(id+'/source/layout.json',JSON.stringify(settings,null,1).replace(/\[\s+([-\d.,\s]+)\s+\]/g,(m,s)=>"["+s.replace(/\s/g,"")+"]")+'\n')
  return poses
}
module.exports={read,save,json,blank,each,get,put,blit,copy,bounds,iou,pal,zoom,views,draw,components,mask}
if(require.main===module){
  const id=process.argv[2]
  if(process.argv[3]==='find')console.log(components(read(id+'/source/redraw')))
  else draw(id)
}
