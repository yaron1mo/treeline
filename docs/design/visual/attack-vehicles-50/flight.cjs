const {read,save,json,blank,each,get,put,blit,pal}=require('./art.cjs')
const {round,hypot}=Math
function stroke(pic,hub,tip,width){
  const [x0,y0]=hub,[x1,y1]=tip,dx=x1-x0,dy=y1-y0,len=hypot(dx,dy)
  if(len<.2)return
  const pad=width+1
  for(let y=Math.floor(Math.min(y0,y1)-pad);y<Math.max(y0,y1)+pad;y++)
    for(let x=Math.floor(Math.min(x0,x1)-pad);x<Math.max(x0,x1)+pad;x++){
      const along=((x-x0)*dx+(y-y0)*dy)/len
      const side=((x-x0)*dy-(y-y0)*dx)/len
      if(along<0||along>len||Math.abs(side)>width/2)continue
      const edge=Math.abs(side)>width/2-.75
      const colour=along>len-.75?0:along>len-Math.max(2,width*1.6)?(side<0?42:40):
        edge?(side<0?33:0):side<-.4?35:32
      put(pic,x,y,pal[colour])
    }
}
module.exports=function flight(pic,cfg,i,data,id){
  const n=pic.width, spec=json(id+'/guide/camera')
  const strips={body:blank(n*4,n),rotor:blank(n*4,n)},full=blank(n*4,n)
  for(let f=0;f<4;f++){
    const layer=blank(n)
    for(const [key,plane,radius,width,count] of spec.rotors){
      const hub=data.points[key]
      for(let j=0;j<count;j++)stroke(layer,hub,data.tips[f][key+j],width)
      const [cx,cy]=hub.map(round),r=Math.max(1,round(width*.8))
      for(let y=-r;y<=r;y++)for(let x=-r;x<=r;x++){
        if(hypot(x,y)<=r)put(layer,cx+x,cy+y,pal[hypot(x,y)>r-.8?0:x+y<0?14:26])
      }
    }
    blit(strips.body,pic,n*f)
    blit(strips.rotor,layer,n*f)
  }
  const order=cfg.behind?{rotor:strips.rotor,body:strips.body}:strips
  for(const p of Object.values(order))blit(full,p)
  if(!i){
    const shadow=blank(n)
    const [a,b]=cfg.shadow
    each(shadow,(x,y)=>{
      const r=hypot((x-n/2)/a,(y-n/2)/b)
      const alpha=round(96*Math.max(0,1-r*r)**2)
      if(alpha)put(shadow,x,y,pal[0]-255+alpha)
    })
    save(id+'/unit_'+id+'_shadow',shadow)
  }
  return {strips:order,full}
}
