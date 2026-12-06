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
    }
}
