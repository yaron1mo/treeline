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
            Assert.AreEqual(rec.Damage, fat.Damage, 0.01f, "same rifle as the recruit");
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
    }
}
