# Treeline recruit, Opus candidate for #222 (study for #215).
# Builds an editable, rigged, volumetric pig-recruit in Blender from code and renders it.
# Run: blender -b -P build_recruit.py -- <out_dir>
# Blender 4.2 LTS. No add-ons, no external images: all textures are procedural node trees,
# so model.blend has no outside dependencies (pack_all is still called).
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Matrix, Euler

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/recruit_out"
os.makedirs(OUT, exist_ok=True)
random.seed(222)

# ---------------------------------------------------------------- scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = bpy.data.collections.new("Recruit")
scene.collection.children.link(col)


def srgb(r, g, b, a=1.0):
    def lin(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b), a)


# ---------------------------------------------------------------- materials
def mat_camo(name, colours, scale, detail=2.0, rough=0.85, stripes=None):
    """Object-space camo: noise -> constant colour ramp. Stays glued to the mesh when it turns."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.2
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    noise.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    n = len(colours)
    for i, (pos, c) in enumerate(colours):
        if i < 2:
            els[i].position = pos
            els[i].color = srgb(*c)
        else:
            e = els.new(pos)
            e.color = srgb(*c)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    col_out = ramp.outputs["Color"]
    if stripes:
        # wrapped puttees: bands along local Z
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.wave_type = "BANDS"
        wave.bands_direction = "Z"
        wave.inputs["Scale"].default_value = stripes[0]
        wave.inputs["Distortion"].default_value = 1.5
        nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
        thr = nt.nodes.new("ShaderNodeMath")
        thr.operation = "GREATER_THAN"
        thr.inputs[1].default_value = 0.72
        nt.links.new(wave.outputs["Fac"], thr.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["B"].default_value = srgb(*stripes[1])
        nt.links.new(thr.outputs[0], mix.inputs["Factor"])
        nt.links.new(col_out, mix.inputs["A"])
        col_out = mix.outputs["Result"]
    nt.links.new(col_out, bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def mat_flat(name, c, rough=0.8, metal=0.0, spec=0.25):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(*c)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    return m


M = {
    "helmet": mat_camo("Helmet_Camo", [(0.0, (68, 65, 50)), (0.36, (82, 82, 63)), (0.55, (138, 109, 76)),
                                        (0.66, (96, 90, 67)), (0.76, (165, 142, 120))], scale=2.2, detail=0.5),
    "uniform": mat_camo("Uniform_Camo", [(0.0, (107, 83, 67)), (0.38, (150, 123, 98)), (0.56, (107, 83, 67)),
                                          (0.68, (151, 123, 98)), (0.78, (189, 166, 146))], scale=3.5, detail=0.5),
    "pants": mat_camo("Pants_Camo", [(0.0, (107, 83, 67)), (0.45, (138, 109, 76)), (0.65, (150, 123, 98))],
                      scale=5.0, detail=0.5, stripes=(14.0, (189, 166, 146))),
    "skin": mat_flat("Pig_Skin", (223, 140, 134), rough=0.9, spec=0.05),
    "snout": mat_flat("Pig_Snout", (231, 143, 139), rough=0.9, spec=0.05),
    "ear": mat_camo("Pig_Ear", [(0.0, (150, 94, 75)), (0.5, (180, 104, 92)), (0.8, (200, 120, 108))], scale=6.0, rough=0.6),
    "dark": mat_flat("Dark_Eye_Nostril", (20, 12, 10), rough=0.9),
    "boot": mat_flat("Boot_Leather", (56, 49, 37), rough=0.7),
    "belt": mat_flat("Belt_Webbing", (56, 49, 37), rough=0.9),
    "gun": mat_flat("Rifle_Metal", (70, 68, 68), rough=0.45, metal=0.3),
    "gun_hi": mat_flat("Rifle_Furniture", (98, 95, 95), rough=0.6),
}


# ---------------------------------------------------------------- mesh helpers
def finish(obj, mat, smooth=True, subsurf=0):
    col.objects.link(obj)
    obj.data.materials.append(mat)
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    if subsurf:
        mod = obj.modifiers.new("Subdivision", "SUBSURF")
        mod.levels = subsurf
        mod.render_levels = subsurf
    return obj


def ellipsoid(name, loc, scale, mat, rot=(0, 0, 0), seg=32, ring=16):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1.0)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.scale = scale
    ob.rotation_euler = Euler([math.radians(a) for a in rot])
    return finish(ob, mat)


def limb(name, p1, p2, r1, r2, mat, seg=16):
    """Tapered capsule from p1 to p2 (sleeve, leg)."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    L = d.length
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=12, radius=1.0)
    for v in bm.verts:
        z = v.co.z
        t = (z + 1) / 2  # 0 at p1 end, 1 at p2 end
        r = r1 + (r2 - r1) * t
        v.co.x *= r
        v.co.y *= r
        v.co.z = z * (L / 2 + (r1 + r2) / 4)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = (p1 + p2) / 2
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return finish(ob, mat)


