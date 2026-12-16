using System.Collections.Generic;
using System.IO;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // #153 (Yaroslav 2026-12-06): each squad type moves its own way (units.csv squad_style).
    public class SquadStyleTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));

        static Battle Make(Field field, string extraRules = "", int seed = 3)
        {
            var table = ObstacleTable.Parse(Data("obstacles.csv"));
            return new Battle(new NavGrid(field, table), UnitTable.Parse(Data("units.csv")), 50000f, new VisionMap(field, table),
                ArmourTable.Parse(Data("armour.csv")), 1000f, seed, BattleRules.Parse(Data("battle_rules.csv") + extraRules));
        }

        // Open ground, one entry point in the middle of the top edge.
        static Field Open(float width = 120f, float height = 400f)
        {
            var f = new Field { Name = "open", Width = width, Height = height };
            f.Spawns.Add(width / 2f);
            return f;
        }

        static List<Attacker> Of(Battle b, string unit)
        {
            var list = new List<Attacker>();
            foreach (var a in b.Attackers) if (a.Alive && a.Def.Id == unit) list.Add(a);
            return list;
        }

        [Test]
        public void TheShippedStyles_AreRead()
        {
            var units = UnitTable.Parse(Data("units.csv"));
            Assert.AreEqual(SquadStyle.Column, units.Get("special_forces").SquadStyle);
            Assert.AreEqual(SquadStyle.None, units.Get("old_tank").SquadStyle, "vehicles: as before");
            bool threw = false;
            try { UnitTable.Parse("id,side,squad_style\nx,attack,swarm\n"); } catch (System.FormatException) { threw = true; }
            Assert.IsTrue(threw, "an unknown style is an error, not silently ignored");
        }

        // ---- column (special forces) ----

        [Test]
        public void Column_KeepsTheSpacing_OneBehindAnother()
        {
            // Six special forces sent 0.1 s apart would walk inside each other; the column spaces them out.
            var b = Make(Open());
            b.BeginWave();
            b.QueueWave("special_forces", 6, 0f, 0.1f, "sf");
            b.StartRound();
            float spacing = BattleRules.Parse(Data("battle_rules.csv")).ColumnSpacingM;
            for (float t = 0f; t < 12f; t += 0.05f)
            {
                b.Step(0.05f);
                var sf = Of(b, "special_forces");
                foreach (var a in sf) Assert.AreEqual(SquadStyle.Column, a.Style);
                // Once two have left the entry point, they are never closer than the spacing (less one step's walk).
                for (int i = 0; i < sf.Count; i++)
                    for (int j = i + 1; j < sf.Count; j++)
                    {
                        if (sf[i].Y < spacing + 2f || sf[j].Y < spacing + 2f) continue;
                        float dx = sf[i].X - sf[j].X, dy = sf[i].Y - sf[j].Y;
                        Assert.GreaterOrEqual((float)System.Math.Sqrt(dx * dx + dy * dy), spacing - 1.5f, "t " + t);
                    }
            }
            var all = Of(b, "special_forces");
            Assert.AreEqual(6, all.Count);
            float minX = float.MaxValue, maxX = float.MinValue;
            foreach (var a in all) { minX = System.Math.Min(minX, a.X); maxX = System.Math.Max(maxX, a.X); }
            Assert.Less(maxX - minX, 3f, "one behind another, on the route itself");
        }

        // How far one unit walks down open ground in 5 s.
        static float Walked(string unit, string rules)
        {
            var b = Make(Open(), rules);
            b.BeginWave();
            b.QueueWave(unit, 1, 0f, 1f);
            b.StartRound();
            for (float t = 0f; t < 5f; t += 0.05f) b.Step(0.05f);
            return b.Attackers[0].Y;
        }

        [Test]
        public void Column_IsALittleFaster()
        {
            float off = Walked("special_forces", "squad_styles,FALSE,test\n"), on = Walked("special_forces", "");
            float mult = BattleRules.Parse(Data("battle_rules.csv")).ColumnSpeedMult;
            Assert.AreEqual(mult, on / off, 0.03f, "on " + on + " m, off " + off + " m");
        }
        // ---- herd (recruits) ----

        // Twelve recruits sent 1 s apart, 15 s later: how wide (across the route) and how long (along it) the group is.
        static void Herd(string rules, out float wide, out float longSpan, out int jostled)
        {
            var b = Make(Open(), rules);
            b.BeginWave();
            b.QueueWave("recruit", 12, 0f, 1f, "r");
            b.StartRound();
            var firstOffset = new Dictionary<int, float>();
            var moved = new HashSet<int>();
            for (float t = 0f; t < 15f; t += 0.05f)
            {
                b.Step(0.05f);
                foreach (var a in b.Attackers)
                {
                    if (!firstOffset.ContainsKey(a.Id)) firstOffset[a.Id] = a.Offset;
                    else if (firstOffset[a.Id] != a.Offset) moved.Add(a.Id);
                }
            }
            var all = Of(b, "recruit");
            Assert.AreEqual(12, all.Count);
            float minX = float.MaxValue, maxX = float.MinValue, minY = float.MaxValue, maxY = float.MinValue;
            foreach (var a in all)
            {
                minX = System.Math.Min(minX, a.X); maxX = System.Math.Max(maxX, a.X);
                minY = System.Math.Min(minY, a.Y); maxY = System.Math.Max(maxY, a.Y);
            }
            jostled = moved.Count;
            wide = maxX - minX;
            longSpan = maxY - minY;
        }

        [Test]
        public void Herd_IsALooseJostlingClump()
        {
            Herd("squad_styles,FALSE,test\n", out float wideOff, out float longOff, out _);
            Herd("", out float wide, out float longSpan, out int jostled);
            float r = BattleRules.Parse(Data("battle_rules.csv")).HerdRadiusPerUnitM * 12f;
            // No clean line: spread across the route well beyond the column's jitter, within the clump's radius.
            Assert.Greater(wide, 1.5f * wideOff, "across: " + wide + " m (as before " + wideOff + " m)");
            Assert.LessOrEqual(wide, 2f * r + 1f);
            // A clump, not a file: much shorter along the route than the same recruits without the style.
            Assert.Less(longSpan, longOff * 0.6f, "along: " + longSpan + " m (as before " + longOff + " m)");
            Assert.AreEqual(12, jostled, "every member picks new places in the clump");
        }

        // ---- bounding (regulars) ----

        // Six regulars on open ground with nobody to fight, as positions over 15 s.
        static string Track(string rules)
        {
            var b = Make(Open(), rules);
            b.BeginWave();
            b.QueueWave("regular", 6, 0f, 0.5f, "reg");
            b.StartRound();
            var sb = new System.Text.StringBuilder();
            for (float t = 0f; t < 15f; t += 0.05f)
            {
                b.Step(0.05f);
                foreach (var a in b.Attackers) { Assert.IsFalse(a.Holding); sb.Append(a.X.ToString("F3")).Append(',').Append(a.Y.ToString("F3")).Append(';'); }
            }
            return sb.ToString();
        }

        [Test]
        public void Bounding_OutOfContact_MovesAsBefore()
        {
            Assert.AreEqual(Track("squad_styles,FALSE,test\n"), Track(""), "nobody to fight: no bounding");
        }

        // Eight regulars walk at two machine guns; returns how often the running half changed, and checks every step
        // that while anyone holds, the ones moving all belong to one half.
        static int Bounds(Battle b, out bool sawCover, VisionMap vision = null)
        {
            b.BeginWave();
            b.QueueWave("regular", 8, 0f, 0.3f, "reg");
            b.StartRound();
            int swaps = 0, lastHalf = -1;
            sawCover = false;
            for (float t = 0f; t < 60f && b.Outcome == BattleOutcome.Ongoing; t += 0.05f)
            {
                b.Step(0.05f);
                bool anyHolding = false;
                int runningHalf = -1;
                foreach (var a in b.Attackers)
                {
                    if (!a.Alive || a.Def.Id != "regular") continue;
                    Assert.AreEqual(SquadStyle.Bounding, a.Style);
                    if (a.Holding)
                    {
                        anyHolding = true;
                        if (vision != null && vision.InsideCoverAt(a.X, a.Y)) sawCover = true;
                    }
                }
                if (!anyHolding) continue;
                foreach (var a in b.Attackers)
                {
                    if (!a.Alive || a.Def.Id != "regular" || a.Holding) continue;
                    if (runningHalf < 0) runningHalf = a.BoundHalf;
                    Assert.AreEqual(runningHalf, a.BoundHalf, "t " + t + ": both halves running at once");
                }
                if (runningHalf >= 0 && runningHalf != lastHalf) { if (lastHalf >= 0) swaps++; lastHalf = runningHalf; }
            }
            return swaps;
        }

        static void Guns(Battle b, float y)
        {
            Assert.IsTrue(b.TryPlace("machine_gun", 45f, y, out _, out _));
            Assert.IsTrue(b.TryPlace("machine_gun", 75f, y, out _, out _));
        }

        [Test]
        public void Bounding_InContact_TheHalvesTakeTurns()
        {
            var b = Make(Open());
            Guns(b, 380f);
            int swaps = Bounds(b, out _);
            Assert.GreaterOrEqual(swaps, 2, "one half runs, then the other, then the first again");
        }

        [Test]
        public void Bounding_ARunnerThatIsHit_DropsIntoNearbyCover()
        {
            // A tree belt along the route, a few metres to its right: hit runners dash into it and wait there.
            var field = Open();
            field.Features.Add(new Feature { Type = "belt", Poly = new[] { new Pt(66, 200), new Pt(72, 200), new Pt(72, 370), new Pt(66, 370) } });
            var table = ObstacleTable.Parse(Data("obstacles.csv"));
            var vision = new VisionMap(field, table);
            var b = new Battle(new NavGrid(field, table), UnitTable.Parse(Data("units.csv")), 50000f, vision,
                ArmourTable.Parse(Data("armour.csv")), 1000f, 3, BattleRules.Parse(Data("battle_rules.csv")));
            Guns(b, 390f);
            Bounds(b, out bool sawCover, vision);
            Assert.IsTrue(sawCover, "a regular held in the belt");
        }
    }
}
