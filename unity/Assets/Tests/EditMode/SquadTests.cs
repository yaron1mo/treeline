using System.IO;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // #153 (Yaroslav 2026-12-06): wave groups that take their own route, e.g. a special forces squad on one way and the
    // regulars on another.
    public class SquadTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));

        [Test]
        public void WavePlan_ReadsTheOptionalGroupColumn()
        {
            var plan = WavePlan.Parse("wave,unit,count,delay_s,interval_s,group,notes\n" +
                                      "1,special_forces,4,0,1,sf,\n1,regular,6,0,1,main,\n1,recruit,3,0,1,,\n");
            Assert.AreEqual("sf", plan.Groups[0].Squad);
            Assert.AreEqual("main", plan.Groups[1].Squad);
            Assert.IsNull(plan.Groups[2].Squad, "empty = no squad, as before");

            var old = WavePlan.Parse("wave,unit,count,delay_s,interval_s\n1,recruit,3,0,1\n");
            Assert.IsNull(old.Groups[0].Squad, "a file without the column still reads");
        }

        static Field ForestBelts() =>
            FieldParser.Parse(File.ReadAllText(Path.Combine(Application.dataPath, "Resources", "Fields", "forest-belts.json")));

        internal static Battle Make(Field field, int seed = 3)
        {
            var table = ObstacleTable.Parse(Data("obstacles.csv"));
            return new Battle(new NavGrid(field, table), UnitTable.Parse(Data("units.csv")), 5000f, new VisionMap(field, table),
                ArmourTable.Parse(Data("armour.csv")), 1000f, seed, BattleRules.Parse(Data("battle_rules.csv")));
        }

        [Test]
        public void ASquad_EntersAtOnePoint_AndFollowsOneLane()
        {
            // Forest belts has two entry points: alone, eight units would use both; as one squad they all take one.
            for (int seed = 1; seed <= 4; seed++)
            {
                var b = Make(ForestBelts(), seed);
                b.BeginWave();
                Assert.IsTrue(b.QueueWave("special_forces", 4, 0f, 0.5f, "sf"));
                Assert.IsTrue(b.QueueWave("regular", 4, 0f, 0.5f, "sf"));
                b.StartRound();
                for (int i = 0; i < 80 && b.Attackers.Count < 8; i++) b.Step(0.05f);
                Assert.AreEqual(8, b.Attackers.Count);
                var lead = b.Attackers[0];
                foreach (var a in b.Attackers)
                {
                    Assert.AreEqual("sf", a.SquadName);
                    Assert.AreEqual(lead.Mode, a.Mode, "one route mode");
                    Assert.AreEqual(lead.PathCells.Count, a.PathCells.Count, "one lane");
                    for (int k = 0; k < a.PathCells.Count; k++) Assert.AreEqual(lead.PathCells[k], a.PathCells[k], "one lane");
                }
            }
        }

        [Test]
        public void TheShippedWaves_StillRead()
        {
            var plan = WavePlan.Parse(Data("waves.csv"));
            Assert.Greater(plan.WaveCount, 0);
        }
    }
}
