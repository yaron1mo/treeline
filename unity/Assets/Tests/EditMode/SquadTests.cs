using System.IO;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // #153 (Yaroslav 2026-12-06): wave groups that take their own route, e.g. a special forces squad on one way and the
    // regulars on another.
    public class SquadTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));

        [Test]
        public void WavePlan_ReadsTheOptionalGroupColumn()
        {
            var plan = WavePlan.Parse("wave,unit,count,delay_s,interval_s,group,notes\n" +
                                      "1,special_forces,4,0,1,sf,\n1,regular,6,0,1,main,\n1,recruit,3,0,1,,\n");
            Assert.AreEqual("sf", plan.Groups[0].Squad);
            Assert.AreEqual("main", plan.Groups[1].Squad);
            Assert.IsNull(plan.Groups[2].Squad, "empty = no squad, as before");

            var old = WavePlan.Parse("wave,unit,count,delay_s,interval_s\n1,recruit,3,0,1\n");
            Assert.IsNull(old.Groups[0].Squad, "a file without the column still reads");
        }

        [Test]
        public void TheShippedWaves_StillRead()
        {
            var plan = WavePlan.Parse(Data("waves.csv"));
            Assert.Greater(plan.WaveCount, 0);
        }
    }
}
