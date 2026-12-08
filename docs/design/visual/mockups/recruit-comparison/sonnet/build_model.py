"""Procedural build of the Treeline recruit (pig soldier) in Blender 4.5.

Run:  blender -b --python build_model.py -- <out_dir>
Writes model.blend, raw renders (raw_*.png at 640x640) and studio tiles.
Every surface is real geometry (subdivided ellipsoids, capsules, boxes) rigged to an
armature, with procedural camo materials. Nothing is a drawing on a plane.
Coordinates: Z up, model faces -Y (towards the camera at yaw 0). Units are metres-ish.
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix, Euler

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/work"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
V = Vector

# ------------------------------------------------------------------ materials
def mat(name, base, rough=0.85, camo=None, bump=0.0, noise_scale=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    coord = nt.nodes.new("ShaderNodeTexCoord")
    if camo:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (camo["scale"],) * 3
        nt.links.new(coord.outputs["Object"], mp.inputs[0])
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Detail"].default_value = 3
        n.inputs["Distortion"].default_value = 0.6
        nt.links.new(mp.outputs[0], n.inputs["Vector"])
        n.inputs["Scale"].default_value = 1.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ce = ramp.color_ramp
        ce.interpolation = "CONSTANT"
        cols = camo["colors"]
        ce.elements[0].position = 0.0
        ce.elements[0].color = cols[0]
        ce.elements[1].position = camo["cuts"][0]
        ce.elements[1].color = cols[1]
        for col_, p in zip(cols[2:], camo["cuts"][1:]):
            e = ce.elements.new(p)
            e.color = col_
        nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = base
    if bump:
        bn = nt.nodes.new("ShaderNodeTexNoise")
        bn.inputs["Scale"].default_value = noise_scale or 40
        bn.inputs["Detail"].default_value = 6
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump
        nt.links.new(coord.outputs["Object"], bn.inputs["Vector"])
        nt.links.new(bn.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs[0], bsdf.inputs["Normal"])
    return m

def c(r, g, b):
    f = lambda x: (x / 255.0) ** 2.2
    return (f(r), f(g), f(b), 1)

M = {
    "helmet": mat("helmet_camo", None, 0.7, camo=dict(scale=5.5, cuts=[0.40, 0.55, 0.63],
        colors=[c(68, 65, 50), c(96, 90, 67), c(138, 109, 76), c(82, 82, 63)]), bump=0.25, noise_scale=30),
    "uniform": mat("uniform_camo", None, 0.9, camo=dict(scale=9, cuts=[0.43, 0.52, 0.60],
        colors=[c(98, 76, 56), c(107, 83, 67), c(138, 109, 76), c(82, 82, 63)]), bump=0.3, noise_scale=60),
    "skin": mat("pig_skin", c(222, 128, 132), 0.55, bump=0.08, noise_scale=80),
    "ear": mat("ear", c(190, 100, 96), 0.6),
    "earin": mat("ear_inner", c(150, 94, 75), 0.7),
    "snout": mat("snout", c(235, 135, 140), 0.4),
    "dark": mat("dark", c(20, 14, 10), 0.6),
    "wrap": mat("leg_wraps", c(165, 142, 120), 0.95, bump=0.4, noise_scale=50),
    "boot": mat("boot", c(56, 49, 37), 0.8),
    "gun": mat("rifle_metal", c(44, 44, 46), 0.45),
    "gunwood": mat("rifle_furniture", c(38, 32, 23), 0.6),
    "strap": mat("strap", c(60, 56, 40), 0.9),
}

# ------------------------------------------------------------------ geometry helpers
ALL = []  # (object, bone name)
DY = [0.0]  # current depth offset (head set back over the shoulders)
DZ = [0.0]  # current vertical offset applied to hand-placed parts

def finish(obj, bone, material, subsurf=0, smooth=True):
    obj.data.materials.append(M[material])
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    if subsurf:
        md = obj.modifiers.new("Subsurf", "SUBSURF")
        md.levels = subsurf
        md.render_levels = subsurf
    ALL.append((obj, bone))
    return obj

def ellipsoid(name, center, radii, bone, material, rot=(0, 0, 0), seg=24, rings=14):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=V(center) + V((0, DY[0], DZ[0])))
    o = bpy.context.object
    o.name = name
    o.scale = radii
    o.rotation_euler = Euler([math.radians(a) for a in rot])
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    return finish(o, bone, material)

def box(name, center, size, bone, material, rot=(0, 0, 0), bevel=0.004):
    bpy.ops.mesh.primitive_cube_add(size=1, location=V(center) + V((0, DY[0], DZ[0])))
    o = bpy.context.object
    o.name = name
    o.scale = size
    o.rotation_euler = Euler([math.radians(a) for a in rot])
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    if bevel:
        md = o.modifiers.new("Bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
    return finish(o, bone, material, smooth=False)

def capsule(name, a, b, ra, rb, bone, material, seg=16):
    """Tapered capsule between points a and b."""
    a, b = V(a), V(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=ra, radius2=rb, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.name = name
    o.rotation_euler = V((0, 0, 1)).rotation_difference(d).to_euler()
    bpy.ops.object.transform_apply(rotation=True)
    md = o.modifiers.new("Bevel", "BEVEL")
    md.width = min(ra, rb) * 0.8
    md.segments = 4
    md.limit_method = "ANGLE"
    return finish(o, bone, material, subsurf=1)

def cyl(name, center, radius, length, axis_dir, bone, material, seg=16):
    d = V(axis_dir).normalized()
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=radius, depth=length, location=V(center) + V((0, DY[0], DZ[0])))
    o = bpy.context.object
    o.name = name
    o.rotation_euler = V((0, 0, 1)).rotation_difference(d).to_euler()
    bpy.ops.object.transform_apply(rotation=True)
    return finish(o, bone, material, smooth=True)

# ------------------------------------------------------------------ armature
bpy.ops.object.armature_add(location=(0, 0, 0))
arm_obj = bpy.context.object
arm_obj.name = "RecruitRig"
arm = arm_obj.data
arm.name = "RecruitRigData"
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.edit_bones
for b in list(eb):
    eb.remove(b)

def bone(name, head, tail, parent=None):
    b = eb.new(name)
    b.head, b.tail = V(head), V(tail)
    if parent:
        b.parent = eb[parent]
    return b

HIP_Z = 0.37
UP = 0.07
HEADUP = 0.15
HEADSET = 0.06
J = dict(
    hipL=(0.09, 0.0, HIP_Z), kneeL=(0.09, -0.04, 0.20), ankL=(0.09, 0.0, 0.05),
    hipR=(-0.09, 0.0, HIP_Z), kneeR=(-0.09, -0.04, 0.20), ankR=(-0.09, 0.0, 0.05),
    spineA=(0, 0, 0.33 + UP), spineB=(0, -0.07, 0.56 + UP),
    neck=(0, -0.07, 0.56 + UP), headTop=(0, -0.10 + HEADSET, 0.80 + HEADUP),
    shL=(0.19, -0.05, 0.55 + UP), elL=(0.22, -0.17, 0.43 + UP), haL=(0.10, -0.20, 0.42 + UP),     # trigger-hand arm
    shR=(-0.19, -0.05, 0.55 + UP), elR=(-0.22, -0.24, 0.45 + UP), haR=(-0.14, -0.30, 0.45 + UP),  # handguard arm
)
bone("root", (0, 0, 0), (0, 0, 0.1))
bone("pelvis", (0, 0, 0.34), (0, 0, 0.42), "root")
bone("spine", J["spineA"], J["spineB"], "pelvis")
bone("head", J["neck"], J["headTop"], "spine")
for s in ("L", "R"):
    bone(f"thigh.{s}", J["hip" + s], J["knee" + s], "pelvis")
    bone(f"shin.{s}", J["knee" + s], J["ank" + s], f"thigh.{s}")
    bone(f"upperarm.{s}", J["sh" + s], J["el" + s], "spine")
    bone(f"forearm.{s}", J["el" + s], J["ha" + s], f"upperarm.{s}")
bone("rifle", (0.14, -0.14, 0.40 + UP), (-0.30, -0.36, 0.40 + UP), "spine")
bpy.ops.object.mode_set(mode="OBJECT")

# ------------------------------------------------------------------ body parts
for s, sx in (("L", 1), ("R", -1)):
    capsule(f"thigh_{s}", J["hip" + s], J["knee" + s], 0.075, 0.062, f"thigh.{s}", "uniform")
    capsule(f"shin_{s}", J["knee" + s], (sx * 0.09, -0.005, 0.085), 0.058, 0.050, f"shin.{s}", "wrap")
    for k, z in enumerate((0.14, 0.115, 0.09)):   # puttee rolls as real rings
        cyl(f"wrap_{s}{k}", (sx * 0.09, -0.02 * (1 - k / 3.0), z), 0.062 - 0.006 * k, 0.014, (0, 0, 1), f"shin.{s}", "uniform")
    ellipsoid(f"boot_{s}", (sx * 0.09, -0.045, 0.035), (0.058, 0.095, 0.037), f"shin.{s}", "boot")
    ellipsoid(f"sole_{s}", (sx * 0.09, -0.045, 0.012), (0.060, 0.098, 0.014), f"shin.{s}", "dark")

DZ[0] = UP
ellipsoid("pelvis", (0, -0.01, 0.31), (0.145, 0.11, 0.09), "pelvis", "uniform")
ellipsoid("torso", (0, -0.05, 0.46), (0.175, 0.125, 0.165), "spine", "uniform", rot=(-14, 0, 0))
ellipsoid("shoulders", (0, -0.07, 0.54), (0.20, 0.11, 0.07), "spine", "uniform", rot=(-12, 0, 0))
ellipsoid("backpack", (0, 0.07, 0.47), (0.12, 0.06, 0.13), "spine", "uniform", rot=(-14, 0, 0))
box("belt", (0, -0.035, 0.34), (0.33, 0.24, 0.03), "pelvis", "strap", rot=(-6, 0, 0), bevel=0.01)
for i, x in enumerate((-0.07, 0.07)):
    box(f"pouch{i}", (x, -0.165, 0.45), (0.07, 0.035, 0.07), "spine", "strap", rot=(-14, 0, 0), bevel=0.008)

# head
ellipsoid("neck", (0, -0.08, 0.64), (0.11, 0.10, 0.10), "head", "uniform")
DZ[0] = HEADUP
DY[0] = HEADSET
ellipsoid("head", (0, -0.10, 0.70), (0.165, 0.16, 0.145), "head", "skin")
ellipsoid("jowl", (0, -0.15, 0.64), (0.115, 0.10, 0.07), "head", "skin")
cyl("snout", (0, -0.245, 0.65), 0.07, 0.10, (0, -1, -0.05), "head", "snout")
ellipsoid("snout_tip", (0, -0.296, 0.648), (0.072, 0.024, 0.062), "head", "snout")
for x in (-0.023, 0.023):
    ellipsoid(f"nostril_{x}", (x, -0.318, 0.648), (0.012, 0.008, 0.017), "head", "dark")
box("eye_slit", (0, -0.232, 0.70), (0.20, 0.02, 0.016), "head", "dark", bevel=0.004)
for x in (-0.052, 0.052):
    ellipsoid(f"eye_{x}", (x, -0.232, 0.70), (0.016, 0.01, 0.012), "head", "ear")
for s, sx in (("L", 1), ("R", -1)):   # folded ears hanging from under the rim
    ellipsoid(f"ear_{s}", (sx * 0.19, -0.09, 0.67), (0.03, 0.085, 0.09), "head", "ear", rot=(0, sx * 18, sx * -12))
    ellipsoid(f"ear_fold_{s}", (sx * 0.205, -0.11, 0.65), (0.012, 0.065, 0.065), "head", "earin", rot=(0, sx * 18, sx * -12))

# helmet: low battered dome with a forward brim, open at the bottom so the face shows
RIM = -0.065
bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1, location=(0, -0.075 + HEADSET, 0.785 + HEADUP))
h = bpy.context.object
h.name = "helmet"
h.scale = (0.205, 0.195, 0.125)
bpy.ops.object.transform_apply(scale=True)
bm = bmesh.new()
bm.from_mesh(h.data)
for v in bm.verts:
    if v.co.z < RIM:
        v.co.z = RIM - (RIM - v.co.z) * 0.1
    if v.co.y < 0 and v.co.z < -0.03:
        v.co.y -= 0.012
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.z < RIM - 0.001 for v in f.verts)], context="FACES")
bm.to_mesh(h.data)
bm.free()
h.data.materials.append(M["helmet"])
sol = h.modifiers.new("Solidify", "SOLIDIFY")
sol.thickness = 0.016
sol.offset = 1
dsp_tex = bpy.data.textures.new("helmet_dents", "CLOUDS")
dsp_tex.noise_scale = 0.22
dm = h.modifiers.new("Dents", "DISPLACE")
dm.texture = dsp_tex
dm.strength = 0.018
dm.mid_level = 0.5
ss = h.modifiers.new("Subsurf", "SUBSURF")
ss.levels = ss.render_levels = 1
for p in h.data.polygons:
    p.use_smooth = True
ALL.append((h, "head"))
bpy.ops.mesh.primitive_torus_add(major_radius=0.188, minor_radius=0.008, location=(0, -0.075 + HEADSET, 0.74 + HEADUP), major_segments=40, minor_segments=8)
t = bpy.context.object
t.name = "helmet_band"
t.scale = (1.0, 0.97, 1.0)
bpy.ops.object.transform_apply(scale=True)
finish(t, "head", "strap")
for s, sx in (("L", 1), ("R", -1)):
    capsule(f"chinstrap_{s}", (sx * 0.19, -0.10 + HEADSET, 0.70 + HEADUP), (sx * 0.07, -0.21 + HEADSET, 0.59 + HEADUP), 0.006, 0.006, "head", "strap", seg=8)

DZ[0] = 0.0
DY[0] = 0.0
# arms with hands on the rifle
for s in ("L", "R"):
    capsule(f"upperarm_{s}", J["sh" + s], J["el" + s], 0.052, 0.045, f"upperarm.{s}", "uniform")
    capsule(f"forearm_{s}", J["el" + s], J["ha" + s], 0.045, 0.038, f"forearm.{s}", "uniform")
    ellipsoid(f"hand_{s}", J["ha" + s], (0.034, 0.034, 0.034), f"forearm.{s}", "skin")

# rifle (AK style) laid across the chest, muzzle towards the viewer's left
RYAW = math.degrees(math.atan2(-0.15, -0.36)) + 180
def along(t, off=(0, 0, 0)):
    return V((0.14, -0.14, 0.40 + UP)) + V((-0.42, -0.16, 0.03)) * t + V(off)
def gbox(name, t, off, size, mat_name, bevel=0.003):
    return box(name, along(t, off), size, "rifle", mat_name, rot=(0, 0, RYAW), bevel=bevel)
gbox("receiver", 0.42, (0, 0, 0.0), (0.17, 0.040, 0.050), "gun")
gbox("dustcover", 0.40, (0, 0, 0.030), (0.15, 0.038, 0.018), "gun")
gbox("handguard", 0.66, (0, 0, -0.002), (0.15, 0.048, 0.044), "gunwood", bevel=0.01)
gbox("stock", 0.06, (0, 0, -0.012), (0.17, 0.034, 0.060), "gunwood", bevel=0.008)
gbox("grip", 0.30, (0, 0, -0.050), (0.03, 0.030, 0.07), "gunwood")
gbox("frontsight", 0.93, (0, 0, 0.028), (0.014, 0.014, 0.040), "gun")
gbox("rearsight", 0.54, (0, 0, 0.038), (0.025, 0.020, 0.016), "gun")
gbox("magazine", 0.50, (0, 0, -0.065), (0.040, 0.032, 0.115), "gun", bevel=0.006)
bdir = V((-0.42, -0.16, 0.03)).normalized()
cyl("barrel", along(0.92), 0.011, 0.34, bdir, "rifle", "gun", seg=12)
cyl("gastube", along(0.74, (0, 0, 0.026)), 0.008, 0.20, bdir, "rifle", "gun", seg=10)
cyl("muzzle", along(1.06), 0.015, 0.035, bdir, "rifle", "gun", seg=12)

# ------------------------------------------------------------------ bind meshes to bones
bpy.context.view_layer.update()
for o, bn in ALL:
    b = arm.bones[bn]
    o.parent = arm_obj
    o.parent_type = "BONE"
    o.parent_bone = bn
    o.matrix_parent_inverse = (arm_obj.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()

col = bpy.data.collections.new("Recruit")
scene.collection.children.link(col)
for o in [arm_obj] + [o for o, _ in ALL]:
    for cc in list(o.users_collection):
        cc.objects.unlink(o)
    col.objects.link(o)

# ------------------------------------------------------------------ camera / light / render
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"

ELEV, DIST = 60.0, 6.0
cam_data = bpy.data.cameras.new("SpriteCam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 1.45  # 80 px == 1.45 units, fixed scale
cam_data.shift_y = 0.35      # foot origin lands near pixel (40, 68) of 80x80
cam_data.clip_end = 50
cam = bpy.data.objects.new("SpriteCam", cam_data)
scene.collection.objects.link(cam)
e = math.radians(ELEV)
def sprite_cam():
    cam_data.type = "ORTHO"
    cam_data.shift_y = 0.35
    cam.location = (0, -DIST * math.cos(e), DIST * math.sin(e))
    cam.rotation_euler = (math.radians(90 - ELEV), 0, 0)
sprite_cam()
scene.camera = cam

sun = bpy.data.lights.new("Key", "SUN")
sun.energy = 2.0
sun.angle = math.radians(25)
key = bpy.data.objects.new("Key", sun)
key.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
scene.collection.objects.link(key)
fill = bpy.data.lights.new("Fill", "SUN")
fill.energy = 0.7
fo = bpy.data.objects.new("Fill", fill)
fo.rotation_euler = (math.radians(65), 0, math.radians(140))
scene.collection.objects.link(fo)
world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.55, 0.58, 0.5, 1)
bg.inputs["Strength"].default_value = 0.55

def set_yaw(deg):
    arm_obj.rotation_euler = (0, 0, math.radians(deg))
    bpy.context.view_layer.update()

def render(path, res=640):
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

os.makedirs(OUT, exist_ok=True)
for name, yaw in (("front", 0.0), ("mid", 22.5), ("diagonal", 45.0)):
    set_yaw(yaw)
    render(f"{OUT}/raw_{name}.png")

# pose demo: parts really move
pb = arm_obj.pose.bones
for n_, r in (("thigh.R", (-30, 0, 0)), ("shin.R", (40, 0, 0)), ("head", (0, 0, 20)), ("upperarm.L", (-25, 0, 0))):
    pb[n_].rotation_mode = "XYZ"
    pb[n_].rotation_euler = tuple(math.radians(a) for a in r)
set_yaw(30)
render(f"{OUT}/studio_pose.png", 480)
for pbn in pb:
    pbn.rotation_euler = (0, 0, 0)
set_yaw(0)

# studio: perspective views, shaded + wireframe override
cam_data.type = "PERSP"
cam_data.lens = 70
cam_data.shift_y = 0
tgt = V((0, -0.05, 0.42))
def studio_cam(yaw_deg, elev_deg=20, dist=3.3):
    y, el = math.radians(yaw_deg), math.radians(elev_deg)
    cam.location = tgt + V((math.sin(y) * math.cos(el) * dist, -math.cos(y) * math.cos(el) * dist, math.sin(el) * dist))
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
for i, yaw in enumerate((0, 45, 90, 135, 180, 270)):
    studio_cam(yaw)
    render(f"{OUT}/studio_shaded_{i}.png", 480)

wm = bpy.data.materials.new("wire")
wm.use_nodes = True
nt = wm.node_tree
nt.nodes.clear()
o_ = nt.nodes.new("ShaderNodeOutputMaterial")
em = nt.nodes.new("ShaderNodeEmission")
wf = nt.nodes.new("ShaderNodeWireframe")
wf.inputs["Size"].default_value = 0.0025
mix = nt.nodes.new("ShaderNodeMixRGB")
mix.inputs["Color1"].default_value = (0.04, 0.05, 0.06, 1)
mix.inputs["Color2"].default_value = (0.35, 0.9, 1.0, 1)
nt.links.new(wf.outputs[0], mix.inputs["Fac"])
nt.links.new(mix.outputs[0], em.inputs["Color"])
nt.links.new(em.outputs[0], o_.inputs[0])
bpy.context.view_layer.material_override = wm
for i, yaw in enumerate((0, 90, 180)):
    studio_cam(yaw)
    render(f"{OUT}/studio_wire_{i}.png", 480)
bpy.context.view_layer.material_override = None

sprite_cam()
set_yaw(0)
scene.render.resolution_x = scene.render.resolution_y = 80
scene.render.filepath = "//front.png"
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/model.blend", compress=True)
print("OBJECTS", len(ALL), "BASE_POLYS", sum(len(o.data.polygons) for o, _ in ALL))
