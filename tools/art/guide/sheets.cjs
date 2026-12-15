// Make the image tool inputs. Export the drawings at the game scale.
const { PNG } = require('pngjs')
const fs = require('node:fs')
const path = require('node:path')
const visual = path.resolve(__dirname, '../../../docs/design/visual')
const root = path.join(visual, 'camera-test')
const read = file => PNG.sync.read(fs.readFileSync(file))
const write = (file, im) => fs.writeFileSync(file, PNG.sync.write(im))
const pixel = (im, x, y) => 4 * (y * im.width + x)
const colour = (im, x, y) => im.data.subarray(pixel(im,x,y), pixel(im,x,y)+4)
const sheet = read(path.join(visual, 'attack-infantry/palette.png'))
const palette = Array.from({length:48}, (_,i) => colour(sheet, i%8*16, (i>>3)*16))
const views = ['straight', 'diagonal', 'side']

function bounds(im) {
  let l = im.width, r = -1, t = im.height, b = -1
  for (let y=0; y<im.height; y++) for (let x=0; x<im.width; x++) {
    if (im.data[pixel(im,x,y)+3] < 128) continue
    l = Math.min(l,x)
    r = Math.max(r,x)
    t = Math.min(t,y)
    b = Math.max(b,y)
  }
  return [l,t,r+1-l,b+1-t]
}

function put(im, src, cx, cy, scale, transparent=false) {
  const [l,t,w,h] = bounds(src)
  const left = Math.round(cx-w*scale/2), top = Math.round(cy-h*scale/2)
  for (let j=0; j<h*scale; j++) for (let i=0; i<w*scale; i++) {
    const p = colour(src, l+Math.floor(i/scale), t+Math.floor(j/scale))
    if (transparent || p[3]) im.data.set(p, pixel(im,left+i,top+j))
  }
}

function inputs(folder, name, reference) {
  const tank = name === 'old_tank'
  const w = tank ? 498 : 384, h = tank ? 435 : 465, scale = tank ? 3 : 7
  const cols = tank ? 3 : 2, rows = reference ? 1 : 3
  const im = new PNG({width:w*cols, height:h*rows})
  for (let j=0; j<rows; j++) for (let i=0; i<cols; i++) {
    const file = reference
      ? path.join(visual, tank ? 'attack-vehicles' : 'attack-infantry', name, views[i]+'.png')
      : path.join(root, String(40+j*10), 'guides', name+'_'+views[i]+'.png')
    put(im, read(file), w*(i+.5), h*(j+.5), scale, true)
  }
  fs.mkdirSync(folder, {recursive:true})
  write(path.join(folder, name+(reference?'style':'guide')+'.png'), im)
}

function nearest([r,g,b]) {
  let best = Infinity, k = 0
  for (let m=0; m<44; m++) {
    const [R,G,B] = palette[m]
    const distance = (r-R)**2 + (g-G)**2 + (b-B)**2
    if (distance < best) {
      best = distance
      k = m
    }
  }
  return palette[k]
}

// Map the output rows to the drawing. Keep the two sides of each seam separate.
function sample(y, marks) {
  for (let i=1; i<marks.length; i++) {
    const [end,b] = marks[i], [start,a] = marks[i-1]
    if (y <= end) return a+(y-start)*(b-a)/(end-start)
  }
  return y
}

function exportUnit(name) {
  const art = read(path.join(root, 'source', name+'.png'))
  const crops = JSON.parse(fs.readFileSync(path.join(root, 'source', name+'.json')))
  for (const {angle, view, crop, rows, edits=[]} of crops) {
    const folder = path.join(root, String(angle))
    const file = name+'_'+view+'.png'
    const guide = read(path.join(folder, 'guides', file))
    const [l,t,w,h] = bounds(guide)
    const [left,top,sw,sh] = crop
    const out = new PNG({width:guide.width, height:guide.height})
    for (let j=0; j<h; j++) for (let i=0; i<w; i++) {
      const y = sample(t+j+.5, rows)-t
      const x = Math.floor(left+(i+.5)*sw/w)
      const p = colour(art, x, Math.floor(top+y*sh/h))
      if (p[3] >= 128) out.data.set(nearest(p), pixel(out,l+i,t+j))
    }
    for (const [x,y,...indices] of edits) {
      indices.forEach((v,i) => out.data.set(palette[v], pixel(out,x+i,y)))
    }
    write(path.join(folder,file), out)
  }
}

module.exports = {PNG, read, write, root, put, bounds, pixel, colour}
if (require.main === module) {
  const [action,folder] = process.argv.slice(2)
  for (const name of ['old_tank','recruit']) {
    if (action === 'inputs' && folder) {
      inputs(folder, name, false)
      inputs(folder, name, true)
    } else if (action === 'export') exportUnit(name)
    else throw Error('Use inputs <folder> or export.')
  }
}
