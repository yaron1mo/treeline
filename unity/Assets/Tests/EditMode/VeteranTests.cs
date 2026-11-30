using System.IO;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // #88, unit-progression.md sections 4 and 10: experience by kills and held waves, veteran levels, the upgrade
    // discount, and "a normal unit dies, a veteran is wounded".
    public class VeteranTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));

        static Battle Make(float budget = 2000f)
        {
            var field = new Field { Name = "t", Width = 60f, Height = 300f };
            var obstacles = ObstacleTable.Parse(Data("obstacles.csv"));
            return new Battle(new NavGrid(field, obstacles), UnitTable.Parse(Data("units.csv")), budget,
                new VisionMap(field, obstacles), ArmourTable.Parse(Data("armour.csv")), 1000f, 1,
                BattleRules.Parse(Data("battle_rules.csv")));
        }

        static bool Has(System.Collections.Generic.IReadOnlyList<Defender> list, Defender d)
        {
            foreach (var e in list) if (e == d) return true;
            return false;
        }

        static void PlayOut(Battle b)
        {
            for (float t = 0f; t < 300f && b.Outcome == BattleOutcome.Ongoing; t += 0.05f) b.Step(0.05f);
        }

        [Test]
        public void TheRules_AreData()
        {
            var r = BattleRules.Parse(Data("battle_rules.csv"));
            Assert.AreEqual(0.1f, r.XpPerThreat, 1e-4f);
            Assert.AreEqual(1f, r.XpPerWaveHeld, 1e-4f);
            Assert.AreEqual("10 25 50", string.Join(" ", r.VeteranXp));
            Assert.AreEqual("0.5 0.65 0.8", string.Join(" ", r.VeteranUpgradeDiscount));
            Assert.AreEqual(1f, r.VeteranWoundedRestWaves, 1e-4f);
        }

        [Test]
        public void AKill_GivesTheShooterThreatTimesXpPerThreat_AndAHeldWaveGivesEveryoneTheBonus()
        {
            var b = Make();
            Assert.IsTrue(b.TryPlace("machine_gun", 30f, 280f, out var mg, out _));
            Assert.IsTrue(b.TryPlace("rifle_squad", 20f, 290f, out var rifle, out _));
            b.QueueWave("recruit", 4, 0f, 1f);
            b.StartRound();
            PlayOut(b);
            Assert.AreEqual(BattleOutcome.Won, b.Outcome);
            int kills = mg.Kills + rifle.Kills;
            Assert.AreEqual(b.Stats["recruit"].Killed, kills, "every kill is credited to one defender");
            Assert.Greater(kills, 0);
            Assert.AreEqual(mg.Kills * 10f * 0.1f, mg.Xp, 1e-3f, "recruit threat_value 10 x 0.1");
            float before = mg.Xp + rifle.Xp;
            b.PayWave();
            Assert.AreEqual(before + 2f, mg.Xp + rifle.Xp, 1e-3f, "xp_per_wave_held for each of the two");
        }

        [Test]
        public void VeteranLevels_FollowTheThresholds_AndAUgvNeverBecomesOne()
        {
            var b = Make();
            Assert.IsTrue(b.TryPlace("rifle_squad", 30f, 280f, out var d, out _));
            b.GiveXp(d, 9.9f);
            Assert.AreEqual(0, d.VeteranLevel);
            b.GiveXp(d, 0.1f);
            Assert.AreEqual(1, d.VeteranLevel);
            b.GiveXp(d, 100f);
            Assert.AreEqual(3, d.VeteranLevel, "three levels at most");
            Assert.IsTrue(b.TryPlace("ugv_mg", 20f, 280f, out var ugv, out _));
            b.GiveXp(ugv, 100f);
            Assert.AreEqual(0, ugv.VeteranLevel);
            Assert.AreEqual(100f, ugv.Xp, 1e-3f);
        }

        [Test]
        public void ANewLevel_GivesOneDiscountOnTheNextUpgrade()
        {
            var b = Make();
            Assert.IsTrue(b.TryPlace("rifle_squad", 30f, 280f, out var d, out _));
            b.GiveXp(d, 10f);
            Assert.AreEqual(25f, b.UpgradeCost(d, "marksman"), 0.01f, "(150 - 100) x (1 - 0.5)");
            float budget = b.Budget;
            Assert.IsTrue(b.TryUpgrade(d.Id, "marksman", out string why), why);
            Assert.AreEqual(budget - 25f, b.Budget, 0.01f);
            Assert.AreEqual(1, d.VeteranLevel, "keeps its level");
            Assert.AreEqual(150f, b.UpgradeCost(d, "sniper"), 0.01f, "no new level: full price");
            b.GiveXp(d, 15f);
            Assert.AreEqual(2, d.VeteranLevel);
            Assert.AreEqual(150f * 0.35f, b.UpgradeCost(d, "sniper"), 0.01f, "level 2: 65% off");
        }

        [Test]
        public void ANormalUnitIsKilled_AVeteranIsWounded_AndComesBackAfterItsRest()
        {
            var b = Make();
            Assert.IsTrue(b.TryPlace("rifle_squad", 30f, 200f, out var vet, out _));
            Assert.IsTrue(b.TryPlace("rifle_squad", 40f, 200f, out var rookie, out _));
            b.GiveXp(vet, 10f);
            vet.Hp = 0.01f;
            rookie.Hp = 0.01f;
            b.QueueWave("regular", 6, 0f, 0.5f);
            b.StartRound();
            PlayOut(b);
            Assert.AreEqual(BattleOutcome.Won, b.Outcome, "line health 1000: the wave ends");
            Assert.IsFalse(vet.Alive);
            Assert.IsFalse(rookie.Alive);
            Assert.IsTrue(Has(b.Wounded, vet), "line 113");
            Assert.IsTrue(Has(b.Fallen, rookie), "line 114");
            Assert.IsFalse(Has(b.Defenders, vet), "line 115");
            Assert.AreEqual(1, b.Stats["rifle_squad"].Wounded);
            Assert.AreEqual(1, b.Stats["rifle_squad"].Killed);
            bool flagged = false;
            foreach (var l in b.Losses) if (l.DefenderId == vet.Id) flagged = l.Wounded;
            Assert.IsTrue(flagged, "the loss says wounded");

            // Rests one held wave (veteran_wounded_rest_waves 1), then stands on its spot again.
            Assert.IsTrue(b.BackToPreparation(), "line 123");
            Assert.IsFalse(Has(b.Defenders, vet), "line 124");
            b.BeginWave();
            b.QueueWave("recruit", 1, 0f, 1f);
            b.StartRound();
            PlayOut(b);
            Assert.IsTrue(b.BackToPreparation(), "line 128");
            Assert.IsTrue(Has(b.Defenders, vet), "line 129");
            Assert.IsTrue(vet.Alive);
            Assert.AreEqual(vet.Def.Hp, vet.Hp, 1e-3f);
            Assert.AreEqual(30f, vet.X, 0.01f);
            Assert.AreEqual(200f, vet.Y, 0.01f);
            Assert.AreEqual(1, vet.VeteranLevel, "keeps its experience");
            Assert.AreEqual(0, b.Wounded.Count);
        }
    }
}
