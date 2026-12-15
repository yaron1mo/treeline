"""Make a temporary OBJ for the old_tank guide. Use metres."""
import numpy as np
import trimesh


def tank(path):
    parts = []

    def add(mesh, position):
        parts.append(mesh.apply_translation(position))

    def box(x, y, z, w, d, h):
        add(trimesh.creation.box(extents=[w, d, h]), [x, y, z])

    def drum(x, y, z, radius, length, axis=2):
        mesh = trimesh.creation.cylinder(radius=radius, height=length, sections=20)
        if axis != 2:
            mesh.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], np.eye(3)[axis]))
        add(mesh, [x, y, z])

    # The long axis points south. The centre of the base is (0, 0, 0).
    box(0, 0, .87, 2.45, 6.38, .98)
    for sign in (-1, 1):
        x = sign * 1.32
        box(x, 0, .55, .55, 6.26, 1.1)
        box(x, 0, 1.19, .66, 6.5, .22)
        for y in np.linspace(-2.44, 2.44, 5):
            drum(x, y, .54, .48, .64, 0)
        box(x, .12, 1.44, .54, 4.52, .28)
        drum(x, -.1, 1.65, .115, 3.32, 1)
    drum(0, -2.72, 1.64, .31, 2.77, 0)
    drum(0, 2.46, 1.48, .55, .24)
    drum(0, .38, 1.47, 1.08, .28)
    dome = trimesh.creation.icosphere(subdivisions=2)
    dome.vertices *= (1.22, 1.37, .76)
    add(dome, [0, .38, 1.54])
    drum(.42, .42, 2.25, .38, .15)
    for y in (-.37, -.04):
        for x in (-.96, .96):
            box(x, y, 2, .09, .1, .73)
        box(0, y, 2.36, 2.02, .1, .08)
    drum(0, 1.67, 1.85, .32, .58, 1)
    drum(0, 4, 1.85, .145, 4.4, 1)
    drum(0, 6.07, 1.85, .19, .36, 1)
    trimesh.util.concatenate(parts).export(path)