def box(name, size, loc, mat, rot=(0, 0, 0), bevel=0.006):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = Euler([math.radians(a) for a in rot])
    finish(ob, mat, smooth=False)
    if bevel:
        b = ob.modifiers.new("Bevel", "BEVEL")
        b.width = bevel
        b.segments = 2
    return ob


def cylinder(name, r, depth, loc, mat, rot=(0, 0, 0), seg=16):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = Euler([math.radians(a) for a in rot])
    return finish(ob, mat, smooth=True)


# ---------------------------------------------------------------- body
# Axes: Z up, character faces -Y (toward the camera at 0 deg). Character's right side = -X.
# Origin (0,0,0) = ground point between the feet (the sprite foot anchor).
parts = {}  # name -> (object, bone)

STOOP = 20  # deg forward lean of the torso
# Proportions are solved for the 60 deg camera (screen height = 0.866*y + 0.5*z): the head hangs forward
# so the snout clears the helmet brim, the stance is wide so the legs show beside the body.

# legs: knees a little bent, puttee wraps on the shins, left foot a half step forward
for side, sx, fwd in (("R", -1, 0.0), ("L", 1, -0.05)):
    hip = (sx * 0.10, 0.04, 0.48)
    knee = (sx * 0.125, -0.04 + fwd, 0.26)
    ankle = (sx * 0.13, 0.0 + fwd, 0.08)
    thigh = limb(f"Thigh.{side}", hip, knee, 0.085, 0.068, M["pants"])
    shin = limb(f"Shin.{side}", knee, ankle, 0.064, 0.054, M["pants"])
    boot = ellipsoid(f"Boot.{side}", (sx * 0.13, -0.04 + fwd, 0.04), (0.068, 0.105, 0.048), M["boot"])
    for o in (thigh, shin, boot):
        parts[o.name] = (o, f"leg.{side}")

# pelvis and belly: a pig barrel under a jacket
pelvis = ellipsoid("Pelvis", (0, 0.04, 0.48), (0.19, 0.15, 0.11), M["uniform"])
parts[pelvis.name] = (pelvis, "pelvis")
torso = ellipsoid("Torso", (0, 0.0, 0.68), (0.215, 0.175, 0.23), M["uniform"], rot=(STOOP, 0, 0))
parts[torso.name] = (torso, "spine")
# hump of the back (stoop read from above)
hump = ellipsoid("Back_Hump", (0, 0.08, 0.81), (0.18, 0.12, 0.12), M["uniform"], rot=(STOOP + 10, 0, 0))
parts[hump.name] = (hump, "spine")
# belt with pouches
belt = ellipsoid("Belt", (0, 0.03, 0.53), (0.20, 0.165, 0.03), M["belt"])
parts[belt.name] = (belt, "pelvis")
for i, (x, y) in enumerate(((-0.13, -0.12), (0.13, -0.12), (0.0, -0.165))):
    p = box(f"Pouch.{i}", (0.065, 0.04, 0.055), (x, y, 0.525), M["uniform"], rot=(0, 0, math.degrees(math.atan2(x, 0.2)) * -0.6))
    parts[p.name] = (p, "pelvis")
# collar
collar = ellipsoid("Collar", (0, -0.06, 0.87), (0.16, 0.14, 0.045), M["uniform"], rot=(STOOP, 0, 0))
parts[collar.name] = (collar, "spine")

