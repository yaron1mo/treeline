using System.IO;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // Yaroslav, 2026-11-17: the recon drone starts cheap and gets dearer with every one bought; the player can dig trenches.
    public class EconomyTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));

        static Battle Make(out VisionMap vision, float budget = 1000f)
        {
            var field = new Field { Name = "t", Width = 60f, Height = 300f };
            var obstacles = ObstacleTable.Parse(Data("obstacles.csv"));
            vision = new VisionMap(field, obstacles);
            return new Battle(new NavGrid(field, obstacles), UnitTable.Parse(Data("units.csv")), budget,
                vision, ArmourTable.Parse(Data("armour.csv")), 1000f, 1, BattleRules.Parse(Data("battle_rules.csv")));
        }

        [Test]
        public void TheReconDrone_GetsDearerWithEveryOneBought_AndSellsForHalfWhatWasPaid()
        {
            var b = Make(out _);
            Assert.AreEqual(75f, b.CostOf("recon_drone"), 0.01f);
            Assert.IsTrue(b.TryPlace("recon_drone", 30f, 280f, out var first, out _));
            Assert.AreEqual(925f, b.Budget, 0.01f);
            Assert.AreEqual(100f, b.CostOf("recon_drone"), 0.01f);
            Assert.IsTrue(b.TryPlace("recon_drone", 20f, 280f, out var second, out _));
            Assert.AreEqual(825f, b.Budget, 0.01f);
            Assert.AreEqual(125f, b.CostOf("recon_drone"), 0.01f);

            // Selling gives back half of what that one cost; the price does not fall back.
            Assert.IsTrue(b.TrySell(second.Id, 0.5f, out float refund));
            Assert.AreEqual(50f, refund, 0.01f);
            Assert.AreEqual(125f, b.CostOf("recon_drone"), 0.01f);
            // Other units keep their price.
            Assert.AreEqual(b.CostOf("rifle_squad"), UnitTable.Parse(Data("units.csv")).Get("rifle_squad").BuildCost, 0.01f);
        }

        [Test]
        public void APercentIncrease_Compounds()
        {
            var u = new UnitDef { BuildCost = 80f, CostIncrease = 0.25f, CostIncreaseIsShare = true };
            Assert.AreEqual(80f, u.CostAfter(0), 0.01f);
            Assert.AreEqual(100f, u.CostAfter(1), 0.01f);
            Assert.AreEqual(125f, u.CostAfter(2), 0.01f);
            var t = UnitTable.Parse("id,side,build_cost,cost_increase\nx,defence,100,10%\ny,defence,100,30\n");
            Assert.AreEqual(121f, t.Get("x").CostAfter(2), 0.01f);
            Assert.AreEqual(160f, t.Get("y").CostAfter(2), 0.01f);
        }

        [Test]
        public void ADugTrench_CostsItsPrice_AndCoversWhoeverStandsInIt()
        {
            var b = Make(out var vision);
            Assert.AreEqual(70f, b.TrenchCost, 0.01f);
            Assert.IsNull(vision.CoverFor(30f, 100f, 30f, 250f), "open ground before digging");
            Assert.IsTrue(b.TryDig(30f, 250f, out string why), why);
            Assert.AreEqual(930f, b.Budget, 0.01f);
            Assert.AreEqual(1, b.Trenches.Count);
            var cover = vision.CoverFor(30f, 100f, 30f, 250f);
            Assert.IsNotNull(cover);
            Assert.AreEqual("trench", cover.Id);
            Assert.IsNull(vision.CoverFor(30f, 100f, 30f, 240f), "ten metres away is open ground again");
            Assert.IsFalse(b.TryDig(-5f, 250f, out _));
            var poor = Make(out _, 50f);
            Assert.IsFalse(poor.TryDig(30f, 250f, out why));
            Assert.AreEqual("Not enough budget", why);
        }
    

        // #88: between waves a placed unit can take the next step of its path (requires), paying the difference.
        [Test]
        public void ADefender_UpgradesAlongItsPath_BetweenWavesOnly_PayingTheDifference()
        {
            var b = Make(out _);
            Assert.IsTrue(b.TryPlace("rifle_squad", 30f, 280f, out var d, out _));
            Assert.AreEqual(900f, b.Budget, 0.01f);
            var steps = b.UpgradesOf(d);
            Assert.AreEqual(1, steps.Count);
            Assert.AreEqual("marksman", steps[0].Id);
            Assert.IsTrue(float.IsPositiveInfinity(b.UpgradeCost(d, "sniper")), "sniper is two steps away");
            Assert.IsFalse(b.TryUpgrade(d.Id, "sniper", out string why));
            Assert.AreEqual("Not a next step of this unit's path", why);

            d.Hp = d.Def.Hp * 0.5f;
            Assert.AreEqual(50f, b.UpgradeCost(d, "marksman"), 0.01f, "150 - 100");
            Assert.IsTrue(b.TryUpgrade(d.Id, "marksman", out why), why);
            Assert.AreEqual("marksman", d.Def.Id);
            Assert.AreEqual(850f, b.Budget, 0.01f);
            Assert.AreEqual(150f, d.PaidCost, 0.01f);
            Assert.AreEqual(d.Def.Hp * 0.5f, d.Hp, 0.01f, "keeps its share of hp");
            Assert.AreEqual(1, b.Defenders.Count, "same defender, same place");

            Assert.AreEqual(150f, b.UpgradeCost(d, "sniper"), 0.01f, "300 - 150");
            var poor = Make(out _, 120f);
            Assert.IsTrue(poor.TryPlace("rifle_squad", 30f, 280f, out var p, out _));
            Assert.IsFalse(poor.TryUpgrade(p.Id, "marksman", out why));
            Assert.AreEqual("Not enough budget", why);

            b.QueueWave("recruit", 1, 30f, 1f);
            b.StartRound();
            Assert.IsFalse(b.TryUpgrade(d.Id, "sniper", out why));
            Assert.AreEqual("Upgrades only between waves", why);
        }

        [Test]
        public void PayWave_PaysTheKillRewardsAndTheWaveIncome()
        {
            var rules = BattleRules.Parse(Data("battle_rules.csv"));
            var b = Make(out _);
            Assert.IsTrue(b.TryPlace("machine_gun", 30f, 280f, out _, out _));
            b.QueueWave("recruit", 3, 0f, 1f);
            b.StartRound();
            for (float t = 0f; t < 120f && b.Outcome == BattleOutcome.Ongoing; t += 0.05f) b.Step(0.05f);
            Assert.AreEqual(BattleOutcome.Won, b.Outcome);
            // Kill rewards are paid at each kill (kill_reward_only_if_held FALSE, #184); PayWave adds the wave income.
            float budget = b.Budget;
            Assert.Greater(b.WaveRewards, 0f);
            Assert.AreEqual(0f, b.Rewards, 0.01f, "nothing left unpaid");
            Assert.AreEqual(rules.WaveIncome, b.PayWave(), 0.01f);
            Assert.AreEqual(budget + rules.WaveIncome, b.Budget, 0.01f);
            Assert.AreEqual(0f, b.Rewards, 0.01f);
        }
    }
}
