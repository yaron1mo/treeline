const assert=require('node:assert/strict')
const fs=require('node:fs')
const {read,json,blank,each,get,blit,bounds,iou,pal,views}=require('./art.cjs')
const {PNGcopy}=require('./export.cjs')
function verify(id){
  const m=json(id+'/meta'),n=m.frame_size,base=id+'/unit_'+id+'_',g=id+'/guide/'
  const results={},allowed=new Set([0,...pal]), turrets={}
  const frame=(strip,i)=>{const p=blank(n);PNGcopy(strip,p,i);return p}
  function check(p,w=n){
    assert.equal(p.width,w)
    assert.equal(p.height,n)
    each(p,(x,y,c)=>assert(allowed.has(c),'Palette or alpha'))
    assert(bounds(p)[2]>0)
    return p
  }
  function test(key,p,q){
    const value=iou(p,q)
    assert.equal(value,m.iou[key],key)
    assert(value>=.85,key+' '+value)
    results[key]=value
  }
  if(m.turret_pivot)for(const d of ['n','ne','e','se','s','sw','w','nw']){
    const k='turret_'+d
    const p=turrets[d]=check(read(base+k))
    const path=id+'/layers/'+k+'/'
    assert(blit(check(read(path+'base')),check(read(path+'hatch'))).data.equals(p.data))
    test(k,p,read(g+k))
  }
  let fits=0
  for(const [i,v] of views.entries()){
    const p=check(read(base+v+'_move'),4*n)
    const folder=id+'/layers/'+v+'/'
    const stack=blank(4*n,n)
    for(const k of m.layers[v])blit(stack,check(read(folder+k),4*n))
    assert(stack.data.equals(p.data),v+' layers')
    const guide=read(g+v),pose=frame(p,0)
    test(v,m.flight_height_px?frame(read(folder+'body'),0):pose,guide)
    const frames=new Set()
    for(let f=0;f<4;f++){
      const img=frame(p,f),[l,t,w,h]=bounds(img)
      frames.add(require('node:crypto').createHash('sha256').update(img.data).digest('hex'))
      if(m.flight_height_px)test(v+'_'+f,img,require('./art.cjs').mask(g+v+'_'+f+'_mask'))
      else {
        assert.equal(t+h-1,m.ground_contact_row,v+' contact '+f)
        if(f)results[v+'_'+f]=iou(img,read(g+v))
      }
      assert(l>0&&t>0&&l+w<n&&t+h<n,v+' margin')
      for(const [d,part] of Object.entries(turrets)){
        const dx=m.hull_pivot[v][0]-m.turret_pivot[0],dy=m.hull_pivot[v][1]-m.turret_pivot[1]+m.body_y[f]
        const [x,y,a,b]=bounds(part)
        assert(x+dx>=0&&y+dy>=0&&x+dx+a<=n&&y+dy+b<=n,d+' clips on '+v)
        fits++
        if(f&&d===['s','sw','w'][i]){
          const q=blit(read(g+v),read(g+'turret_'+d),dx,dy-m.body_y[f])
          results[v+'_full_'+f]=iou(blit(img,part,dx,dy),q)
        }
        if(!f&&d===['s','sw','w'][i]){
          blit(pose,part,dx,dy)
          blit(guide,read(g+'turret_'+d),dx,dy)
          test(v+'_full',pose,guide)
        }
      }
    }
    assert.equal(frames.size,4,v+' movement')
    assert(pose.data.equals(read(folder+'pose').data))
  }
  if(m.flight_height_px){
    const p=read(base+'shadow'), alpha=new Set()
    assert.equal(p.width,n);assert.equal(p.height,n)
    each(p,(x,y,c)=>alpha.add(c&255))
    assert(alpha.size>8&&Math.max(...alpha)<160&&alpha.has(0))
  }
  for(const [k,s] of Object.entries(results))assert(s>=.85,id+' '+k+' '+s)
  console.log(id,Math.min(...Object.values(results)),Object.keys(results).length,'outlines, 12 frames,',fits,'turret placements')
  return results
}
if(require.main===module){
  const ids=process.argv.slice(2)
  const rows=['unit,view,iou']
  for(const id of ids.length?ids:fs.readdirSync('.').filter(k=>fs.existsSync(k+'/meta.json'))){
    for(const [k,s] of Object.entries(verify(id)))rows.push([id,k,s.toFixed(5)].join(','))
  }
  if(!ids.length)fs.writeFileSync('results.csv',rows.join('\n')+'\n')
}
module.exports=verify