# head: pig head pushed forward and down by the stoop
HEAD = Vector((0, -0.14, 1.01))
head = ellipsoid("Head", HEAD, (0.165, 0.165, 0.135), M["skin"], rot=(10, 0, 0))
parts[head.name] = (head, "head")
jowl = ellipsoid("Jowls", HEAD + Vector((0, -0.08, -0.075)), (0.135, 0.095, 0.075), M["skin"])
parts[jowl.name] = (jowl, "head")
# snout: flattened cylinder pointing forward and down, with a soft rim
SNOUT = HEAD + Vector((0, -0.19, -0.07))
snout = cylinder("Snout", 0.085, 0.12, SNOUT, M["snout"], rot=(90 - 28, 0, 0), seg=24)
snout.scale = (1.2, 0.8, 1.0)
sb = snout.modifiers.new("Bevel", "BEVEL")
sb.width = 0.02
sb.segments = 3
parts[snout.name] = (snout, "head")
nose_dir = Vector((0, -math.cos(math.radians(28)), -math.sin(math.radians(28))))
for side, sx in (("R", -1), ("L", 1)):
    n = ellipsoid(f"Nostril.{side}", SNOUT + nose_dir * 0.06 + Vector((sx * 0.036, 0, 0)), (0.017, 0.012, 0.025),
                  M["dark"], rot=(-28, 0, 0))
    parts[n.name] = (n, "head")
    # eye slit: narrow dark slot just under the helmet brim
    e = ellipsoid(f"Eye.{side}", HEAD + Vector((sx * 0.075, -0.15, -0.005)), (0.042, 0.016, 0.016), M["dark"],
                  rot=(10, 0, sx * -28))
    parts[e.name] = (e, "head")


# ---------------------------------------------------------------- helmet: low, battered dome
def make_helmet():
    me = bpy.data.meshes.new("Helmet")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
    # cut away the lower part: keep a deep dome
    cut = [v for v in bm.verts if v.co.z < -0.25]
    bmesh.ops.delete(bm, geom=cut, context="VERTS")
    # brim flare: the lowest ring opens outward
    for v in bm.verts:
        if v.co.z < 0.0:
            k = (0.0 - v.co.z) / 0.25
            v.co.x *= 1.0 + 0.12 * k
            v.co.y *= 1.0 + 0.12 * k
    # battering: dents and a bent rim, fixed seed
    dents = [(Vector((0.55, -0.45, 0.70)), 0.45, 0.16), (Vector((-0.75, 0.25, 0.55)), 0.40, 0.13),
             (Vector((0.10, 0.75, 0.62)), 0.45, 0.10), (Vector((-0.40, -0.75, 0.10)), 0.35, 0.10)]
    for v in bm.verts:
        for c, rad, depth in dents:
            d = (v.co - c.normalized()).length
            if d < rad:
                f = (1 - d / rad) ** 2
                v.co -= v.co.normalized() * depth * f
        v.co += v.co.normalized() * random.uniform(-0.02, 0.02)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("Helmet", me)
    # wide and low: covers the skull and sits down on the eyes, tipped forward
    ob.location = HEAD + Vector((0, 0.055, 0.08))
    ob.scale = (0.235, 0.215, 0.16)
    ob.rotation_euler = Euler((math.radians(15), 0, math.radians(-5)))
    finish(ob, M["helmet"])
    so = ob.modifiers.new("Solidify", "SOLIDIFY")
    so.thickness = 0.06
    so.offset = -1
    ob.modifiers.new("Subdivision", "SUBSURF").levels = 1
    return ob


helmet = make_helmet()
parts[helmet.name] = (helmet, "head")
# chin strap (dark, under the jowls)
strap = limb("Chin_Strap", HEAD + Vector((-0.16, 0.0, -0.06)), HEAD + Vector((0.16, 0.0, -0.06)), 0.012, 0.012,
             M["belt"], seg=8)
strap.location = HEAD + Vector((0, -0.05, -0.09))
parts[strap.name] = (strap, "head")


