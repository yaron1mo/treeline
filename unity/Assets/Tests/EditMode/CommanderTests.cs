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
    }
}
