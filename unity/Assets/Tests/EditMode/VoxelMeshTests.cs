using NUnit.Framework;
using Treeline.Render.Voxel;
using UnityEngine;

namespace Treeline.Tests
{
    public class VoxelMeshTests
    {
        [Test]
        public void AdjacentVoxelsOfOneColorMakeSixFaces()
        {
            var piece = new VoxelUnit.PieceData { Voxels = new[] {
                new VoxelUnit.VoxelData { X = .25f, Color = 0xff112233 },
                new VoxelUnit.VoxelData { X = 1.25f, Color = 0xff112233 }
            }};
            var mesh = VoxelMesh.Build(piece);
            Assert.That(mesh.vertexCount, Is.EqualTo(24));
            Assert.That(mesh.triangles.Length, Is.EqualTo(36));
            Assert.That(mesh.bounds.min.x, Is.EqualTo(-.25f).Within(.001f));
            Assert.That(mesh.bounds.max.x, Is.EqualTo(1.75f).Within(.001f));
            Assert.That(mesh.colors32[0], Is.EqualTo(new Color32(0x33, 0x22, 0x11, 0xff)));
            Object.DestroyImmediate(mesh);
        }

        [Test]
        public void AdjacentVoxelsOfDifferentColorsKeepTheirColors()
        {
            var piece = new VoxelUnit.PieceData { Voxels = new[] {
                new VoxelUnit.VoxelData { Color = 0xff112233 },
                new VoxelUnit.VoxelData { X = 1, Color = 0xff445566 }
            }};
            var mesh = VoxelMesh.Build(piece);
            Assert.That(mesh.vertexCount, Is.EqualTo(40));
            Assert.That(mesh.triangles.Length, Is.EqualTo(60));
            Object.DestroyImmediate(mesh);
        }
    }
}
