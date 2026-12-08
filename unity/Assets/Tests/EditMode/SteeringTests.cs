using System;
using System.Collections.Generic;
using System.IO;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // #90: attackers keep off the map edge and obstacle contours (route cost), turn with a limited rate (smooth
    // steering), and a wire strip turned 35° down the field funnels them along it to the gap.
    public class SteeringTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));

        // 100 m wide: with the 10 m closed side strips the open way is x = 10..90.
        static Battle Make(float[] spawns, Action<BattleRules> change = null, int seed = 1) => Make(spawns, out _, change, seed);

        static Battle Make(float[] spawns, out NavGrid grid, Action<BattleRules> change = null, int seed = 1)
        {
            var field = new Field { Name = "t", Width = 100f, Height = 300f };
            if (spawns != null) field.Spawns.AddRange(spawns);
            var obstacles = ObstacleTable.Parse(Data("obstacles.csv"));
            var rules = BattleRules.Parse(Data("battle_rules.csv"));
            change?.Invoke(rules);
            grid = new NavGrid(field, obstacles);
            return new Battle(grid, UnitTable.Parse(Data("units.csv")), 5000f,
                new VisionMap(field, obstacles), ArmourTable.Parse(Data("armour.csv")), 1000f, seed, rules);
        }

        // Share of the time attackers of this type spend within 'nearM' of a closed side strip, until all have crossed.
        static float ShareNearEdge(Battle b, string unitId, int count, float nearM)
        {
            b.QueueWave(unitId, count, 0f, 1f);
            b.StartRound();
            int near = 0, all = 0;
            for (float t = 0f; t < 300f && b.Outcome == BattleOutcome.Ongoing; t += 0.05f)
            {
                b.Step(0.05f);
                foreach (var a in b.Attackers)
                {
                    if (!a.Alive) continue;
                    all++;
                    if (a.X < 10f + nearM || a.X > 90f - nearM) near++;
                }
            }
            Assert.Greater(all, 0);
            return (float)near / all;
        }

        [Test]
        public void OnAnOpenField_AUnitEnteringAtTheEdge_DoesNotFollowIt()
        {
            // Recruits without their herd style (#153): the herd's side offsets would blur the route under test.
            float with = ShareNearEdge(Make(new[] { 12f }, r => r.SquadStyles = false), "recruit", 5, 4f);
            float without = ShareNearEdge(Make(new[] { 12f }, r => { r.EdgeAvoidM = 0f; r.SquadStyles = false; }), "recruit", 5, 4f);
            Assert.Greater(without, 0.8f, "without the edge cost the route runs down the edge: " + without);
            Assert.Less(with, 0.15f, "with the edge cost it moves away from the edge: " + with);
        }

        [Test]
        public void Vehicles_KeepOffTheEdge_Too()
        {
            float with = ShareNearEdge(Make(new[] { 14f }), "buggy", 3, 4f);
            Assert.Less(with, 0.15f, "buggy near the edge " + with);
        }

        [Test]
        public void ARouteCost_IsHigherNextToABlockedCell_AndZeroFarAway()
        {
            var field = new Field { Name = "t", Width = 100f, Height = 100f };
            var grid = new NavGrid(field, ObstacleTable.Parse(Data("obstacles.csv")));
            grid.BlockEdges(10f);
            var p = grid.AvoidPenalty(grid.Cost(UnitClass.Infantry), 8f, 1.5f);
            Assert.AreEqual(0f, p[grid.CellAt(9f, 50f)], 0.001f, "a closed cell stays as it is (blocked)");
            Assert.Greater(p[grid.CellAt(11f, 50f)], 1f, "next to the strip");
            Assert.Greater(p[grid.CellAt(11f, 50f)], p[grid.CellAt(15f, 50f)]);
            Assert.AreEqual(0f, p[grid.CellAt(50f, 50f)], 0.001f, "the middle of the field");
        }

        [Test]
        public void ATurnLimitedVehicle_TurnsSmoothly_AndNeverStandsOnBlockedGround()
        {
            // A row of hedgehogs across the middle with one gap on the right: the buggy has to turn to reach it.
            var b = Make(new[] { 30f }, out var grid);
            for (float x = 11f; x <= 70f; x += 3.5f) b.TryBuild("hedgehog", x, 150f, 0f, out _);
            var units = UnitTable.Parse(Data("units.csv"));
            float limit = units.Get("buggy").MaxTurnDegPerS * (float)Math.PI / 180f;
            Assert.Greater(limit, 0f);
            b.QueueWave("buggy", 1, 0f, 1f);
            b.StartRound();
            const float dt = 0.05f;
            float? last = null;
            int steps = 0, sharp = 0;
            for (float t = 0f; t < 200f && b.Outcome == BattleOutcome.Ongoing; t += dt)
            {
                b.Step(dt);
                if (b.Attackers.Count == 0 || !b.Attackers[0].Alive) { last = null; continue; }
                var a = b.Attackers[0];
                Assert.IsFalse(float.IsPositiveInfinity(grid.CostFor(UnitClass.Vehicle, 0f)[grid.CellAt(a.X, a.Y)]),
                    "the buggy stands on ground it cannot cross at " + a.X + ", " + a.Y);
                if (last.HasValue)
                {
                    float d = Math.Abs(a.Heading - last.Value);
                    if (d > Math.PI) d = (float)(2 * Math.PI) - d;
                    steps++;
                    if (d > limit * dt + 1e-3f) sharp++;
                }
                last = a.Heading;
            }
            Assert.AreEqual(1, b.Stats["buggy"].Crossed, "the buggy found the gap");
            Assert.Greater(steps, 50);
            // Only the safety moves turn faster (put back on the route after a too-wide turn, or a step that would touch
            // blocked ground).
            Assert.LessOrEqual(sharp, steps / 20, "turns faster than its limit in " + sharp + " of " + steps + " steps");
        }

        // The x where the first attacker of the wave passes y = atY.
        static List<float> CrossXs(Battle b, string unitId, int count, float atY)
        {
            b.QueueWave(unitId, count, 0f, 1.5f);
            b.StartRound();
            var xs = new List<float>();
            var done = new HashSet<int>();
            for (float t = 0f; t < 300f && b.Outcome == BattleOutcome.Ongoing; t += 0.05f)
            {
                b.Step(0.05f);
                foreach (var a in b.Attackers)
                    if (a.Alive && a.Y >= atY && done.Add(a.Id)) xs.Add(a.X);
            }
            return xs;
        }

        [Test]
        public void AWireStripAt35Degrees_FunnelsAttackersAlongItToTheGap()
        {
            // Wire from the left strip edge down to the right at 35°, leaving a gap at the right end (x about 78..90).
            float a = 35f * (float)Math.PI / 180f, cos = (float)Math.Cos(a), sin = (float)Math.Sin(a);
            var wired = Make(new[] { 50f });
            for (int k = 0; k < 20; k++)
            {
                float x = 12f + k * 5.5f * cos, y = 100f + k * 5.5f * sin;
                if (x > 74f) break;
                Assert.IsTrue(wired.TryBuild("wire", x, y, 35f, out string why), why);
            }
            var xs = CrossXs(wired, "recruit", 6, 170f);
            var open = CrossXs(Make(new[] { 50f }), "recruit", 6, 170f);
            Assert.AreEqual(6, xs.Count);
            float meanWired = 0f, meanOpen = 0f;
            foreach (var x in xs) meanWired += x / xs.Count;
            foreach (var x in open) meanOpen += x / open.Count;
            Assert.Less(meanOpen, 56f, "on open ground they go straight down: " + meanOpen);
            Assert.Greater(meanWired, 72f, "the wire funnels them to the gap on the right: " + meanWired);
        }
    }
}