# ---------------------------------------------------------------- ears: folded, drooping out of the helmet sides
def make_ear(side, sx):
    me = bpy.data.meshes.new(f"Ear.{side}")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
    for v in bm.verts:
        # leaf shape: broad near the root, narrower tip; cupped
        x, y, z = v.co
        t = (x + 1) / 2  # 0 root .. 1 tip
        w = 1.0 - 0.45 * t
        v.co = Vector((x * 0.125, y * 0.10 * w, z * 0.024 + 0.025 * (y * y) - 0.035 * t * t))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(f"Ear.{side}", me)
    # root under the helmet rim, flap folded down and out to the side
    ob.location = HEAD + Vector((sx * 0.225, -0.03, -0.035))
    ob.rotation_euler = Euler((math.radians(-10), math.radians(sx * -52), math.radians(90 - sx * 90 + sx * -12)))
    finish(ob, M["ear"])
    bend = ob.modifiers.new("Fold", "SIMPLE_DEFORM")
    bend.deform_method = "BEND"
    bend.deform_axis = "Y"
    bend.angle = math.radians(-55)
    return ob


for side, sx in (("R", -1), ("L", 1)):
    e = make_ear(side, sx)
    parts[e.name] = (e, f"ear.{side}")


# ---------------------------------------------------------------- rifle: modelled along +X, then placed at low ready
def make_rifle():
    rig = bpy.data.objects.new("Rifle", None)
    rig.empty_display_type = "ARROWS"
    rig.empty_display_size = 0.08
    col.objects.link(rig)
    pieces = [
        box("Rifle_Receiver", (0.19, 0.04, 0.058), (0.0, 0, 0), M["gun"]),
        box("Rifle_Handguard", (0.11, 0.045, 0.048), (0.145, 0, -0.002), M["gun_hi"]),
        cylinder("Rifle_Barrel", 0.012, 0.13, (0.255, 0, 0.004), M["gun"], rot=(0, 90, 0), seg=10),
        box("Rifle_Muzzle", (0.03, 0.024, 0.024), (0.33, 0, 0.004), M["gun"], bevel=0.003),
        box("Rifle_Stock", (0.15, 0.036, 0.055), (-0.165, 0, -0.012), M["gun_hi"], rot=(0, -6, 0)),
        box("Rifle_Grip", (0.03, 0.034, 0.068), (-0.045, 0, -0.05), M["gun"], rot=(0, -18, 0)),
        box("Rifle_Magazine", (0.042, 0.032, 0.095), (0.045, 0, -0.068), M["gun"], rot=(0, 20, 0)),
        box("Rifle_Sight", (0.02, 0.012, 0.018), (0.07, 0, 0.036), M["gun"], bevel=0.002),
    ]
    for p in pieces:
        p.parent = rig
    return rig


rifle = make_rifle()
rifle.scale = (0.72, 0.72, 0.72)  # short carbine at sprite scale
# low ready: pistol grip at the right side of the belly, muzzle forward, down, toward the centre line
grip_pt = Vector((-0.15, -0.23, 0.68))
muzzle_dir = Vector((-0.08, -0.92, -0.26)).normalized()
rifle.location = grip_pt + muzzle_dir * 0.05
rifle.rotation_euler = muzzle_dir.to_track_quat("X", "Z").to_euler()
rifle.rotation_euler.rotate_axis("X", math.radians(-25))  # cant the rifle a little
parts[rifle.name] = (rifle, "arm.R")

# arms: both hands on the rifle (two-handed grip)
bpy.context.view_layer.update()
rmw = rifle.matrix_world
hand_R = rmw @ Vector((-0.05, 0.03, -0.04))   # pistol grip
hand_L = rmw @ Vector((0.15, -0.03, -0.035))     # handguard
sh_R = Vector((-0.20, -0.05, 0.83))
sh_L = Vector((0.20, -0.06, 0.83))
for side, sh, hd in (("R", sh_R, hand_R), ("L", sh_L, hand_L)):
    elbow = (sh + hd) / 2 + Vector((0.08 if side == "L" else -0.08, 0.05, -0.06))
    up = limb(f"UpperArm.{side}", sh, elbow, 0.068, 0.056, M["uniform"])
    lo = limb(f"Forearm.{side}", elbow, hd, 0.056, 0.046, M["uniform"])
    hand = ellipsoid(f"Hand.{side}", hd, (0.042, 0.042, 0.038), M["skin"])
    for o in (up, lo, hand):
        parts[o.name] = (o, f"arm.{side}")
    sl = ellipsoid(f"Shoulder.{side}", sh, (0.075, 0.075, 0.07), M["uniform"])
    parts[sl.name] = (sl, "spine")

