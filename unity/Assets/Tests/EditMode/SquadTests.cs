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

        // Where the lane crosses the middle of the field (y = half the depth), x in metres.
        static float XAtMiddle(Attacker a, float depth)
        {
            foreach (int c in a.PathCells)
                if ((c / 100 + 0.5f) * NavGrid.CellSize >= depth / 2f) return (c % 100 + 0.5f) * NavGrid.CellSize;
            return float.NaN;
        }

        static Attacker FirstOfSquad(Battle b, string name)
        {
            foreach (var a in b.Attackers) if (a.SquadName == name) return a;
            return null;
        }

        [Test]
        public void TwoSquadsOfOneWave_OnForestBelts_TakeDifferentLanes()
        {
            // Yaroslav: four special forces together on one way, the regulars on another. Forest belts is 200 m wide
            // (100 cells) and 400 m deep; at its middle the two lanes must be well apart.
            for (int seed = 1; seed <= 8; seed++)
            {
                var b = Make(ForestBelts(), seed);
                b.BeginWave();
                b.QueueWave("special_forces", 4, 0f, 0.5f, "sf");
                b.QueueWave("regular", 6, 0f, 0.5f, "main");
                b.StartRound();
                for (int i = 0; i < 80 && b.Attackers.Count < 10; i++) b.Step(0.05f);
                float sf = XAtMiddle(FirstOfSquad(b, "sf"), 400f), main = XAtMiddle(FirstOfSquad(b, "main"), 400f);
                Assert.Greater(System.Math.Abs(sf - main), 40f, "seed " + seed + ": lanes at x " + sf + " and " + main);
            }
        }

        [Test]
        public void OnAFieldWithOneWay_TwoSquadsShareIt()
        {
            // A river across the field with one ford: vehicles have one way, and the extra cost never closes it.
            var field = new Field { Name = "ford", Width = 100f, Height = 120f };
            field.Features.Add(new Feature { Type = "river", Width = 6f, Line = new[] { new Pt(-5, 60), new Pt(105, 60) } });
            field.Features.Add(new Feature { Type = "ford", Poly = new[] { new Pt(44, 54), new Pt(56, 54), new Pt(56, 66), new Pt(44, 66) } });
            var b = Make(field);
            b.BeginWave();
            b.QueueWave("motorbike", 3, 0f, 1f, "a");
            b.QueueWave("motorbike", 3, 0f, 1f, "b");
            b.StartRound();
            for (int i = 0; i < 80 && b.Attackers.Count < 6; i++) b.Step(0.05f);
            Assert.AreEqual(6, b.Attackers.Count);
            foreach (var a in b.Attackers)
            {
                Assert.IsFalse(a.Stuck);
                bool viaFord = false;
                foreach (int c in a.PathCells)
                {
                    float x = (c % 50 + 0.5f) * NavGrid.CellSize, y = (c / 50 + 0.5f) * NavGrid.CellSize;
                    if (y > 56f && y < 64f && x > 42f && x < 58f) viaFord = true;
                }
                Assert.IsTrue(viaFord, "squad " + a.SquadName + " crosses at the ford");
            }
            for (float t = 0f; t < 120f && b.Outcome == BattleOutcome.Ongoing; t += 0.05f) b.Step(0.05f);
            Assert.AreEqual(6, b.Stats["motorbike"].Crossed, "both squads get through the one ford");
        }

        // Two waves on Forest belts with a small defence; a fingerprint of every step (positions, hp, outcome).
        internal static string Fingerprint(string wavesCsv, int seed)
        {
            var plan = WavePlan.Parse(wavesCsv);
            var b = Make(ForestBelts(), seed);
            b.TryPlace("rifle_squad", 60f, 300f, out _, out _);
            b.TryPlace("rifle_squad", 140f, 300f, out _, out _);
            var sb = new System.Text.StringBuilder();
            for (int w = 1; w <= plan.WaveCount && b.Outcome != BattleOutcome.Lost; w++)
            {
                plan.Queue(b, w);
                b.StartRound();
                for (int i = 0; i < 1200 && b.Phase == BattlePhase.Round; i++)
                {
                    b.Step(0.05f);
                    if (i % 20 != 0) continue;
                    foreach (var a in b.Attackers)
                        sb.Append(a.Id).Append(':').Append(a.X.ToString("F3")).Append(',').Append(a.Y.ToString("F3"))
                          .Append(',').Append(a.Hp.ToString("F2")).Append(',').Append(a.Mode).Append(';');
                    sb.Append('|').Append(b.LineDamage.ToString("F2")).Append('\n');
                }
            }
            return sb.ToString();
        }

        const string OldWaves = "wave,unit,count,delay_s,interval_s,notes\n" +
                                "1,recruit,6,0,1,\n1,special_forces,3,2,1,\n2,regular,5,0,1,\n2,buggy,2,3,2.5,\n";

        [Test]
        public void AWaveWithoutGroup_BehavesExactlyAsBefore()
        {
            // The same waves with an empty group column (as make_waves.py groups=none writes them) and without the
            // column: the same battle step by step for the same seed. No squad = no extra random draws, no lane cost.
            const string withEmptyColumn = "wave,unit,count,delay_s,interval_s,group,notes\n" +
                                           "1,recruit,6,0,1,,\n1,special_forces,3,2,1,,\n2,regular,5,0,1,,\n2,buggy,2,3,2.5,,\n";
            for (int seed = 1; seed <= 3; seed++)
            {
                string old = Fingerprint(OldWaves, seed);
                Assert.Greater(old.Length, 1000, "the battle ran");
                Assert.AreEqual(old, Fingerprint(withEmptyColumn, seed), "seed " + seed);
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
