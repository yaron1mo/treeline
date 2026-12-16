using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // #161 (Yaroslav 2026-12-06): recruits are cannon fodder and take the direct way; special forces keep the smart
    // route (units.csv route_mode).
    public class RouteModeTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));

        // The shipped table with the recruit's route_mode set to 'mode' ("" = empty).
        static string UnitsWithRecruit(string mode)
        {
            string units = Data("units.csv").Replace("\r\n", "\n");
            Assert.IsTrue(units.Contains(",direct\n"), "the shipped recruit is direct");
            return units.Replace(",direct\n", "," + mode + "\n");
        }

        static Battle Make(string units, int seed = 3)
        {
            var field = new Field { Name = "t", Width = 120f, Height = 160f };
            var table = ObstacleTable.Parse(Data("obstacles.csv"));
            var b = new Battle(new NavGrid(field, table), UnitTable.Parse(units), 5000f, new VisionMap(field, table),
                ArmourTable.Parse(Data("armour.csv")), 100f, seed, BattleRules.Parse(Data("battle_rules.csv")));
            Assert.IsTrue(b.TryPlace("machine_gun", 60f, 90f, out _, out _));   // sees 30 m: the middle lane is defended
            return b;
        }

        sealed class Entry { public int Id, Wave; public RouteMode Mode; public List<int> Path; }

        // Runs one wave of 'count' units and notes each one's route as it enters.
        static List<Entry> RunWave(Battle b, string unit, int count)
        {
            var seen = new List<Entry>();
            var ids = new HashSet<int>();
            b.BeginWave();
            b.QueueWave(unit, count, 0f, 1f);
            if (b.Phase == BattlePhase.Preparation) b.StartRound();
            for (float t = 0f; t < 120f && b.Outcome == BattleOutcome.Ongoing; t += 0.05f)
            {
                b.Step(0.05f);
                foreach (var a in b.Attackers)
                    if (a.Def.Id == unit && a.Wave == b.WaveNumber && a.PathCells != null && ids.Add(a.Id))
                        seen.Add(new Entry { Id = a.Id, Wave = a.Wave, Mode = a.Mode, Path = new List<int>(a.PathCells) });
            }
            Assert.IsTrue(b.Outcome != BattleOutcome.Lost, "the line holds through the test");
            return seen;
        }

        // Wave 1 shows the gunner to the recruits; waves 2-5 are single recruits, so wave 6 is the first wave a
        // smart recruit (lag 5) would plan from what wave 1 saw.
        static List<Entry> UpToWave6(Battle b, out List<Entry> wave1)
        {
            wave1 = RunWave(b, "recruit", 12);
            for (int w = 2; w <= 5; w++) RunWave(b, "recruit", 1);
            return RunWave(b, "recruit", 20);
        }

        static bool NearTheGunner(List<int> path)
        {
            foreach (int cell in path)
            {
                float dx = (cell % 60 + 0.5f) * 2f - 60f, dy = (cell / 60 + 0.5f) * 2f - 90f;
                if (dx * dx + dy * dy <= 30f * 30f) return true;
            }
            return false;
        }

        [Test]
        public void TheShippedRouteModes_AreRead_AndAnUnknownOneIsAnError()
        {
            var units = UnitTable.Parse(Data("units.csv"));
            Assert.AreEqual(RouteStyle.Direct, units.Get("recruit").RouteStyle);
            Assert.AreEqual(RouteStyle.Smart, units.Get("special_forces").RouteStyle);
            Assert.AreEqual(RouteStyle.None, units.Get("regular").RouteStyle, "regulars stay as before");
            bool threw = false;
            try { UnitTable.Parse(UnitsWithRecruit("sneaky")); } catch (FormatException) { threw = true; }
            Assert.IsTrue(threw, "an unknown route_mode is an error");
        }

        [Test]
        public void DirectRecruits_WalkIntoAKnownDefendedLane_SmartSpecialForcesGoRound()
        {
            var b = Make(Data("units.csv"));
            RunWave(b, "recruit", 12);                 // wave 1: the gunner is seen
            RunWave(b, "special_forces", 1);           // wave 2: special forces lag 2, still know nothing

            // Wave 3: special forces know what wave 1 saw and go round the gunner.
            var sf = RunWave(b, "special_forces", 6);
            Assert.Greater(sf.Count, 0);
            foreach (var s in sf)
            {
                Assert.AreEqual(RouteMode.Evade, s.Mode);
                Assert.IsFalse(NearTheGunner(s.Path), "special forces keep out of the gunner's sight");
            }

            // Wave 6: recruits (lag 5) would know wave 1 too, but a direct recruit ignores it.
            RunWave(b, "recruit", 1);
            RunWave(b, "recruit", 1);
            var recruits = RunWave(b, "recruit", 20);
            Assert.AreEqual(20, recruits.Count);
            int intoTheLane = 0;
            foreach (var r in recruits)
            {
                Assert.AreEqual(RouteMode.Fastest, r.Mode, "a direct recruit never plans round the defence");
                if (NearTheGunner(r.Path)) intoTheLane++;
            }
            Assert.Greater(intoTheLane, 0, "some recruits walk straight into the gunner's lane");
        }

        [Test]
        public void DirectRecruits_KeepTheirRoute_AfterDefendersAreSeen()
        {
            // The same battle with recruits as before (empty route_mode): by wave 6 they have learnt and go round.
            var smart = UpToWave6(Make(UnitsWithRecruit("")), out _);
            foreach (var r in smart) Assert.IsTrue(r.Mode != RouteMode.Fastest, "a smart recruit of wave 6 knows the gunner");

            // Direct: wave 6 takes exactly the way wave 1 took from the same entry cell.
            var direct = UpToWave6(Make(Data("units.csv")), out var wave1);
            var firstWay = new Dictionary<int, List<int>>();
            foreach (var r in wave1) firstWay[r.Path[0]] = r.Path;
            int same = 0;
            foreach (var r in direct)
            {
                Assert.AreEqual(RouteMode.Fastest, r.Mode);
                if (!firstWay.TryGetValue(r.Path[0], out var before)) continue;
                Assert.AreEqual(string.Join(",", before), string.Join(",", r.Path), "the route from one entry cell never changes");
                same++;
            }
            Assert.Greater(same, 0, "some recruits of wave 6 entered where one of wave 1 did");
        }

        // Every attacker's place, hp and route mode at every step of seven waves, then the line damage.
        static string Trace(string units)
        {
            var b = Make(units, 7);
            var sb = new StringBuilder();
            for (int w = 1; w <= 7; w++)
            {
                b.BeginWave();
                b.QueueWave(w % 2 == 0 ? "special_forces" : "recruit", 4, 0f, 1f);
                if (b.Phase == BattlePhase.Preparation) b.StartRound();
                for (float t = 0f; t < 60f && b.Outcome == BattleOutcome.Ongoing; t += 0.05f)
                {
                    b.Step(0.05f);
                    foreach (var a in b.Attackers)
                        sb.Append(a.Id).Append(':').Append(a.X).Append(',').Append(a.Y).Append(',').Append(a.Hp).Append(a.Mode).Append(';');
                }
            }
            return sb.Append(b.LineDamage).ToString();
        }

        [Test]
        public void EmptyAndSmart_GiveTheSameBattle()
        {
            // route_mode empty is the battle as before; smart is the same code path (#161 step 2).
            Assert.AreEqual(Trace(UnitsWithRecruit("")), Trace(UnitsWithRecruit("smart")));
        }
    }
}
