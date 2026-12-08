"""Stage 1 (#216): build a modular low-poly pig recruit in Blender and render
two pixel stills (front, diagonal) at the native 80x80 canvas.

Run headless (Blender 5.3 as a Python module, Python 3.13):
    python tools/art/pipeline3d/recruit_build.py [out_dir]

What it does:
1. Builds the recruit from separate objects (helmet, head, snout, ears,
   torso, arms, legs, boots, rifle) under one root at the feet (origin).
2. Renders two flat passes with Cycles, 1 sample, pixel filter ~0, no AA:
   part id + camo noise, and world normals. Camera: orthographic, 60 degrees
   above the ground, pivot (feet) fixed at canvas pixel (40, 74).
3. Post-process (recruit_post.py): cel light from the upper left in 3 bands,
   every colour from the approved recruit palette, 1 px dark outline.
4. Saves the .blend next to the PNGs.
No anatomical interiors are modelled.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import recruit_post  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    REPO, "docs", "design", "visual", "mockups", "pipeline-experiment", "stage1")

CANVAS = 80
PIVOT_PX = (40, 68)          # feet centre pixel (x from left, y from top); toes/hands in front reach lower
TARGET_BODY_PX = 53          # approved recruit body height is 51-54 px
ELEVATION_DEG = 60.0         # camera angle above the ground (90 = straight down)

# Part ids, shared with recruit_post.PART_TONES.
PARTS = {
    "helmet": 1, "head": 2, "snout": 3, "ear": 4, "torso": 5, "arm": 6,
    "hand": 7, "leg": 8, "boot": 9, "rifle": 10, "eye": 11, "nostril": 12,
    "vest": 13,
}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def part_material(name, part_id, camo_scale):
    """Emission material: R = part id / 32, G = camo noise (object space)."""
    mat = bpy.data.materials.get("id_" + name)
    if mat:
        return mat
    mat = bpy.data.materials.new("id_" + name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    comb = nt.nodes.new("ShaderNodeCombineColor")
    comb.inputs["Red"].default_value = part_id / 32.0
    comb.inputs["Blue"].default_value = 0.0
    if camo_scale > 0:
        coord = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = camo_scale
        noise.inputs["Detail"].default_value = 0.0
        nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], comb.inputs["Green"])
    else:
        comb.inputs["Green"].default_value = 0.5
    nt.links.new(comb.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def normal_material():
    mat = bpy.data.materials.new("normals")
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nt.links.new(geo.outputs["Normal"], emit.inputs["Color"])  # raw floats in EXR
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


CAMO = {"helmet": 4.0, "torso": 4.5, "arm": 4.5, "leg": 4.5, "vest": 4.0}


def add(kind, name, part, loc, scale, rot=(0, 0, 0), smooth=True, parent=None, **kw):
    if kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1.0, **kw)
    elif kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=12, ring_count=8, **kw)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=1.0, vertices=10, **kw)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(radius1=0.5, radius2=0.35, depth=1.0, vertices=10, **kw)
    ob = bpy.context.active_object
    ob.name = name
    ob.location = loc
    ob.scale = scale
    ob.rotation_euler = Euler([math.radians(a) for a in rot])
    if smooth and kind != "cube":
        bpy.ops.object.shade_smooth()
    if kind == "cube":
        bev = ob.modifiers.new("bevel", "BEVEL")
        bev.width = 0.15
        bev.segments = 2
        bev.affect = "EDGES"
        bpy.ops.object.shade_smooth()
    ob["part"] = PARTS[part]
    ob["part_name"] = part
    ob.data.materials.append(part_material(part, PARTS[part], CAMO.get(part, 0)))
    if parent:
        ob.parent = parent
    return ob


def build_recruit():
    """Chibi pig recruit, about 1.1 units tall, facing -Y, feet at origin."""
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
    root = bpy.context.active_object
    root.name = "recruit_root"
    P = dict(parent=root)
    # Legs and boots (slight wide stance).
    for side, sx in (("R", -1), ("L", 1)):
        add("cube", f"boot_{side}", "boot", (sx * 0.085, -0.02, 0.05), (0.10, 0.14, 0.10), **P)
        add("cyl", f"leg_{side}", "leg", (sx * 0.085, 0.0, 0.22), (0.11, 0.12, 0.30), **P)
    # Torso with chest rig.
    add("cube", "torso", "torso", (0, 0.0, 0.52), (0.34, 0.20, 0.34), **P)
    add("cube", "vest", "vest", (0, -0.03, 0.54), (0.36, 0.18, 0.24), **P)
    # Head: pig, under a big helmet.
    add("sphere", "head", "head", (0, -0.05, 0.80), (0.32, 0.30, 0.28), **P)
    add("cyl", "snout", "snout", (0, -0.21, 0.76), (0.15, 0.15, 0.08), rot=(90, 0, 0), **P)
    for side, sx in (("R", -1), ("L", 1)):
        add("sphere", f"nostril_{side}", "nostril", (sx * 0.03, -0.252, 0.762), (0.035, 0.02, 0.04), **P)
        add("sphere", f"eye_{side}", "eye", (sx * 0.08, -0.18, 0.84), (0.04, 0.02, 0.035), **P)
        add("sphere", f"ear_{side}", "ear", (sx * 0.23, -0.07, 0.74), (0.11, 0.05, 0.19),
            rot=(15, sx * -15, sx * 30), **P)
    helmet = bpy.data.objects.new("helmet_pivot", None)
    helmet.parent = root
    bpy.context.scene.collection.objects.link(helmet)
    helmet.location = (0, 0.02, 0.90)
    helmet.rotation_euler = Euler((math.radians(-12), 0, 0))   # tipped back: face shows
    add("sphere", "helmet", "helmet", (0, 0, 0), (0.44, 0.42, 0.32), parent=helmet)
    add("cyl", "helmet_brim", "helmet", (0, 0, -0.04), (0.46, 0.44, 0.03), parent=helmet)
    # Arms: shoulders down, forearms forward to the rifle (low ready).
    for side, sx in (("R", -1), ("L", 1)):
        add("cyl", f"upper_arm_{side}", "arm", (sx * 0.20, -0.02, 0.56), (0.09, 0.09, 0.20),
            rot=(20, sx * -12, 0), **P)
    add("cyl", "forearm_R", "arm", (-0.13, -0.12, 0.45), (0.08, 0.08, 0.16), rot=(80, 0, -30), **P)
    add("cyl", "forearm_L", "arm", (0.13, -0.12, 0.48), (0.08, 0.08, 0.16), rot=(80, 0, 40), **P)
    add("sphere", "hand_R", "hand", (-0.06, -0.20, 0.43), (0.07, 0.07, 0.07), **P)
    add("sphere", "hand_L", "hand", (0.04, -0.22, 0.48), (0.07, 0.07, 0.07), **P)
    # Rifle: low ready, muzzle forward-down to the recruit's right.
    rifle = bpy.data.objects.new("rifle", None)
    rifle.parent = root
    bpy.context.scene.collection.objects.link(rifle)
    rifle.location = (-0.02, -0.21, 0.46)
    rifle.rotation_euler = Euler((math.radians(-20), 0, math.radians(-35)))
    R = dict(parent=rifle)
    add("cube", "rifle_body", "rifle", (0, 0, 0), (0.045, 0.26, 0.07), **R)
    add("cube", "rifle_barrel", "rifle", (0, -0.19, 0.01), (0.022, 0.13, 0.022), **R)
    add("cube", "rifle_stock", "rifle", (0, 0.17, -0.01), (0.04, 0.12, 0.08), **R)
    add("cube", "rifle_mag", "rifle", (0, -0.05, -0.07), (0.035, 0.06, 0.10), rot=(15, 0, 0), **R)
    return root


def setup_render(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 1
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = False
    scene.cycles.filter_width = 0.01   # minimum Cycles allows: no anti-aliasing
    scene.cycles.seed = 0
    scene.cycles.max_bounces = 0
    scene.render.resolution_x = CANVAS
    scene.render.resolution_y = CANVAS
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "OPEN_EXR"
    scene.render.image_settings.color_depth = "32"
    world = bpy.data.worlds.new("void")
    world.color = (0, 0, 0)
    scene.world = world


def setup_camera(scene, ortho_scale):
    cam_data = bpy.data.cameras.new("cam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ortho_scale
    # Put the feet (world origin) at PIVOT_PX: shift is in units of the frame width.
    cam_data.shift_x = -(PIVOT_PX[0] - CANVAS / 2) / CANVAS
    cam_data.shift_y = (PIVOT_PX[1] - CANVAS / 2) / CANVAS
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    el = math.radians(ELEVATION_DEG)
    dist = 10.0
    cam.location = (0, -dist * math.cos(el), dist * math.sin(el))
    cam.rotation_euler = Euler((math.radians(90 - ELEVATION_DEG), 0, 0))
    scene.camera = cam
    return cam


def render_pass(scene, path):
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path, check_existing=False)
    import numpy as np
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]  # top row first
    bpy.data.images.remove(img)
    return px


def mesh_objects():
    return [o for o in bpy.data.objects if o.type == "MESH"]


def render_view(scene, root, yaw_deg, tmp):
    root.rotation_euler = Euler((0, 0, math.radians(yaw_deg)))
    bpy.context.view_layer.update()
    # Pass A: part id + camo noise.
    saved = {o.name: list(o.data.materials) for o in mesh_objects()}
    ids = render_pass(scene, os.path.join(tmp, f"ids_{yaw_deg}.exr"))
    # Pass B: world normals.
    nmat = normal_material()
    for o in mesh_objects():
        o.data.materials.clear()
        o.data.materials.append(nmat)
    nrm = render_pass(scene, os.path.join(tmp, f"nrm_{yaw_deg}.exr"))
    for o in mesh_objects():
        o.data.materials.clear()
        for m in saved[o.name]:
            o.data.materials.append(m)
    bpy.data.materials.remove(nmat)
    return ids, nrm


def main():
    import tempfile
    os.makedirs(OUT, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="recruit3d_")
    reset()
    scene = bpy.context.scene
    setup_render(scene)
    root = build_recruit()
    # Fit: render the front, measure the body height, rescale the camera.
    # The first guess is wide so nothing is cropped; the body is measured incl. outline (+2).
    cam = setup_camera(scene, ortho_scale=4.0)
    for _ in range(3):   # a few steps: pixel rounding makes one step land off by 2-3 px
        ids, _ = render_view(scene, root, 0, tmp)
        rows = [y for y in range(CANVAS) if (ids[y, :, 3] > 0.5).any()]
        h_px = rows[-1] - rows[0] + 1
        cam.data.ortho_scale *= h_px / (TARGET_BODY_PX - 2)
    cam_rot = cam.matrix_world.to_3x3()
    # Light from the upper left of the screen, a bit toward the viewer (camera space).
    light_cam = Vector((-0.55, 0.65, 0.52)).normalized()
    light_world = (cam_rot @ light_cam).normalized()
    report = {"elevation_deg": ELEVATION_DEG, "ortho_scale": cam.data.ortho_scale,
              "pivot_px": PIVOT_PX, "views": {}}
    for name, yaw in (("front", 0), ("diagonal", -45)):
        ids, nrm = render_view(scene, root, yaw, tmp)
        img = recruit_post.compose(ids, nrm, tuple(light_world))
        path = os.path.join(OUT, f"recruit-3d-{name}.png")
        img.save(path)
        report["views"][name] = {"bbox": img.getbbox(),
                                 "body_px": img.getbbox()[3] - img.getbbox()[1]}
    root.rotation_euler = Euler((0, 0, 0))
    bpy.context.preferences.filepaths.save_version = 0   # no .blend1 backup
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "recruit-3d.blend"),
                                compress=True)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
