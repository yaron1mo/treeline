using System;
using System.Linq;
using System.Collections;
using System.Reflection;
using System.IO;
using NUnit.Framework;
using Treeline.Render.Voxel;
using UnityEngine;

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

    [Test] public void CavitiesStayInsideAndKeepBone()
    {
        string torso = Shape.Replace("cloth", "camo").Replace("[4,4,4]", "[20,20,20]");
        string bone = Shape.Replace("cloth", "bone").Replace("[4,4,4]", "[2,2,2]");
        string recipe = "{\"shapes\":[" + torso + "," + bone + "]}";
        var attacker = new VoxelUnit(recipe);
        var defender = new VoxelUnit(recipe, defender: true);
        Assert.Less(BodyVoxels(attacker).Cast<object>().Count(), BodyVoxels(defender).Cast<object>().Count());
        Assert.AreEqual(0xFFB7C4C5u, BodyColor(attacker, 0, 0, 0));
        Assert.AreEqual(BodyColor(defender, 9, 0, 0), BodyColor(attacker, 9, 0, 0));
    }

    [Test] public void HeadHitLeavesPartOfTheSkull()
    {
        string head = Shape.Replace("torso", "head").Replace("cloth", "skin")
            .Replace("[0,0,0]", "[0,30,0]").Replace("[4,4,4]", "[14,14,14]");
        string skull = Shape.Replace("torso", "head").Replace("cloth", "bone")
            .Replace("[0,0,0]", "[0,30,0]").Replace("[4,4,4]", "[4,8,4]");
        var unit = new VoxelUnit("{\"shapes\":[" + head + "," + skull + "]}");
        unit.Hit(HitKind.SniperHead, 1);
        Assert.AreEqual(0xFFB7C4C5u, BodyColor(unit, 0, 26, 0));
        Assert.Throws<Exception>(() => BodyColor(unit, 0, 32, 0));
    }

    [TestCase("recruit")]
    [TestCase("fat-pig")]
    public void FirstRecipesContainLayersAndFourRibPairs(string name)
    {
        string recipe = File.ReadAllText(Path.Combine(Application.dataPath, "Data/Voxel/" + name + ".json"));
        var attacker = new VoxelUnit(recipe);
        var defender = new VoxelUnit(recipe, defender: true);
        var voxels = BodyVoxels(attacker).Cast<object>().ToArray();
        Assert.Less(voxels.Length, BodyVoxels(defender).Cast<object>().Count(), "Cavities");
        foreach (int y in new[] { 12, 15, 18, 21 })
        {
            Assert.IsTrue(voxels.Any(v => BoneAt(v, y, -1)), "Left rib at " + y);
            Assert.IsTrue(voxels.Any(v => BoneAt(v, y, 1)), "Right rib at " + y);
        }
        uint[] flesh = { 0xFF222D29, 0xFF657D81, 0xFF607D6D, 0xFF40574B };
        Assert.IsTrue(flesh.All(c => voxels.Any(v => (uint)v.GetType().GetField("Color").GetValue(v) == c)));
        Assert.AreEqual(0xFFB7C4C5u, BodyColor(attacker, 0, 30, 0), "Skull");
    }

    static bool BoneAt(object voxel, int y, int side)
    {
        Type type = voxel.GetType();
        return (uint)type.GetField("Color").GetValue(voxel) == 0xFFB7C4C5u &&
            (float)type.GetField("Y").GetValue(voxel) == y &&
            (float)type.GetField("X").GetValue(voxel) * side > 1;
    }

    static IEnumerable BodyVoxels(VoxelUnit unit)
    {
        var flags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        object body = typeof(VoxelUnit).GetField("body", flags).GetValue(unit);
        return (IEnumerable)body.GetType().GetField("V", flags).GetValue(body);
    }

    static uint BodyColor(VoxelUnit unit, int x, int y, int z)
    {
        foreach (object voxel in BodyVoxels(unit))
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
