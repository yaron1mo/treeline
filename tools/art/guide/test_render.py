"""Run with python tools/art/guide/test_render.py."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import trimesh

from block import tank
from render import camera, raster


class RenderTest(unittest.TestCase):
    def test_projection(self):
        for angle in [15, 40, 50, 60, 85]:
            for yaw in [0, 45, 90, 128]:
                m = camera(angle, yaw)
                np.testing.assert_allclose(m @ m.T, np.eye(3), atol=1e-12)
                depth = np.linalg.norm(m[1, :2])
                height = -m[1, 2]
                self.assertAlmostEqual(depth / height, np.tan(np.radians(angle)))
        self.assertAlmostEqual(camera(40, 90)[0, 1], -1)
        self.assertGreater(camera(40, 0)[1, 1], 0)
        self.assertLess(camera(40, 45)[0, 1], 0)

    def test_overlap(self):
        far = np.array([[0, 0, 1], [4, 0, 1], [0, 4, 1]])
        near = far + [1, 1, 2]
        for order in [[0, 1], [1, 0]]:
            im = raster(np.array([near, far])[order], np.array([200, 80])[order], 6)
            self.assertEqual(im[1, 1], 200)
            self.assertEqual(im[0, 1], 80)
            self.assertEqual(im[5, 5], 0)

    def test_size(self):
        with TemporaryDirectory() as folder:
            obj = Path(folder) / "model.obj"
            tank(obj)
            mesh = trimesh.load_scene(obj).to_mesh()
            np.testing.assert_allclose(mesh.extents, [3.3, 9.5, 2.4], atol=1e-6)


if __name__ == "__main__":
    unittest.main()
