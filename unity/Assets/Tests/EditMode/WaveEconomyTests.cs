using System.IO;
using System.Linq;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // #184 (Yaroslav accepted #183 items 1-5, 2026-12-07): early call, kill rewards, refunds, peak bonus, reinforcements.
    public class WaveEconomyTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));

        // Mechanism tests run at 3 money per second (the #184 test numbers); the shipped value is checked below.
        static BattleRules Rules() => BattleRules.Parse(Data("battle_rules.csv").Replace("early_call_money_per_s,1,", "early_call_money_per_s,3,"));

        static Battle Make(BattleRules rules = null, float budget = 2000f, float line = 1000f)
        {
            var field = new Field { Name = "t", Width = 60f, Height = 300f };
            var obstacles = ObstacleTable.Parse(Data("obstacles.csv"));
            return new Battle(new NavGrid(field, obstacles), UnitTable.Parse(Data("units.csv")), budget,
                new VisionMap(field, obstacles), ArmourTable.Parse(Data("armour.csv")), line, 1, rules ?? Rules());
        }

        static void Fight(Battle b)
        {
            for (float t = 0f; t < 200f && b.Outcome == BattleOutcome.Ongoing; t += 0.05f) b.Step(0.05f);
        }

        // ---- 1. early call ----------------------------------------------------------------------------------------

        [Test]
        public void TheRules_HaveTheEarlyCallNumbers()
        {
            var r = BattleRules.Parse(Data("battle_rules.csv"));
            Assert.AreEqual(1f, r.EarlyCallMoneyPerS, 0.001f, "Yaroslav 2026-12-08 (#197)");
            Assert.AreEqual(45f, r.WaveGapS, 0.001f, "Yaroslav 2026-12-08 (#197)");
        }

        [Test]
        public void CallingTheNextWave_With10SecondsLeft_Pays30()
        {
            var b = Make();
            Assert.AreEqual(0f, b.SecondsToNextWave, "no gap before the first wave");
            Assert.IsTrue(b.TryPlace("machine_gun", 30f, 280f, out _, out _));
            b.QueueWave("recruit", 2, 0f, 1f);
            Assert.AreEqual(0f, b.CallNextWaveEarly(), "the first wave pays nothing");
            Assert.AreEqual(BattlePhase.Round, b.Phase);
            Fight(b);
            Assert.AreEqual(BattleOutcome.Won, b.Outcome);
            b.PayWave();
            Assert.IsTrue(b.BackToPreparation());
            Assert.AreEqual(Rules().WaveGapS, b.SecondsToNextWave, 0.001f, "the gap starts when the wave is held");

            b.TickGap(b.SecondsToNextWave - 10f);
            Assert.AreEqual(10f, b.SecondsToNextWave, 0.001f);
            Assert.AreEqual(30f, b.EarlyCallBonus, 0.001f);
            float money = b.Budget;
            b.QueueWave("recruit", 1, 0f, 1f);
            Assert.AreEqual(30f, b.CallNextWaveEarly(), 0.001f);
            Assert.AreEqual(money + 30f, b.Budget, 0.001f);
            Assert.AreEqual(BattlePhase.Round, b.Phase, "the next wave starts now");
            Assert.AreEqual(0f, b.SecondsToNextWave);
            Assert.AreEqual(0f, b.CallNextWaveEarly(), "nothing to call during a wave");
            Assert.AreEqual(money + 30f, b.Budget, 0.001f);
        }

        [Test]
        public void TheGap_RoundsTheBonusDown_AndRunsOutAtZero()
        {
            var b = Make();
            b.QueueWave("recruit", 1, 0f, 1f);
            b.StartRound();
            Fight(b);
            b.PayWave();
            Assert.IsTrue(b.BackToPreparation());
            b.TickGap(b.SecondsToNextWave - 7.9f);
            Assert.AreEqual(23f, b.EarlyCallBonus, 0.001f, "7.9 s x 3 = 23.7 -> 23");
            b.TickGap(100f);
            Assert.AreEqual(0f, b.SecondsToNextWave);
            Assert.AreEqual(0f, b.EarlyCallBonus);
        }

        [Test]
        public void ARunPaysTheEarlyCall_AndARewindPaysItAgain()
        {
            var plan = WavePlan.Parse("wave,unit,count,delay_s,interval_s\n1,recruit,1,0,1\n2,recruit,1,0,1\n3,recruit,1,0,1\n");
            var rules = Rules();
            var run = new Run(() => Make(rules), plan, rules);
            Assert.IsTrue(run.Place("machine_gun", 30f, 280f, out _, out _));
            Assert.IsTrue(run.StartNextWave());
            Assert.AreEqual(0f, run.LastEarlyBonus);
            for (int i = 0; i < 20000 && run.Battle.Phase == BattlePhase.Round && !run.Over; i++) run.Tick();
            Assert.AreEqual(1, run.WavesHeld);
            run.TickGap(rules.WaveGapS - 10f);
            float money = run.Battle.Budget;
            Assert.IsTrue(run.CallNextWaveEarly());
            Assert.AreEqual(30f, run.LastEarlyBonus, 0.001f);
            Assert.AreEqual(money + 30f, run.Battle.Budget, 0.001f);
            for (int i = 0; i < 20000 && run.Battle.Phase == BattlePhase.Round && !run.Over; i++) run.Tick();
            Assert.AreEqual(2, run.WavesHeld);
            float after = run.Battle.Budget;

            Assert.IsTrue(run.RewindTo(3));
            Assert.AreEqual(after, run.Battle.Budget, 0.001f, "the replay pays the same early bonus");
        }

        // ---- 2. kill rewards always paid -------------------------------------------------------------------------

        // A machine gun against a crowd of recruits, with a line that breaks after a few crossings.
        static Battle LostWave(bool onlyIfHeld, out float spent)
        {
            var rules = BattleRules.Parse(Data("battle_rules.csv") + "kill_reward_only_if_held," + (onlyIfHeld ? "TRUE" : "FALSE") + ",test\n");
            var b = Make(rules, 2000f, 3f);
            Assert.IsTrue(b.TryPlace("machine_gun", 30f, 280f, out _, out _));
            spent = 2000f - b.Budget;
            b.QueueWave("recruit", 40, 0f, 0.3f);
            b.StartRound();
            Fight(b);
            Assert.AreEqual(BattleOutcome.Lost, b.Outcome, "the wave breaks the line");
            Assert.Greater(b.Stats["recruit"].Killed, 0);
            Assert.Greater(b.WaveRewards, 0f);
            return b;
        }

        [Test]
        public void TheRules_PayKillRewardsAlways()
        {
            Assert.IsFalse(Rules().KillRewardOnlyIfHeld);
        }

        [Test]
        public void KillRewards_ArePaidAtTheKill_AlsoWhenTheWaveBreaksTheLine()
        {
            var b = LostWave(false, out float spent);
            Assert.AreEqual(2000f - spent + b.WaveRewards, b.Budget, 0.01f);
            Assert.AreEqual(0f, b.Rewards, 0.01f, "nothing waits for the wave to be held");
        }

        [Test]
        public void TheOldRule_PaysNothingForAWaveThatBreaksTheLine()
        {
            var b = LostWave(true, out float spent);
            Assert.AreEqual(2000f - spent, b.Budget, 0.01f);
            Assert.AreEqual(b.WaveRewards, b.Rewards, 0.01f, "earned, never paid");
        }

        // ---- 3. refunds ------------------------------------------------------------------------------------------

        static void HoldAWave(Battle b)
        {
            b.QueueWave("recruit", 1, 0f, 1f);
            b.StartRound();
            Fight(b);
            Assert.AreEqual(BattleOutcome.Won, b.Outcome);
            b.PayWave();
            Assert.IsTrue(b.BackToPreparation());
        }

        [Test]
        public void TheRules_HaveBothRefunds()
        {
            Assert.AreEqual(0.7f, Rules().SellRefund, 0.001f);
            Assert.AreEqual(1f, Rules().SellRefundSamePhase, 0.001f);
        }

        [Test]
        public void AUnitBoughtInThisBuildPhase_SellsBackInFull()
        {
            var b = Make();
            Assert.IsTrue(b.TryPlace("rifle_squad", 30f, 280f, out var d, out _));
            Assert.AreEqual(d.PaidCost, b.RefundOf(d), 0.01f, "before the first wave too");
            HoldAWave(b);
            Assert.IsTrue(b.TryPlace("machine_gun", 20f, 280f, out var mg, out _));
            float money = b.Budget;
            Assert.IsTrue(b.TrySell(mg.Id, out float refund));
            Assert.AreEqual(mg.PaidCost, refund, 0.01f);
            Assert.AreEqual(money + mg.PaidCost, b.Budget, 0.01f);
        }

        [Test]
        public void AUnitBoughtBeforeThisBuildPhase_SellsBackAt70Percent()
        {
            var b = Make();
            Assert.IsTrue(b.TryPlace("rifle_squad", 30f, 280f, out var d, out _));
            HoldAWave(b);
            Assert.AreEqual(d.PaidCost * 0.7f, b.RefundOf(d), 0.01f);

            // An upgrade bought now is this phase's money: back in full, the old price at 70%.
            float before = d.PaidCost;
            Assert.IsTrue(b.TryUpgrade(d.Id, "marksman", out string why), why);
            float up = d.PaidCost - before;
            Assert.Greater(up, 0f);
            Assert.AreEqual(before * 0.7f + up, b.RefundOf(d), 0.01f);

            // Bought during a wave: not this build phase's money, during the wave or after it.
            b.QueueWave("recruit", 1, 30f, 1f);
            b.StartRound();
            Assert.IsTrue(b.TryPlace("machine_gun", 20f, 280f, out var late, out _));
            Assert.AreEqual(late.PaidCost * 0.7f, b.RefundOf(late), 0.01f);
            Fight(b);
            b.PayWave();
            Assert.IsTrue(b.BackToPreparation());
            Assert.AreEqual(late.PaidCost * 0.7f, b.RefundOf(late), 0.01f);
            float money = b.Budget;
            Assert.IsTrue(b.TrySell(late.Id, out float refund));
            Assert.AreEqual(late.PaidCost * 0.7f, refund, 0.01f);
            Assert.AreEqual(money + refund, b.Budget, 0.01f);
        }

        // ---- 4. peak bonus ---------------------------------------------------------------------------------------

        [Test]
        public void HoldingEveryFifthWave_Pays300OnTop()
        {
            var rules = Rules();
            Assert.AreEqual(5f, rules.PeakBonusEvery, 0.001f);
            Assert.AreEqual(300f, rules.PeakBonusMoney, 0.001f);
            var b = Make(rules);
            Assert.IsTrue(b.TryPlace("machine_gun", 30f, 280f, out _, out _));
            for (int w = 1; w <= 10; w++)
            {
                b.BeginWave();
                b.QueueWave("recruit", 1, 0f, 1f);
                b.StartRound();
                Fight(b);
                Assert.AreEqual(BattleOutcome.Won, b.Outcome);
                Assert.AreEqual(w, b.WaveNumber);
                float money = b.Budget;
                float paid = b.PayWave();
                float peak = w % 5 == 0 ? 300f : 0f;
                Assert.AreEqual(peak, b.PeakBonus(w), 0.001f, "wave " + w);
                Assert.AreEqual(rules.WaveIncome + peak, paid, 0.01f, "wave " + w);
                Assert.AreEqual(money + paid, b.Budget, 0.01f);
                Assert.IsTrue(b.BackToPreparation());
            }
        }

        // ---- 5. reinforcements -----------------------------------------------------------------------------------

        [Test]
        public void TheRules_HaveTheReinforcements()
        {
            var r = Rules();
            Assert.AreEqual("rifle_squad", r.ReinforceUnit);
            Assert.AreEqual(2f, r.ReinforceCount, 0.001f);
            Assert.AreEqual(60f, r.ReinforceCooldownS, 0.001f);
            Assert.AreEqual(20f, r.ReinforceLifetimeS, 0.001f);
        }

        [Test]
        public void Reinforcements_StandNearThePoint_AreFree_AndTheCooldownBlocksASecondCall()
        {
            var b = Make();
            Assert.IsFalse(b.CallReinforcements(30f, 250f, out string why), "not between waves");
            Assert.AreEqual("Reinforcements only during a wave", why);
            b.QueueWave("recruit", 1, 100f, 1f);   // a long wave that does not reach them
            b.StartRound();
            float money = b.Budget;
            Assert.IsTrue(b.CallReinforcements(30f, 250f, out why), why);
            Assert.AreEqual(2, b.Defenders.Count);
            foreach (var d in b.Defenders)
            {
                Assert.AreEqual("rifle_squad", d.Def.Id);
                Assert.IsTrue(d.Reinforcement);
                Assert.AreEqual(DefenderState.Standing, d.State, "no running in");
                float dx = d.X - 30f, dy = d.Y - 250f;
                Assert.LessOrEqual((float)System.Math.Sqrt(dx * dx + dy * dy), 3f, "within 3 m of the point");
                Assert.AreEqual(0f, b.RefundOf(d), 0.001f, "free, so nothing back");
            }
            Assert.AreEqual(money, b.Budget, 0.001f, "free");
            Assert.AreEqual(b.CostOf("rifle_squad"), UnitTable.Parse(Data("units.csv")).Get("rifle_squad").BuildCost, 0.01f,
                "they do not raise the price");
            Assert.AreEqual(60f, b.ReinforceCooldownLeft, 0.001f);
            Assert.IsFalse(b.CanCallReinforcements);
            Assert.IsFalse(b.CallReinforcements(20f, 250f, out why), "the cooldown blocks a second call");
            Assert.AreEqual("Reinforcements are not ready", why);
            Assert.IsFalse(b.TryMove(b.Defenders[0].Id, 20f, 260f, out why));

            for (int i = 0; i < 1210 && b.Outcome == BattleOutcome.Ongoing; i++) b.Step(0.05f);   // 60.5 s
            Assert.AreEqual(0f, b.ReinforceCooldownLeft, 0.001f);
            Assert.IsTrue(b.CanCallReinforcements);
            Assert.IsTrue(b.CallReinforcements(20f, 250f, out why), why);
        }

        [Test]
        public void Reinforcements_LeaveAfter20Seconds_AndAreNotLosses()
        {
            var b = Make();
            Assert.IsTrue(b.TryPlace("machine_gun", 30f, 280f, out _, out _));
            b.QueueWave("recruit", 1, 100f, 1f);
            b.StartRound();
            float money = b.Budget;
            Assert.IsTrue(b.CallReinforcements(30f, 250f));
            Assert.AreEqual(3, b.Defenders.Count);
            for (int i = 0; i < 390; i++) b.Step(0.05f);   // 19.5 s
            Assert.AreEqual(3, b.Defenders.Count, "still there before 20 s");
            for (int i = 0; i < 20; i++) b.Step(0.05f);    // 20.5 s
            Assert.AreEqual(1, b.Defenders.Count, "gone after 20 s");
            Assert.AreEqual("machine_gun", b.Defenders[0].Def.Id);
            Assert.AreEqual(0, b.Losses.Count);
            Assert.AreEqual(0, b.Fallen.Count);
            Assert.AreEqual(money, b.Budget, 0.001f, "nothing paid when they leave");
        }

        [Test]
        public void Reinforcements_LeaveWhenTheWaveEnds_AndARewindCallsThemAgain()
        {
            var plan = WavePlan.Parse("wave,unit,count,delay_s,interval_s\n1,recruit,1,0,1\n2,recruit,1,0,1\n");
            var rules = Rules();
            var run = new Run(() => Make(rules), plan, rules);
            Assert.IsTrue(run.Place("machine_gun", 30f, 280f, out _, out _));
            Assert.IsTrue(run.StartNextWave());
            run.Tick();
            Assert.IsTrue(run.CallReinforcements(30f, 250f, out string why), why);
            Assert.AreEqual(3, run.Battle.Defenders.Count);
            for (int i = 0; i < 20000 && run.Battle.Phase == BattlePhase.Round && !run.Over; i++) run.Tick();
            Assert.AreEqual(1, run.WavesHeld);
            Assert.AreEqual(1, run.Battle.Defenders.Count, "they leave with the wave");
            float money = run.Battle.Budget;
            int kills = run.Battle.Stats["recruit"].Killed;

            Assert.IsTrue(run.RewindTo(2));
            Assert.AreEqual(money, run.Battle.Budget, 0.001f);
            Assert.AreEqual(kills, run.Battle.Stats["recruit"].Killed);
            Assert.AreEqual(1, run.Log.Count(a => a.Kind == Run.ActKind.Reinforce));
        }
    }
}
