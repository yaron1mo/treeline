// The movement strip excludes the turret. Each layer has the same origin.
const fs=require('node:fs')
const {read,save,json,blank,each,get,put,blit,copy,bounds,iou,pal,zoom,views,draw}=require('./art.cjs')
const round=Math.round
function inside(x,y,shape){
  if(shape.length===4){
    const [cx,cy,a,b]=shape
    return ((x-cx)/a)**2+((y-cy)/b)**2<=1
  }
  let yes=false
  for(let i=0,j=shape.length-2;i<shape.length;j=i,i+=2){
    let a=shape[i],b=shape[i+1],c=shape[j],d=shape[j+1]
    if((b>y)!=(d>y)&&x<(c-a)*(y-b)/(d-b)+a)yes=!yes
  }
  return yes
}
function split(pic,parts,origin,key){
  const layers={[key]:copy(pic)}
  for(const [name,shape] of Object.entries(parts)){
    const layer=layers[name]=blank(pic.width)
    each(layers[key],(x,y,c)=>{
      if(!c||!inside(x-origin[0],y-origin[1],shape))return
      put(layer,x,y,c)
      const under=name.includes('wheel')||name.includes('hatch')?0:name.includes('crew')?2:9
      put(layers[key],x,y,pal[under])
    })
    if(!bounds(layer)[2] || bounds(layer)[2]<0)throw Error('Empty '+name)
  }
  return layers
}
function movement(layers,layout,view,bob,n){
  const base=layers.hull, [l,t,w,h]=bounds(base)
  const bottom=new Int32Array(n)
  each(base,(x,y,c)=>{if(c)bottom[x]=y})
  const strips={},full=blank(n*4,n)
  for(const key of Object.keys(layers)){
    const p=layers[key],target=strips[key]=blank(n*4,n)
    for(let f=0;f<4;f++){
      const dy=bob[f],frame=blank(n)
      for(let x=l;x<l+w;x++){
        const d=bottom[x],u=x-l
        const wheels=layout.wheels[view]
        const wheel=wheels.find(([cx,cy,a,b])=>Math.abs(u-cx)<=a)
        const track=layout.tracks?.[view]?.some(([a,b])=>u>=a&&u<=b)
        const cut=wheel?t+wheel[1]-round(wheel[3]*.56):d-(track?9:4)
        for(let y=t-1;y<=d;y++){
          const sy=y>=cut?y:Math.min(y-dy,cut)
          let c=get(p,x,sy)
          if(!c)continue
          if(track && y>d-4 && y<d && (key==='hull'||key.includes('wheel'))){
            const phase=view===0?y-f:x+f+(view===1?y:0)
            if((phase&3)===0)c=pal[37]
            else if((phase&3)===1)c=pal[0]
          }
          if(wheel && (key==='hull'||key.includes('wheel'))){
            const [cx,cy,a,b]=wheel,X=(u-cx)/a,Y=(y-t-cy)/b
            const r=Math.hypot(X,Y)
            if(r<.71&&r>.35&&view>0){
              if(Math.cos(Math.atan2(Y,X)+f*Math.PI/2)>.78)c=pal[12]
              else if(Math.cos(Math.atan2(Y,X)+f*Math.PI/2)<-.82)c=pal[8]
            }else if(r>.76 && r<.98 && (view===0?y-f:Math.floor(6*Math.atan2(Y,X))+f)%4===0)c=pal[33]
          }
          put(frame,x,y,c)
        }
      }
      blit(target,frame,f*n)
    }
    blit(full,target)
  }
  return {full,strips}
}
function build(id){
  const spec=json(id+'/guide/camera'), cfg=json(id+'/source/layout')
  const poses=draw(id), n=spec.size, center=n/2, air=!!cfg.height
  const armed=!!poses.turret_s
  const bob=air?[0,0,0,0]:[0,-1,0,1]
  const meta={id,frame_size:n,frames:4,fps:cfg.fps,elevation_deg:50,origin:'top_left_pixel_center',
    ...(air?{flight_height_px:cfg.height}:{ground_contact_row:spec.row}),
    hull_pivot:{},turret_pivot:armed?[center,center]:null,body_y:bob,layers:{},iou:{}}
  const out=id+'/unit_'+id+'_'

  for(const [i,name] of Object.keys(poses).entries()){
    const pic=poses[name],guide=read(id+'/guide/'+name),data=spec.views[name]
    if(i>2){
      const parts=split(pic,{hatch:cfg.hatches[i-3]},[center,center],'base')
      for(const [k,p] of Object.entries(parts))save(id+'/layers/'+name+'/'+k,p)
      save(out+name,pic)
      meta.iou[name]=iou(pic,guide)
      continue
    }
    const [x,y,w,h]=bounds(pic)
    if(!air&&y+h-1!==spec.row){
      const delta=spec.row-y-h+1
      const old=copy(pic)
      pic.data.fill(0)
      blit(pic,old,0,delta)
    }
    const pivot=meta.hull_pivot[name]=(data.points.pivot||data.offset).map(round)
    let loop
    if(air)loop=require('./flight.cjs')(pic,cfg,i,data,id)
    else loop=movement(split(pic,cfg.parts[i],bounds(pic),'hull'),cfg,i,bob,n)
    const {full,strips}=loop
    meta.layers[name]=Object.keys(strips)
    for(const [k,p] of Object.entries(strips))save(id+'/layers/'+name+'/'+k,p)
    save(out+name+'_move',full)
    const pose=blank(n)
    PNGcopy(full,pose,0)
    meta.iou[name]=iou(air?pic:pose,guide)
    if(air)for(let f=0;f<4;f++){
      const frame=blank(n)
      PNGcopy(full,frame,f)
      meta.iou[name+'_'+f]=iou(frame,require('./art.cjs').mask(id+'/guide/'+name+'_'+f+'_mask'))
    }
    if(armed){
      const dir='turret_'+['s','sw','w'][i], dx=pivot[0]-center,dy=pivot[1]-center
      blit(pose,poses[dir],dx,dy)
      blit(guide,read(id+'/guide/'+dir),dx,dy)
      meta.iou[name+'_full']=iou(pose,guide)
    }
    save(id+'/layers/'+name+'/pose',pose)

  }
  fs.writeFileSync(id+'/meta.json',JSON.stringify(meta,null,2)+'\n')
  const width=Math.max(...views.map(v=>bounds(read(id+'/layers/'+v+'/pose'))[2]))+10
  const result=blank(width*3,width+35)
  each(result,(x,y)=>put(result,x,y,0x938e7aff))
  views.forEach((v,i)=>{
    const p=read(id+'/layers/'+v+'/pose'), [x,y,w,h]=bounds(p)
    blit(result,p,round((width-w)/2)+i*width-x,round((result.height-h)/2)-y)
  })
  save(process.env.TEMP+'/proof50',zoom(result,3))
  console.log(meta.iou)
}
function PNGcopy(strip,p,i){
  const n=p.width
  require('pngjs').PNG.bitblt(strip,p,n*i,0,n,n,0,0)
}
if(require.main===module)build(process.argv[2])
module.exports={split,PNGcopy}