# ---------------------------------------------------------------- armature: every part can move
BACK = Vector((0, 0.06, 0))  # body sits back so the boots stand on the foot anchor
arm_data = bpy.data.armatures.new("Recruit_Rig")
arm = bpy.data.objects.new("Recruit_Rig", arm_data)
col.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_data.edit_bones


def bone(name, head, tail, parent=None):
    b = eb.new(name)
    b.head = Vector(head) + BACK
    b.tail = Vector(tail) + BACK
    if parent:
        b.parent = eb[parent]
    return b


bone("root", (0, 0, 0), (0, 0.15, 0))
bone("pelvis", (0, 0.04, 0.42), (0, 0.02, 0.56), "root")
bone("spine", (0, 0.02, 0.56), (0, -0.08, 0.89), "pelvis")
bone("head", (0, -0.08, 0.90), tuple(HEAD + Vector((0, -0.05, 0.12))), "spine")
bone("ear.R", tuple(HEAD + Vector((-0.17, -0.02, -0.03))), tuple(HEAD + Vector((-0.30, -0.02, -0.10))), "head")
bone("ear.L", tuple(HEAD + Vector((0.17, -0.02, -0.03))), tuple(HEAD + Vector((0.30, -0.02, -0.10))), "head")
bone("arm.R", tuple(sh_R), tuple(hand_R), "spine")
bone("arm.L", tuple(sh_L), tuple(hand_L), "spine")
bone("leg.R", (-0.10, 0.04, 0.48), (-0.13, 0.0, 0.05), "pelvis")
bone("leg.L", (0.10, 0.04, 0.48), (0.13, -0.05, 0.05), "pelvis")
bpy.ops.object.mode_set(mode="OBJECT")
bpy.context.view_layer.update()

for name, (ob, bname) in parts.items():
    mw = Matrix.Translation(BACK) @ ob.matrix_world
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = bname
    bpy.context.view_layer.update()
    ob.matrix_world = mw

# a short idle action to show the parts move (breath, ear flop, rifle sway)
arm.animation_data_create()
act = bpy.data.actions.new("Idle")
arm.animation_data.action = act
pb = arm.pose.bones
for f, s in ((1, 0.0), (13, 1.0), (25, 0.0)):
    pb["spine"].rotation_mode = "XYZ"
    pb["spine"].rotation_euler = (math.radians(2 * s), 0, 0)
    pb["spine"].keyframe_insert("rotation_euler", frame=f)
    for e, sx in (("ear.R", -1), ("ear.L", 1)):
        pb[e].rotation_mode = "XYZ"
        pb[e].rotation_euler = (0, 0, math.radians(sx * 8 * s))
        pb[e].keyframe_insert("rotation_euler", frame=f)
    pb["arm.R"].rotation_mode = "XYZ"
    pb["arm.R"].rotation_euler = (math.radians(-3 * s), 0, 0)
    pb["arm.R"].keyframe_insert("rotation_euler", frame=f)
scene.frame_start, scene.frame_end = 1, 24
scene.frame_set(1)

