using System.Collections.Generic;
using System.IO;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // Final defence roster (#84): upgrade paths in units.csv, specialist numbers, UGV, EW station.
    public class RosterTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));

        static UnitTable Units() => UnitTable.Parse(Data("units.csv"));

        static Battle Make(int seed = 1, float ewChance = 1f)
        {
            var field = new Field { Name = "t", Width = 60f, Height = 300f };
            var obstacles = ObstacleTable.Parse(Data("obstacles.csv"));
            var rules = BattleRules.Parse(Data("battle_rules.csv"));
            rules.EwLinkLossChance = ewChance;
            return new Battle(new NavGrid(field, obstacles), Units(), 5000f, new VisionMap(field, obstacles),
                ArmourTable.Parse(Data("armour.csv")), 1000f, seed, rules);
        }

        static void Run(Battle b, float seconds)
        {
            for (float t = 0f; t < seconds && b.Outcome == BattleOutcome.Ongoing; t += 0.05f) b.Step(0.05f);
        }

        static string Ids(List<UnitDef> list)
        {
            var ids = new List<string>();
            foreach (var u in list) ids.Add(u.Id);
            ids.Sort();
            return string.Join(" ", ids);
        }

        [Test]
        public void TheUpgradePaths_AreRowsWithRequires()
        {
            var u = Units();
            Assert.AreEqual("marksman", Ids(u.UpgradesOf("rifle_squad")));
            Assert.AreEqual("machine_gun sniper", Ids(u.UpgradesOf("marksman")));
            Assert.AreEqual("igla stugna", Ids(u.UpgradesOf("grenadier")));
            Assert.AreEqual("fpv_operator", Ids(u.UpgradesOf("bomber_operator")));
            Assert.AreEqual("fpv_fibre_operator", Ids(u.UpgradesOf("fpv_operator")));
        }

        [Test]
        public void EveryDefenderRequires_AnExistingDefender()
        {
            var u = Units();
            foreach (var d in u.All)
            {
                if (!d.IsDefence || d.Requires.Length == 0) continue;
                Assert.IsTrue(u.TryGet(d.Requires, out var parent), d.Id + " requires a missing row " + d.Requires);
                Assert.IsTrue(parent.IsDefence, d.Id + " requires an attacker row");
            }
        }

        [Test]
        public void Specialists_Are10To20PercentAboveTheFpv_AndStugnaKillsATankIn2Hits()
        {
            var u = Units();
            var armour = ArmourTable.Parse(Data("armour.csv"));
            float fpv = u.Get("fpv_operator").Damage;
            foreach (var id in new[] { "igla", "stugna" })
            {
                float ratio = u.Get(id).Damage / fpv;
                Assert.GreaterOrEqual(ratio, 1.1f, id);
                Assert.LessOrEqual(ratio, 1.2001f, id);
            }
            var st = u.Get("stugna");
            foreach (var tank in new[] { "old_tank", "modern_tank" })
            {
                var t = u.Get(tank);
                float hits = t.Hp / (st.Damage * armour.Factor(st.DamageType, t.Armour));
                Assert.LessOrEqual((float)System.Math.Ceiling(hits), 2f, "Stugna hits on " + tank);
                float fpvHits = t.Hp / (fpv * armour.Factor(u.Get("fpv_operator").DamageType, t.Armour));
                Assert.GreaterOrEqual((float)System.Math.Ceiling(fpvHits), 3f, "FPV hits on " + tank);
            }
        }

        [Test]
        public void Igla_HitsOnlyAircraft_TheRpgHitsGroundAndTheHelicopter()
        {
            var u = Units();
            Assert.IsTrue(Battle.CanTarget(u.Get("igla"), u.Get("helicopter")));
            Assert.IsTrue(Battle.CanTarget(u.Get("igla"), u.Get("one_way_drone")));
            Assert.IsFalse(Battle.CanTarget(u.Get("igla"), u.Get("old_tank")));
            Assert.IsFalse(Battle.CanTarget(u.Get("igla"), u.Get("regular")));
            Assert.IsTrue(Battle.CanTarget(u.Get("grenadier"), u.Get("old_tank")));
            Assert.IsTrue(Battle.CanTarget(u.Get("grenadier"), u.Get("regular")));
            Assert.IsTrue(Battle.CanTarget(u.Get("grenadier"), u.Get("helicopter")));
            Assert.IsFalse(Battle.CanTarget(u.Get("grenadier"), u.Get("fpv")));
            Assert.IsFalse(Battle.CanTarget(u.Get("stugna"), u.Get("regular")));
        }

        [Test]
        public void Ugvs_NeverBecomeVeterans()
        {
            var u = Units();
            Assert.IsFalse(u.Get("ugv_mg").CanBeVeteran);
            Assert.IsFalse(u.Get("ugv_grenade").CanBeVeteran);
            Assert.IsTrue(u.Get("rifle_squad").CanBeVeteran);
        }

        [Test]
        public void OurRadioFpv_FallsInOurOwnEwZone_TheFibreFpvDoesNot()
        {
            var radio = Make();
            Assert.IsTrue(radio.TryPlace("recon_drone", 30f, 40f, out _, out _));
            Assert.IsTrue(radio.TryPlace("ew_station", 30f, 120f, out _, out _));
            Assert.IsTrue(radio.TryPlace("fpv_operator", 30f, 150f, out _, out _));
            radio.QueueWave("regular", 1, 0f, 1f);
            radio.StartRound();
            Run(radio, 2f);
            Assert.GreaterOrEqual(radio.Jams.Count, 1, "the radio FPV lost its link");
            Assert.IsFalse(radio.Jams[0].Enemy);
            Assert.GreaterOrEqual(radio.Stats["fpv_operator"].DronesLost, 1);

            var fibre = Make();
            Assert.IsTrue(fibre.TryPlace("recon_drone", 30f, 40f, out _, out _));
            Assert.IsTrue(fibre.TryPlace("ew_station", 30f, 120f, out _, out _));
            Assert.IsTrue(fibre.TryPlace("fpv_fibre_operator", 30f, 150f, out _, out _));
            fibre.QueueWave("regular", 1, 0f, 1f);
            fibre.StartRound();
            Run(fibre, 40f);
            Assert.AreEqual(0, fibre.Jams.Count, "EW does not stop the fibre-optic FPV");
            Assert.AreEqual(1, fibre.Stats["regular"].Killed);
        }

        [Test]
        public void AnEnemyRadioFpv_FallsInOurEwZone()
        {
            var b = Make();
            Assert.IsTrue(b.TryPlace("ew_station", 30f, 100f, out _, out _));
            Assert.IsTrue(b.TryPlace("rifle_squad", 30f, 150f, out var r, out _));
            b.QueueWave("fpv", 1, 0f, 1f);
            b.StartRound();
            Run(b, 30f);
            Assert.AreEqual(1, b.Jams.Count);
            Assert.IsTrue(b.Jams[0].Enemy);
            Assert.AreEqual(1, b.Stats["fpv"].Killed);
            Assert.IsTrue(r.Alive, "the strike never arrived");
        }

        [Test]
        public void TheLinkLossIsAChance_RolledOncePerStation()
        {
            int lost = 0;
            for (int seed = 1; seed <= 40; seed++)
            {
                var b = Make(seed, 0.5f);
                Assert.IsTrue(b.TryPlace("ew_station", 30f, 100f, out _, out _));
                b.QueueWave("fpv", 1, 0f, 1f);
                b.StartRound();
                Run(b, 30f);
                Assert.LessOrEqual(b.Jams.Count, 1, "one roll for one station");
                lost += b.Jams.Count;
            }
            Assert.GreaterOrEqual(lost, 10, "about half of 40 fall: " + lost);
            Assert.LessOrEqual(lost, 30, "about half of 40 fall: " + lost);
        }
    }
}
