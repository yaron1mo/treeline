"""Make 50 degree guides. The unit files use pixels as model units."""
import json
import runpy
import sys
from pathlib import Path

import numpy as np
import trimesh as tm
from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[3] / 'tools/art/guide'))
from render import camera, raster, YAWS

DIRECTIONS = ['s', 'sw', 'w', 'nw', 'n', 'ne', 'e', 'se']


class Model:
    def __init__(self):
        self.parts = []
        self.points = {}

    def add(self, shape, xyz):
        self.parts.append(shape.apply_translation(xyz))

    def box(self, x, y, z, w, d, h):
        self.add(tm.creation.box(extents=(w, d, h)), (x, y, z))

    def oval(self, x, y, z, a, b, c):
        mesh = tm.creation.icosphere(subdivisions=2)
        mesh.vertices *= (a, b, c)
        self.add(mesh, (x, y, z))

    def rod(self, a, b, r):
        self.add(tm.creation.cylinder(radius=r, segment=[a, b], sections=16), (0, 0, 0))

    def slab(self, bottom, top, z, h):
        vertices = [[x, y, level] for loop, level in [(bottom, z), (top, z+h)] for x, y in loop]
        self.add(tm.convex.convex_hull(np.array(vertices)), (0, 0, 0))

    def project(self, yaw, size, row=None):
        mesh = tm.util.concatenate(self.parts)
        basis = camera(50, yaw)
        v = mesh.vertices @ basis.T
        offset = np.array([size/2, size/2, 0.])
        if row is not None:
            offset[1] = row + .45 - v[mesh.vertices[:, 2] < .05, 1].max()
        v += offset
        assert v[:, :2].min() >= 1 and v[:, :2].max() <= size-2
        normals = mesh.face_normals @ basis.T
        tones = (95 + 116*np.maximum(0, normals @ [-.46, -.65, .60]) + 32*normals[:, 2]).astype('uint8')
        gray = raster(v[mesh.faces], tones, size)
        if row is not None:
            dy = row - int(np.nonzero(gray)[0].max())
            offset[1] += dy
            gray = np.roll(gray, dy, axis=0)
        points = {k: (basis @ p + offset)[:2].round(3).tolist() for k, p in self.points.items()}
        return Image.fromarray(np.dstack((gray, gray, gray, (gray > 0)*np.uint8(255)))), dict(
            yaw=yaw, offset=offset[:2].round(3).tolist(), points=points)


def build(unit):
    folder = ROOT / unit
    out = folder / 'guide'
    out.mkdir(exist_ok=True)
    spec = runpy.run_path(str(folder / 'source/model.py'), init_globals=dict(Model=Model))
    body, turret = spec['body'], spec.get('turret')
    size, row = spec['size'], spec.get('row')
    info = dict(elevation=50, size=size, row=row, views={})
    guides = {}

    def save(name, model, yaw, contact=None):
        pic, data = model.project(yaw, size, contact)
        pic.save(out / (name+'.png'))
        pic.getchannel('A').save(out / (name+'_mask.png'))
        guides[name] = pic
        info['views'][name] = data

    for yaw, name in YAWS.items():
        save(name, body, yaw, row)
    if 'rotors' in spec:
        info['rotors'] = spec['rotors']
        for yaw, name in YAWS.items():
            for frame in range(4):
                blades = Model()
                for key, plane, radius, width, count, phase in spec['rotors']:
                    hub = np.array(body.points[key])
                    for j in range(count):
                        angle = np.deg2rad(phase + 360*(j+frame/4)/count)
                        delta = np.zeros(3)
                        delta[['xyz'.index(k) for k in plane]] = [np.cos(angle), np.sin(angle)]
                        tip = hub + delta*radius
                        blades.rod(hub, tip, width/2)
                        blades.points[key+str(j)] = tip
                layer, data = blades.project(yaw, size)
                info['views'][name].setdefault('tips', []).append(data['points'])
                full = Image.alpha_composite(guides[name], layer)
                full.getchannel('A').save(out / f'{name}_{frame}_mask.png')
    if turret:
        for i, d in enumerate(DIRECTIONS):
            save('turret_'+d, turret, i*45)
    (out / 'camera.json').write_text(json.dumps(info, indent=2)+'\n')
    rows = [list(YAWS.values())]
    if turret:
        rows.extend([['turret_'+d for d in DIRECTIONS[i:i+4]] for i in [0, 4]])
    sheet = Image.new('RGBA', (1200, 380*len(rows)))
    for i, names in enumerate(rows):
        width = 1200//len(names)
        for j, name in enumerate(names):
            p = guides[name]
            p = p.crop(p.getbbox())
            factor = min((width-46)/p.width, 315/p.height)
            p = p.resize((round(p.width*factor), round(p.height*factor)), Image.Resampling.NEAREST)
            sheet.paste(p, (width*j+(width-p.width)//2, 380*i+(380-p.height)//2))
    sheet.save(out / 'sheet.png')


if __name__ == '__main__':
    for name in sys.argv[1:]:
        build(name)
