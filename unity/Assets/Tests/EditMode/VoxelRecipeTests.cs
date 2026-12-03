using System;
using System.Linq;
using System.Collections;
using System.Reflection;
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
    [Test] public void RecipeSupportsAllHitsAndProtectsDefenders()
    {
        string recipe = "{\"shapes\":[" + Shape.Replace("cloth", "camo") + "]}";
        foreach (HitKind kind in Enum.GetValues(typeof(HitKind)))
        {
            var attacker = new VoxelUnit(recipe);
            attacker.Hit(kind, 1);
            Assert.IsTrue(attacker.Dead, kind.ToString());
            attacker.Step(0.1f);
            var defender = new VoxelUnit(recipe, defender: true);
            defender.Hit(kind, 1);
            Assert.IsFalse(defender.Dead, kind.ToString());
        }
    }

    [Test] public void HelmetDoesNotHideTheBodySurface()
    {
        string torso = Shape.Replace("cloth", "camo").Replace("[4,4,4]", "[10,10,10]");
        string helmet = Shape.Replace("torso", "helmet").Replace("cloth", "helmet")
            .Replace("[0,0,0]", "[7,0,0]").Replace("[4,4,4]", "[4,10,10]");
        var plain = new VoxelUnit("{\"shapes\":[" + torso + "]}");
        var covered = new VoxelUnit("{\"shapes\":[" + torso + "," + helmet + "]}");
        Assert.AreEqual(BodyColor(plain, 4, 0, 0), BodyColor(covered, 4, 0, 0));
    }

    static uint BodyColor(VoxelUnit unit, int x, int y, int z)
    {
        var flags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        object body = typeof(VoxelUnit).GetField("body", flags).GetValue(unit);
        var voxels = (IEnumerable)body.GetType().GetField("V", flags).GetValue(body);
        foreach (object voxel in voxels)
        {
            Type type = voxel.GetType();
            if ((float)type.GetField("X").GetValue(voxel) == x &&
                (float)type.GetField("Y").GetValue(voxel) == y &&
                (float)type.GetField("Z").GetValue(voxel) == z)
                return (uint)type.GetField("Color").GetValue(voxel);
        }
        throw new Exception("Body voxel not found.");
    }
}
