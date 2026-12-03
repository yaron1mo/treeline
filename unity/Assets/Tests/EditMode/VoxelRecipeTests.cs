using System;
using System.Linq;
using NUnit.Framework;
using Treeline.Render.Voxel;

public class VoxelRecipeTests
{
    const string Shape = "{\"shape\":\"box\",\"part\":\"torso\",\"material\":\"cloth\",\"position\":[0,0,0],\"size\":[4,4,4]}";
    [Test] public void LaterShapesReplaceEarlierVoxels()
    {
        var shapes = VoxelRecipe.Parse("{\"shapes\":[" + Shape + "," + Shape.Replace("cloth", "skin") + "]}");
        var voxels = VoxelRecipe.Rasterize(shapes);
        Assert.AreEqual(64, voxels.Count);
        Assert.IsTrue(voxels.All(v => v.Material == "skin"));
    }
    [Test] public void ShellHasAnOpenBottom()
    {
        string shape = Shape.Replace("[4,4,4]", "[6,6,6],\"shell\":1,\"openBottom\":true");
        var voxels = VoxelRecipe.Rasterize(VoxelRecipe.Parse("{\"shapes\":[" + shape + "]}"));
        Assert.IsFalse(voxels.Any(v => v.X == 0 && v.Y == -3 && v.Z == 0));
        Assert.IsTrue(voxels.Any(v => v.X == 0 && v.Y == 2 && v.Z == 0));
    }
    [Test] public void UnknownShapeIsRejected()
    {
        Assert.Throws<FormatException>(() => VoxelRecipe.Parse("{\"shapes\":[" + Shape.Replace("box", "cone") + "]}"));
    }
}