# ---------------------------------------------------------------- camera and light (fixed; only the model turns)
ELEV = 60.0
cam_data = bpy.data.cameras.new("SpriteCam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = float(os.environ.get("ORTHO", "1.42"))
cam_data.shift_y = 28.0 / 80.0  # puts world origin (foot anchor) at pixel row 68
cam = bpy.data.objects.new("SpriteCam", cam_data)
scene.collection.objects.link(cam)
d = 10.0
cam.location = (0, -d * math.cos(math.radians(ELEV)), d * math.sin(math.radians(ELEV)))
cam.rotation_euler = (math.radians(90 - ELEV), 0, 0)
scene.camera = cam

sun_data = bpy.data.lights.new("Key", "SUN")
sun_data.energy = 4.0
sun_data.angle = math.radians(8)
sun = bpy.data.objects.new("Key", sun_data)
sun.rotation_euler = Euler((math.radians(35), math.radians(-28), math.radians(-30)))  # from upper left, front
scene.collection.objects.link(sun)
fill_data = bpy.data.lights.new("Fill", "SUN")
fill_data.energy = 0.6
fill = bpy.data.objects.new("Fill", fill_data)
fill.rotation_euler = Euler((math.radians(60), math.radians(40), math.radians(150)))
scene.collection.objects.link(fill)
world = bpy.data.worlds.new("Studio")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.32, 0.32, 0.30, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.15
scene.world = world

r = scene.render
r.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 48
scene.cycles.use_denoising = False
r.film_transparent = True
r.dither_intensity = 0.0
r.resolution_x = r.resolution_y = 320  # 4x supersample of the 80x80 sprite
r.resolution_percentage = 100
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"

ANGLES = {"front": 0.0, "mid": -22.5, "diagonal": -45.0}  # negative Z = turn toward screen-left (approved diagonal)


def turn(deg):
    arm.rotation_euler = (0, 0, math.radians(deg))
    bpy.context.view_layer.update()


raw = os.path.join(OUT, "raw")
os.makedirs(raw, exist_ok=True)
for name, deg in ANGLES.items():
    turn(deg)
    r.filepath = os.path.join(raw, f"{name}_x4.png")
    bpy.ops.render.render(write_still=True)

# ---------------------------------------------------------------- part ID pass (flat emission, 80x80, no AA)
# used by the pixel filter to place inner contour lines between parts
id_cols = {}
orig = {}
for ob in col.all_objects:
    if ob.type != "MESH":
        continue
    key = ob.data.materials[0].name if ob.data.materials else "none"
    group = ob.name.split(".")[0].split("_")[0]
    if group not in id_cols:
        h = len(id_cols)
        id_cols[group] = ((h * 37) % 251 / 255.0, (h * 91) % 241 / 255.0, (h * 53 + 40) % 239 / 255.0)
    em = bpy.data.materials.get("ID_" + group) or bpy.data.materials.new("ID_" + group)
    em.use_nodes = True
    nt = em.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*id_cols[group], 1)
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    orig[ob.name] = list(ob.data.materials)
    ob.data.materials.clear()
    ob.data.materials.append(em)
r.resolution_x = r.resolution_y = 80
scene.cycles.samples = 1
r.filter_size = 0.01
scene.view_settings.view_transform = "Standard"
for name, deg in ANGLES.items():
    turn(deg)
    r.filepath = os.path.join(raw, f"{name}_id.png")
    bpy.ops.render.render(write_still=True)
for ob in col.all_objects:
    if ob.name in orig:
        ob.data.materials.clear()
        for m in orig[ob.name]:
            ob.data.materials.append(m)
r.filter_size = 1.5
scene.cycles.samples = 48

# ---------------------------------------------------------------- studio views: textured + clay with wireframe
clay = bpy.data.materials.new("Studio_ClayWire")
clay.use_nodes = True
nt = clay.node_tree
bsdf = nt.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.55, 0.55, 0.55, 1)
bsdf.inputs["Roughness"].default_value = 0.7
wire = nt.nodes.new("ShaderNodeWireframe")
wire.use_pixel_size = True
wire.inputs["Size"].default_value = 0.35
mix = nt.nodes.new("ShaderNodeMixShader")
dark = nt.nodes.new("ShaderNodeEmission")
dark.inputs["Color"].default_value = (0.02, 0.03, 0.05, 1)
outn = nt.nodes["Material Output"]
nt.links.new(wire.outputs[0], mix.inputs[0])
nt.links.new(bsdf.outputs[0], mix.inputs[1])
nt.links.new(dark.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], outn.inputs[0])

r.resolution_x = r.resolution_y = 256
cam_data.ortho_scale = 1.35
cam_data.shift_y = 0.28
studio_views = [("tex_front", 0, False), ("tex_diag", -45, False), ("tex_back", 180, False),
                ("clay_front", 0, True), ("clay_side", -90, True), ("clay_back3q", 135, True)]
vl = scene.view_layers[0]
for name, deg, use_clay in studio_views:
    turn(deg)
    vl.material_override = clay if use_clay else None
    r.filepath = os.path.join(raw, f"studio_{name}.png")
    bpy.ops.render.render(write_still=True)
vl.material_override = None
turn(0)
cam_data.ortho_scale = float(os.environ.get("ORTHO", "1.42"))
cam_data.shift_y = 28.0 / 80.0
r.resolution_x = r.resolution_y = 320

# ---------------------------------------------------------------- save
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "model.blend"), compress=True)
print("DONE", OUT)
