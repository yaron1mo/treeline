// Register the drawing to the guide with a coarse grid. Keep the source alpha.
const {read,save,get,put,blank,json}=require('./art.cjs')
const fs=require('node:fs')
function indices(width,nodes){
  const a=new Int32Array(width)
  for(let i=0;i<width;i++){
    const u=(i+.5)*(nodes.length-1)/width, k=Math.floor(u)
    a[i]=Math.floor((i+.5)/width*10000 + (nodes[k]+(u-k)*(nodes[k+1]-nodes[k]))*10000/width)
  }
  return a
}
function coords(length,start,span,nodes){
  return indices(length,nodes).map(k=>start+Math.floor(k*span/10000))
}
function fit(src,rect,guide,dest,res=5){
  const [l,t,w,h]=rect, [x,y,W,H]=dest
  const grid=[Array(res).fill(0),Array(res).fill(0)]
  const mask=new Uint8Array(W*H)
  for(let j=0;j<H;j++)for(let i=0;i<W;i++)mask[i+j*W]=+(get(guide,x+i,y+j)>0)
  function score(){
    const a=coords(W,l,w,grid[0]),b=coords(H,t,h,grid[1])
    let both=0,all=0,cost=0
    if(grid.some(g=>Math.abs(g[0])>0.5||Math.abs(g.at(-1))>0.5))return -1
    for(const g of grid)for(let k=1;k<g.length;k++){
      const delta=g[k]-g[k-1],step=(g===grid[0]?W:H)/(res-1)
      if(Math.abs(delta)>step*.42)return -1
      cost+=delta*delta*.00004
    }
    for(let j=0;j<H;j++)for(let i=0;i<W;i++){
      const v=+(a[i]>=l&&a[i]<l+w&&b[j]>=t&&b[j]<t+h&&src.data[4*(a[i]+b[j]*src.width)+3]>=128)
      both+=v&mask[i+j*W];all+=v|mask[i+j*W]
    }
    return both/all-cost
  }
  let best=score()
  for(let step of [2,1,1,.5,.5,.25,.25]){
    for(let g of grid){
      for(const [a,b] of [[0,res],...[...g.keys()].map(i=>[i,i+1])]){
        let win=0
        for(let shift of [-3,-2,-1,1,2,3]){
          for(let i=a;i<b;i++)g[i]+=shift*step
          const v=score()
          if(v>best){best=v;win=shift}
          for(let i=a;i<b;i++)g[i]-=shift*step
        }
        for(let i=a;i<b;i++)g[i]+=win*step
      }
    }
  }
  return grid
}
module.exports={coords,fit}
