using System.Linq;
using NUnit.Framework;
using Treeline.Render.Voxel;
using UnityEngine;

public class VoxelMeshTests
{
    static VoxelMeshPiece Piece(params VoxelMeshCell[] cells)
    {
        return new VoxelMeshPiece { Cells = cells, Rotation = new float[] { 1,0,0, 0,1,0, 0,0,1 } };
    }
    static VoxelMeshCell Cell(int x, int y, int z)
    {
        return new VoxelMeshCell { X = x, Y = y, Z = z, Color = 0xff808080 };
    }

    [Test] public void GreedyMeshMergesAFlatBlock()
    {
        var mesh = VoxelMeshBuilder.Build(new[] { Piece(Cell(0,0,0), Cell(1,0,0), Cell(0,1,0), Cell(1,1,0)) });
        Assert.AreEqual(24, mesh.vertexCount);
        Assert.AreEqual(36, mesh.triangles.Length);
        Object.DestroyImmediate(mesh);
    }

    [Test] public void OcclusionMakesAnInsideCornerDarker()
    {
        var mesh = VoxelMeshBuilder.Build(new[] { Piece(Cell(0,0,0), Cell(1,1,0), Cell(0,1,1)) });
        var colors = mesh.colors32;
        Assert.IsTrue(Enumerable.Range(0, colors.Length / 4).Any(i =>
            colors.Skip(i*4).Take(4).Select(c => c.r).Distinct().Count() > 1));
        Object.DestroyImmediate(mesh);
    }

    [Test] public void PieceTransformMovesTheMesh()
    {
        var piece = Piece(Cell(0,0,0)); piece.X = 5; piece.Y = 2;
        var mesh = VoxelMeshBuilder.Build(new[] { piece });
        Assert.AreEqual(new Vector3(5,2,0), mesh.bounds.center);
        Object.DestroyImmediate(mesh);
    }

    [Test] public void MeshPiecesIncludeTheWalkingLegOffset()
    {
        string recipe = "{\"shapes\":[{\"shape\":\"box\",\"part\":\"leg_l\",\"material\":\"camo\",\"position\":[0,2,0],\"size\":[4,4,4]}]}";
        var unit = new VoxelUnit(recipe);
        var cells = unit.MeshPieces(Mathf.PI * 0.5f)[0].Cells;
        Assert.IsTrue(cells.Any(cell => cell.OffsetZ > 1));
        var mesh = VoxelMeshBuilder.Build(unit, Mathf.PI * 0.5f);
        Assert.Greater(mesh.bounds.max.z, 2);
        Object.DestroyImmediate(mesh);
    }

    [Test] public void ExplosionKeepsTheGridForDetachedPieces()
    {
        string recipe = "{\"shapes\":[{\"shape\":\"box\",\"part\":\"torso\",\"material\":\"camo\",\"position\":[0,10,0],\"size\":[10,20,10]}]}";
        var unit = new VoxelUnit(recipe, 7);
        unit.Hit(HitKind.Explosion, 1);
        unit.Step(0.1f);
        foreach (var piece in unit.MeshPieces())
            Assert.AreEqual(piece.Cells.Length, piece.Cells.Select(c => new Vector3Int(c.X,c.Y,c.Z)).Distinct().Count());
        var mesh = VoxelMeshBuilder.Build(unit);
        Assert.Greater(mesh.vertexCount, 0);
        Object.DestroyImmediate(mesh);
    }
}
