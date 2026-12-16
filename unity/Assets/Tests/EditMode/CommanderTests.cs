using System.IO;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // #103: the commander (a boar in a cap with a radio). Aura: other attackers near it shoot better and move faster.
    public class CommanderTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));

        static UnitTable Units() => UnitTable.Parse(Data("units.csv"));

        [Test]
        public void TheCommander_IsATougherSlowerInfantryman_WithAWeakPistol()
        {
            var u = Units();
            var reg = u.Get("regular");
            var c = u.Get("commander");
            Assert.AreEqual("attack", c.Side);
            Assert.AreEqual("troops", c.Type);
            Assert.Greater(c.Hp, reg.Hp, "a little above the regular");
            Assert.LessOrEqual(c.Hp, 1.5f * reg.Hp, "only a little above the regular");
            Assert.Less(c.SpeedMps, reg.SpeedMps, "slow");
            Assert.Less(c.Damage * c.AttackSpeed * c.Accuracy, 0.25f * reg.Damage * reg.AttackSpeed * reg.Accuracy, "weak pistol");
            Assert.Less(c.RangeM, reg.RangeM);
            Assert.Greater(c.ThreatValue, 0f);
        }

        static Battle NewBattle(UnitTable units, int seed = 1)
        {
            var field = new Field { Name = "t", Width = 60f, Height = 300f };
            var obstacles = ObstacleTable.Parse(Data("obstacles.csv"));
            return new Battle(new NavGrid(field, obstacles), units, 5000f, new VisionMap(field, obstacles),
                ArmourTable.Parse(Data("armour.csv")), 1000f, seed, BattleRules.Parse(Data("battle_rules.csv")));
        }

        static Attacker Find(Battle b, string id, int nth = 0)
        {
            foreach (var a in b.Attackers)
                if (a.Def.Id == id && nth-- == 0) return a;
            return null;
        }

        // Spawns the given attackers (all at once) and returns the battle after the first tiny step.
        static Battle Spawned(params string[] ids)
        {
            var b = NewBattle(Units());
            foreach (var id in ids) b.QueueWave(id, 1, 0f, 1f);
            b.StartRound();
            b.Step(0.01f);
            Assert.AreEqual(ids.Length, b.Attackers.Count);
            return b;
        }

        static void Put(Unit u, float x, float y) { u.X = x; u.Y = y; }

        [Test]
        public void TheAura_ReachesOthersWithinItsRadius_NotItself()
        {
            var b = Spawned("regular", "commander");
            var reg = Find(b, "regular");
            var c = Find(b, "commander");
            Put(reg, 30f, 100f);
            Put(c, 30f + 10f, 100f);   // 10 m: inside 15 m
            b.Step(0.01f);
            Assert.AreEqual(1.15f, reg.AuraSpeedMult, 0.001f);
            Assert.AreEqual(1.15f, reg.AuraAccuracyMult, 0.001f);
            Assert.AreEqual(1f, c.AuraSpeedMult, 0.001f, "the commander does not lead himself");
            Put(reg, 30f, 100f);
            Put(c, 30f, 100f - 20f);   // 20 m: outside
            b.Step(0.01f);
            Assert.AreEqual(1f, reg.AuraSpeedMult, 0.001f);
            Assert.AreEqual(1f, reg.AuraAccuracyMult, 0.001f);
        }

        [Test]
        public void TwoCommanders_DoNotStack()
        {
            var b = Spawned("regular", "commander", "commander");
            var reg = Find(b, "regular");
            Put(reg, 30f, 100f);
            Put(Find(b, "commander", 0), 25f, 100f);
            Put(Find(b, "commander", 1), 35f, 100f);
            b.Step(0.01f);
            Assert.AreEqual(1.15f, reg.AuraSpeedMult, 0.001f);
            Assert.AreEqual(1.15f, reg.AuraAccuracyMult, 0.001f);
            Assert.AreEqual(1.15f, Find(b, "commander", 0).AuraSpeedMult, 0.001f, "a commander gets the other one's aura");
        }

        [Test]
        public void TheAura_EndsWhenTheCommanderDies()
        {
            var b = Spawned("regular", "commander");
            var reg = Find(b, "regular");
            var c = Find(b, "commander");
            Put(reg, 30f, 100f);
            Put(c, 35f, 100f);
            b.Step(0.01f);
            Assert.AreEqual(1.15f, reg.AuraSpeedMult, 0.001f);
            c.Hp = 0f;
            c.Alive = false;
            b.Step(0.01f);
            Assert.AreEqual(1f, reg.AuraSpeedMult, 0.001f);
            Assert.AreEqual(1f, reg.AuraAccuracyMult, 0.001f);
        }

        // A regular walks the field; with a commander kept beside it all the way it crosses about 15% faster.
        static float CrossingTime(bool led)
        {
            var b = Spawned(led ? new[] { "regular", "commander" } : new[] { "regular" });
            var reg = Find(b, "regular");
            var c = Find(b, "commander");
            for (int i = 0; i < 20000; i++)
            {
                if (c != null) Put(c, reg.X, reg.Y - 5f);
                b.Step(0.02f);
                if (b.Stats["regular"].Crossed > 0) return b.RoundTime;
            }
            return float.PositiveInfinity;
        }

        [Test]
        public void ARegularNearACommander_Moves15PercentFaster()
        {
            float alone = CrossingTime(false), led = CrossingTime(true);
            Assert.Less(led, alone / 1.10f, "alone " + alone + " s, led " + led + " s");
            Assert.Greater(led, alone / 1.20f, "alone " + alone + " s, led " + led + " s");
        }

        // Stuck recruits shoot at a rifle squad that cannot die, from 60 m; with a commander beside them they hit more.
        static float HitShare(bool led)
        {
            var units = Units();
            units.Get("recruit").SightRangeM = 200f;   // they must see the squad from 60 m (test only)
            var b = NewBattle(units, 5);
            Assert.IsTrue(b.TryPlace("rifle_squad", 30f, 280f, out _, out string why), why);
            b.QueueWave("recruit", 5, 0f, 0f);
            b.QueueWave("commander", 1, 0f, 0f);
            b.StartRound();
            b.Step(0.01f);
            foreach (var d in b.Defenders) d.Hp = 1e9f;
            int k = 0;
            foreach (var a in b.Attackers)
            {
                a.Hp = 1e9f;
                a.Stuck = true;
                if (a.Def.Id == "recruit") Put(a, 18f + 6f * k++, 220f);
                else Put(a, 30f, led ? 210f : 100f);   // 10 m behind the line, or far back
            }
            for (int i = 0; i < 15000; i++)   // 300 s
            {
                foreach (var a in b.Attackers) a.Hp = 1e9f;
                b.Step(0.02f);
            }
            var st = b.Stats["recruit"];
            Assert.Greater(st.ShotsFired, 500);
            return (float)st.ShotsHit / st.ShotsFired;
        }

        [Test]
        public void RecruitsNearACommander_HitMoreOften()
        {
            float alone = HitShare(false), led = HitShare(true);
            Assert.Greater(led, alone * 1.05f, "hit share alone " + alone + ", led " + led);
        }
    }
}
