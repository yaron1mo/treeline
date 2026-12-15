// Build the 4x and 2x reviews from the exported PNG files.
const { PNG, read, write, root, put, pixel, colour, bounds } = require('./sheets.cjs')
const fs = require('node:fs')
const path = require('node:path')
const names = ['recruit_straight','recruit_diagonal','old_tank_straight','old_tank_diagonal','old_tank_side']
const centres = [84,150,225,341,506]
const W = 598, H = 158, header = 36
const fieldPath = path.join(root,'source','field.png')
if (process.argv[2]) {
  const frame = read(process.argv[2])
  const field = new PNG({width:78, height:18})
  PNG.bitblt(frame, field, 788, 552, 78, 18, 0, 0)
  write(fieldPath, field)
}
const field = read(fieldPath)
const dark = [37,40,36,255], gold = [242,197,114,255], light = [247,239,214,255]
const divider = [82,84,71,255]
const glyphs = {
  '0':[14,17,17,17,17,17,14], '2':[14,17,1,2,4,8,31], '4':[2,6,10,18,31,2,2],
  '5':[31,16,16,30,1,1,30], '6':[14,16,16,30,17,17,14], '°':[4,10,4,0,0,0,0],
  A:[14,17,17,31,17,17,17], C:[15,16,16,16,16,16,15], D:[30,17,17,17,17,17,30],
  E:[31,16,16,30,16,16,31], G:[15,16,16,23,17,17,15], I:[14,4,4,4,4,4,14],
  K:[17,18,20,24,20,18,17], L:[16,16,16,16,16,16,31], N:[17,25,25,21,19,19,17],
  O:[14,17,17,17,17,17,14], R:[30,17,17,30,20,18,17], S:[15,16,16,14,1,1,30],
  T:[31,4,4,4,4,4,4], U:[17,17,17,17,17,17,14], W:[17,17,17,21,21,21,10],
  X:[17,17,10,4,10,17,17], ' ':[0,0,0,0,0,0,0]
}

function rect(im,x,y,w,h,tint) {
  for (let j=y;j<y+h;j++) for (let i=x;i<x+w;i++) im.data.set(tint,pixel(im,i,j))
}

function label(im, word, cx, y, scale, tint) {
  let left = Math.round(cx-(6*word.length-1)*scale/2)
  for (const letter of word) {
    for (let j=0;j<7;j++) for (let i=0;i<5;i++) {
      if (glyphs[letter][j] & (16>>i)) {
        rect(im,left+i*scale,y+j*scale,scale,scale,tint)
      }
    }
    left += 6*scale
  }
}

function mirror(i,n) {
  const t = i%(2*n)
  return t<n ? t : 2*n-t-1
}

function compare(scale) {
  const s = scale
  const im = new PNG({width:W*s,height:(header+H*3)*s})
  rect(im,0,0,im.width,im.height,dark)
  label(im,s+'X',24*s,11*s,2*s,gold)
  label(im,'RECRUIT',117*s,4*s,2*s,light)
  label(im,'OLD TANK',385*s,4*s,2*s,light)
  for (const [i,view] of ['S','SW','S','SW','W'].entries()) {
    label(im,view,centres[i]*s,22*s,3*s/2,gold)
  }
  rect(im,48*s,0,s,im.height,divider)
  rect(im,184*s,4*s,s,28*s,divider)
  for (const [row,a] of ['40','50','60'].entries()) {
    const top = header+row*H
    rect(im,0,top*s,im.width,s,divider)
    label(im,a+'°',25*s,(top+70)*s,5*s/2,light)
    for (let y=top+1; y<top+H; y++) for (let x=49;x<W;x++) {
      const tint = s===2
        ? colour(field, mirror(x,field.width), mirror(y-top,field.height))
        : [182,177,157,255]
      rect(im,x*s,y*s,s,s,tint)
    }
    for (const [i,name] of names.entries()) {
      const src = read(path.join(root,a,name+'.png'))
      put(im,src,centres[i]*s,(top+H/2)*s,s)
    }
  }
  write(path.join(root,s===2?'compare-field.png':'compare.png'),im)
}

function audit() {
  const [keys,...rows] = fs.readFileSync(path.join(root,'results.csv'),'utf8').trim().split(/\r?\n/)
  const im = new PNG({width:W*3,height:6*H*3})
  rect(im,0,0,im.width,im.height,dark)
  const cyan = [46,247,248,255], coral = [255,104,75,255]
  for (const line of rows) {
    const cells = line.split(',')
    const r = Object.fromEntries(keys.split(',').map((key,i)=>[key,cells[i]]))
    const col = names.indexOf(r.sprite)
    const folder = path.join(root,r.angle)
    const ref = read(path.join(folder,'guides',r.sprite+'.png'))
    const art = read(path.join(folder,r.sprite+'.png'))
    const [l,t,w,h] = bounds(ref)
    for (const kind of ['guide','art']) {
      const img = kind==='guide' ? ref : art
      const row = 2*(Number(r.angle)/10-4) + (kind==='guide'?0:1)
      const y = row*H*3
      if (col===0) {
        rect(im,147,y+3,im.width-147,H*3-3,[144,141,126,255])
        label(im,r.angle+'°',75,y+194,7,light)
        label(im,kind==='guide'?'GUIDE':'ART',72,y+258,4,gold)
      }
      const dx = Math.round((centres[col]-l-w/2)*3), dy = Math.round(y+(H/2-t-h/2)*3)
      for (let j=0;j<img.height;j++) for (let i=0;i<img.width;i++) {
        const c = colour(img,i,j)
        if (c[3]) rect(im,dx+3*i,dy+3*j,3,3,c)
      }
      const x = dx+3*Number(r.x)+1, seam = dy+3*Number(r[kind+'_seam'])
      const top = 3*Number(r[kind+'_top']), wall = 3*Number(r[kind+'_wall'])
      rect(im,x-2,seam-top,5,top+wall,dark)
      rect(im,x-1,seam-top,3,top,cyan)
      rect(im,x-1,seam,3,wall,coral)
      for (const p of [seam-top,seam,seam+wall]) rect(im,x-6,p,13,2,light)
    }
  }
  write(path.join(root,'measurements.png'),im)
}

compare(4)
compare(2)
audit()
