using System.IO;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // #90: the armoured recruit (a fat pig in armour) and the group threat discount used by the wave generator.
    public class WaveMeatTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));

        static UnitTable Units() => UnitTable.Parse(Data("units.csv"));

        [Test]
        public void TheArmouredRecruit_HasFiveTimesTheHp_LightArmour_AndIsSlower()
        {
            var u = Units();
            var rec = u.Get("recruit");
            var fat = u.Get("armoured_recruit");
            Assert.AreEqual(50f, fat.Hp, 0.01f);
            Assert.AreEqual(5f * rec.Hp, fat.Hp, 0.01f);
            Assert.AreEqual("low", fat.Armour);
            Assert.Less(fat.SpeedMps, rec.SpeedMps);
            Assert.AreEqual("attack", fat.Side);
            Assert.AreEqual(0f, fat.Damage, 0.01f, "it does not shoot (Yaroslav 2026-11-30)");
        }

        // A rifle squad shoots one attacker standing in the open: the armoured recruit lives much longer.
        static float TimeToKill(string unitId)
        {
            var field = new Field { Name = "t", Width = 60f, Height = 300f };
            var obstacles = ObstacleTable.Parse(Data("obstacles.csv"));
            var b = new Battle(new NavGrid(field, obstacles), Units(), 5000f, new VisionMap(field, obstacles),
                ArmourTable.Parse(Data("armour.csv")), 1000f, 3, BattleRules.Parse(Data("battle_rules.csv")));
            Assert.IsTrue(b.TryPlace("rifle_squad", 30f, 290f, out _, out string why), why);
            b.QueueWave(unitId, 1, 0f, 1f);
            b.StartRound();
            float firstHit = -1f;
            for (float t = 0f; t < 200f; t += 0.05f)
            {
                b.Step(0.05f);
                var st = b.Stats[unitId];
                if (firstHit < 0f && st.DamageTaken > 0f) firstHit = b.RoundTime;
                if (st.Killed > 0) return b.RoundTime - firstHit;
                if (st.Crossed > 0) return float.PositiveInfinity;
            }
            return float.PositiveInfinity;
        }

        [Test]
        public void TheArmouredRecruit_TakesALongTimeToKill()
        {
            float rec = TimeToKill("recruit");
            float fat = TimeToKill("armoured_recruit");
            Assert.Greater(fat, 3f * rec, "recruit " + rec + " s, armoured recruit " + fat + " s");
        }
            [Test]
        public void GroupThreat_IsVTimesNToTheK()
        {
            Assert.AreEqual(100f, WavePlan.GroupThreat(100f, 1, 0.6f), 0.01f);
            Assert.AreEqual(1000f, WavePlan.GroupThreat(100f, 10, 1f), 0.01f, "k = 1 is linear");
            Assert.AreEqual(398.1f, WavePlan.GroupThreat(100f, 10, 0.6f), 0.5f);
            Assert.Less(WavePlan.GroupThreat(100f, 10, 0.6f), 10f * WavePlan.GroupThreat(100f, 1, 0.6f));
            Assert.AreEqual(0f, WavePlan.GroupThreat(100f, 0, 0.6f), 0.001f);
            Assert.AreEqual(0f, WavePlan.GroupThreat(float.NaN, 5, 0.6f), 0.001f);
        }

        [Test]
        public void WaveThreat_GroupsOneTypeOverRows_AndReadsKFromTheRules()
        {
            var rules = BattleRules.Parse(Data("battle_rules.csv"));
            Assert.AreEqual(0.6f, rules.GroupThreatExponent, 0.001f);
            var u = Units();
            var plan = WavePlan.Parse("wave,unit,count,delay_s,interval_s\n1,recruit,4,0,1\n1,recruit,6,5,1\n1,old_tank,1,0,6\n2,recruit,1,0,1\n");
            float rec = u.Get("recruit").ThreatValue, tank = u.Get("old_tank").ThreatValue;
            float want = rec * (float)System.Math.Pow(10, 0.6) + tank;
            Assert.AreEqual(want, plan.WaveThreat(1, u, rules.GroupThreatExponent), 0.01f);
            Assert.AreEqual(rec, plan.WaveThreat(2, u, rules.GroupThreatExponent), 0.01f);
            Assert.AreEqual(0f, plan.WaveThreat(3, u, rules.GroupThreatExponent), 0.01f);
        }
    }
}
