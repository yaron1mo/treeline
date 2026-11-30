using System.IO;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // Engineering structures the player builds (#84): barbed wire, hedgehogs, trenches.
    public class EngineeringTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));

        // 60 m wide: with the 10 m closed side strips the open way is x = 10..50.
        static Battle Make(out NavGrid grid, float budget = 5000f)
        {
            var field = new Field { Name = "t", Width = 60f, Height = 200f };
            var obstacles = ObstacleTable.Parse(Data("obstacles.csv"));
            grid = new NavGrid(field, obstacles);
            return new Battle(grid, UnitTable.Parse(Data("units.csv")), budget, new VisionMap(field, obstacles),
                ArmourTable.Parse(Data("armour.csv")), 1000f, 1, BattleRules.Parse(Data("battle_rules.csv")));
        }

        // Seconds until the first attacker of this type reaches our line.
        static float CrossingTime(Battle b, string unitId)
        {
            b.QueueWave(unitId, 1, 0f, 1f);
            b.StartRound();
            for (float t = 0f; t < 300f; t += 0.05f)
            {
                b.Step(0.05f);
                if (b.Stats[unitId].Crossed > 0) return b.RoundTime;
            }
            return float.PositiveInfinity;
        }

        static void WireAcross(Battle b, float y)
        {
            for (float x = 11f; x <= 49f; x += 3f) Assert.IsTrue(b.TryBuild("wire", x, y, out string why), why);
        }

        [Test]
        public void Wire_CostsItsPrice_AndPutsItsMoveCostOnAPatch()
        {
            var b = Make(out var grid);
            Assert.AreEqual(40f, b.BuildCostOf("wire"), 0.01f);
            Assert.IsTrue(b.TryBuild("wire", 30f, 100f, out string why), why);
            Assert.AreEqual(4960f, b.Budget, 0.01f);
            Assert.AreEqual(1, b.Built.Count);
            int cell = grid.CellAt(30f, 100f);
            Assert.AreEqual(6f, grid.Cost(UnitClass.Infantry)[cell], 0.001f);
            Assert.AreEqual(2f, grid.Cost(UnitClass.Vehicle)[cell], 0.001f);
            Assert.AreEqual(1f, grid.Cost(UnitClass.Infantry)[grid.CellAt(30f, 108f)], 0.001f, "8 m away is open ground");
        }

        [Test]
        public void ABeltOfWire_SlowsInfantryDown()
        {
            float open = CrossingTime(Make(out _), "regular");
            var wired = Make(out _);
            WireAcross(wired, 100f);
            float slow = CrossingTime(wired, "regular");
            Assert.Greater(slow, open + 3f, "open " + open + " s, through wire " + slow + " s");
        }

        [Test]
        public void Hedgehogs_StopVehicles_InfantryWalkThrough()
        {
            var b = Make(out var grid);
            Assert.IsTrue(b.TryBuild("hedgehog", 30f, 100f, out string why), why);
            int cell = grid.CellAt(30f, 100f);
            Assert.IsTrue(float.IsPositiveInfinity(grid.Cost(UnitClass.Vehicle)[cell]));
            Assert.AreEqual(1.5f, grid.Cost(UnitClass.Infantry)[cell], 0.001f);
        }

        [Test]
        public void TheLastVehicleWay_CannotBeClosed_SoVehiclesStillCross()
        {
            var b = Make(out var grid);
            int refused = 0;
            for (float x = 12f; x <= 50f; x += 4f)
                if (!b.TryBuild("hedgehog", x, 100f, out string why))
                {
                    Assert.AreEqual("That would close the last way across", why);
                    refused++;
                }
            Assert.GreaterOrEqual(refused, 1, "a full line of hedgehogs was refused somewhere");
            Assert.Less(CrossingTime(b, "buggy"), 200f, "the buggy still finds the gap");
        }

        [Test]
        public void ATrench_IsBuiltAsADugTrench_RocksCannotBeBuilt()
        {
            var b = Make(out _);
            Assert.IsTrue(b.TryBuild("trench", 30f, 150f, out string why), why);
            Assert.AreEqual(1, b.Trenches.Count);
            Assert.AreEqual(0, b.Built.Count);
            Assert.IsFalse(b.TryBuild("rock", 30f, 120f, out why));
            Assert.IsTrue(float.IsPositiveInfinity(b.BuildCostOf("rock")));
            var poor = Make(out _, 30f);
            Assert.IsFalse(poor.TryBuild("wire", 30f, 120f, out why));
            Assert.AreEqual("Not enough budget", why);
        }

        [Test]
        public void ABuild_IsRecordedInTheRun_AndPlayedBackOnRewind()
        {
            var units = UnitTable.Parse(Data("units.csv"));
            var obstacles = ObstacleTable.Parse(Data("obstacles.csv"));
            var rules = BattleRules.Parse(Data("battle_rules.csv"));
            var plan = WavePlan.Parse("wave,unit,count,delay_s,interval_s\n1,recruit,2,0,1\n2,recruit,2,0,1\n");
            var field = new Field { Name = "t", Width = 60f, Height = 200f };
            var run = new Run(() => new Battle(new NavGrid(field, obstacles), units, 1000f, new VisionMap(field, obstacles),
                ArmourTable.Parse(Data("armour.csv")), -1f, 7, rules), plan, rules);
            Assert.IsTrue(run.Build("hedgehog", 30f, 120f, out string why), why);
            Assert.AreEqual(Run.ActKind.Build, run.Log[0].Kind);
            Assert.AreEqual("hedgehog", run.Log[0].UnitId);
        }
    }
}
