using System.IO;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // Howitzer support call (#84): aimed by hand from wave 1, delay, blast radius, cooldown; all from units.csv.
    public class SupportCallTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));

        static Battle Make(int seed = 1)
        {
            var field = new Field { Name = "t", Width = 60f, Height = 300f };
            var obstacles = ObstacleTable.Parse(Data("obstacles.csv"));
            return new Battle(new NavGrid(field, obstacles), UnitTable.Parse(Data("units.csv")), 1000f,
                new VisionMap(field, obstacles), ArmourTable.Parse(Data("armour.csv")), 1000f, seed,
                BattleRules.Parse(Data("battle_rules.csv") + "attacker_move_mult,1,mechanism test at the units.csv speed\n"));
        }

        static void Play(Battle b, float seconds)
        {
            float end = b.RoundTime + seconds;
            while (b.RoundTime < end - 1e-4f && b.Outcome == BattleOutcome.Ongoing) b.Step(0.05f);
        }

        [Test]
        public void TheHowitzer_IsADataRow_AndCannotBePlaced()
        {
            var u = UnitTable.Parse(Data("units.csv")).Get("howitzer");
            Assert.IsTrue(u.IsSupportCall);
            Assert.AreEqual(30f, u.CooldownS);
            Assert.AreEqual(6f, u.CallDelayS);
            Assert.AreEqual(3, u.Rounds);
            Assert.Greater(u.BlastRadiusM, 0f);
            var b = Make();
            Assert.IsFalse(b.TryPlace("howitzer", 30f, 250f, out _, out string why));
            Assert.IsFalse(b.TryCallSupport("howitzer", 30f, 100f, out why), "not in preparation");
            Assert.IsFalse(b.TryCallSupport("rifle_squad", 30f, 100f, out why));
        }

        [Test]
        public void ACall_LandsAfterItsDelay_AndKillsInfantryUnderIt()
        {
            int withKills = 0;
            for (int seed = 1; seed <= 10; seed++)
            {
                var b = Make(seed);
                b.QueueWave("recruit", 6, 0f, 0.2f);
                b.StartRound();
                Play(b, 2f);
                float x = 0f, y = 0f;
                foreach (var a in b.Attackers) { x += a.X; y += a.Y; }
                x /= b.Attackers.Count; y /= b.Attackers.Count;
                // Aim where they will be when the first round lands (4.5 m/s for 6 s, a bit more for the salvo).
                Assert.IsTrue(b.TryCallSupport("howitzer", x, y + 4.5f * 7f, out string why), why);
                Assert.AreEqual(3, b.Projectiles.Count, "three rounds in the air");
                Play(b, 5.9f);
                Assert.AreEqual(0, b.Stats["recruit"].Killed, "nothing lands before the delay");
                Play(b, 3.5f);
                if (b.Stats["recruit"].Killed > 0) withKills++;
            }
            Assert.GreaterOrEqual(withKills, 7, "the call killed infantry in " + withKills + " of 10");
        }

        [Test]
        public void TheCooldown_HoldsTheNextCall()
        {
            var b = Make();
            b.QueueWave("recruit", 30, 0f, 3f);
            b.StartRound();
            Play(b, 1f);
            Assert.IsTrue(b.TryCallSupport("howitzer", 30f, 100f, out string why), why);
            Assert.AreEqual(30f, b.SupportCooldownLeft("howitzer"), 0.01f);
            Assert.IsFalse(b.TryCallSupport("howitzer", 30f, 100f, out why));
            StringAssert.Contains("Not ready", why);
            Play(b, 20f);
            Assert.AreEqual(10f, b.SupportCooldownLeft("howitzer"), 0.1f);
            Play(b, 10.1f);
            Assert.AreEqual(0f, b.SupportCooldownLeft("howitzer"));
            Assert.IsTrue(b.TryCallSupport("howitzer", 30f, 100f, out why), why);
        }

        [Test]
        public void ACall_IsRecordedInTheRun()
        {
            var units = UnitTable.Parse(Data("units.csv"));
            var obstacles = ObstacleTable.Parse(Data("obstacles.csv"));
            var rules = BattleRules.Parse(Data("battle_rules.csv") + "attacker_move_mult,1,mechanism test at the units.csv speed\n");
            var plan = WavePlan.Parse("wave,unit,count,delay_s,interval_s\n1,recruit,3,0,1\n");
            var field = new Field { Name = "t", Width = 60f, Height = 200f };
            var run = new Run(() => new Battle(new NavGrid(field, obstacles), units, 1000f, new VisionMap(field, obstacles),
                ArmourTable.Parse(Data("armour.csv")), -1f, 7, rules), plan, rules);
            Assert.IsTrue(run.StartNextWave());
            run.Tick();
            Assert.IsTrue(run.Call("howitzer", 30f, 60f, out string why), why);
            Assert.AreEqual(Run.ActKind.Call, run.Log[run.Log.Count - 1].Kind);
        }
    }
}
