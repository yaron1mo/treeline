using System.Collections.Generic;
using System.IO;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // Death events with a cause, for the death animations (#158).
    public class DeathEventTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));

        static Battle Make(int seed = 1, float height = 300f)
        {
            var field = new Field { Name = "t", Width = 60f, Height = height };
            var obstacles = ObstacleTable.Parse(Data("obstacles.csv"));
            return new Battle(new NavGrid(field, obstacles), UnitTable.Parse(Data("units.csv")), 50000f,
                new VisionMap(field, obstacles), ArmourTable.Parse(Data("armour.csv")), 1000f, seed);
        }

        // Runs the battle and collects every death event of every step. Checks that each step holds only new deaths.
        static List<DeathEvent> RunAndCollect(Battle b, float seconds)
        {
            var all = new List<DeathEvent>();
            var seen = new HashSet<int>();
            for (float t = 0f; t < seconds && b.Outcome == BattleOutcome.Ongoing; t += 0.05f)
            {
                b.Step(0.05f);
                foreach (var e in b.Deaths)
                {
                    Assert.IsTrue(seen.Add(e.AttackerId), "a death is reported once, in the step it happened");
                    Assert.AreEqual(b.RoundTime, e.Time, 1e-4f, "the list holds only this step's deaths");
                    all.Add(e);
                }
            }
            return all;
        }

        static List<DeathEvent> KillWith(string weapon, string attacker = "recruit", int count = 6, int seed = 1)
        {
            var b = Make(seed);
            Assert.IsTrue(b.TryPlace("recon_drone", 30f, 150f, out _, out _));
            Assert.IsTrue(b.TryPlace(weapon, 30f, 280f, out _, out string why), why);
            b.QueueWave(attacker, count, 0f, 2f);
            b.StartRound();
            var deaths = RunAndCollect(b, 300f);
            Assert.Greater(deaths.Count, 0, weapon + " killed someone");
            Assert.AreEqual(b.Stats[attacker].Killed, deaths.Count, "one event per killed attacker");
            return deaths;
        }

        [Test] public void Rifle_FromRifleSquad() => CheckCause("rifle_squad", DeathCause.Rifle);
        [Test] public void Rifle_FromMarksman() => CheckCause("marksman", DeathCause.Rifle);
        [Test] public void MachineGun_FromMachineGunner() => CheckCause("machine_gun", DeathCause.MachineGun);
        [Test] public void MachineGun_FromUgvMg() => CheckCause("ugv_mg", DeathCause.MachineGun);
        [Test] public void Sniper_FromSniper() => CheckCause("sniper", DeathCause.Sniper);
        [Test] public void Explosive_FromMortar() => CheckCause("mortar", DeathCause.Explosive);
        [Test] public void Explosive_FromFpv() => CheckCause("fpv_operator", DeathCause.Explosive);
        [Test] public void Explosive_FromGrenadier() => CheckCause("grenadier", DeathCause.Explosive);

        static void CheckCause(string weapon, DeathCause cause)
        {
            foreach (var e in KillWith(weapon))
            {
                Assert.AreEqual(cause, e.Cause, weapon);
                Assert.AreEqual("recruit", e.UnitId);
                if (cause == DeathCause.Explosive)
                    Assert.Greater(e.BlastRadiusM, 0f, "a blast gives its radius");
                else
                {
                    Assert.AreEqual(0f, e.BlastRadiusM);
                    Assert.Less(e.DirY, -0.5f, "pushed away from the shooter, who is behind them (higher y)");
                }
                if (cause == DeathCause.Explosive)
                {
                    Assert.AreEqual(DeathRegion.Body, e.Region, "head shots: bullets only");
                    Assert.IsTrue(e.Zone != BlastZone.None, "a blast death has a zone");
                }
                else Assert.AreEqual(BlastZone.None, e.Zone, "a bullet death has no blast zone");
                Assert.IsFalse(string.IsNullOrEmpty(e.Weapon), "the killing weapon is named");
            }
        }

        [Test]
        public void TheWeapon_TellsFpvFromOtherBlasts()
        {
            foreach (var e in KillWith("fpv_operator")) Assert.AreEqual("fpv", e.Weapon);
            foreach (var e in KillWith("mortar")) Assert.AreEqual("explosive", e.Weapon);
            foreach (var e in KillWith("sniper")) Assert.AreEqual("sniper", e.Weapon);
        }

        [Test]
        public void BlastZones_FollowTheDistanceShare()
        {
            var rules = new BattleRules();   // centre <= 0.25 of the radius, near <= 0.6, else far
            Assert.AreEqual(BlastZone.Centre, Battle.ZoneOf(0f, 10f, rules));
            Assert.AreEqual(BlastZone.Centre, Battle.ZoneOf(2.5f, 10f, rules));
            Assert.AreEqual(BlastZone.Near, Battle.ZoneOf(4f, 10f, rules));
            Assert.AreEqual(BlastZone.Near, Battle.ZoneOf(6f, 10f, rules));
            Assert.AreEqual(BlastZone.Far, Battle.ZoneOf(8f, 10f, rules));
            Assert.AreEqual(BlastZone.Far, Battle.ZoneOf(12f, 10f, rules), "outside the radius (a carrier blast) is far");
            var data = BattleRules.Parse(Data("battle_rules.csv"));
            Assert.AreEqual(0.25f, data.DeathBlastCentreShare, 1e-4f);
            Assert.AreEqual(0.6f, data.DeathBlastNearShare, 1e-4f);
            Assert.AreEqual(0.15f, data.DeathHeadChanceBullet, 1e-4f);
        }

        [Test]
        public void AMortar_GivesMoreThanOneZone()
        {
            var zones = new HashSet<BlastZone>();
            foreach (var e in KillWith("mortar", count: 10)) zones.Add(e.Zone);
            Assert.Greater(zones.Count, 1, "a crowd in a blast dies in different zones");
        }

        [Test]
        public void Bullets_SometimesHitTheHead()
        {
            int head = 0, all = 0;
            for (int seed = 1; seed <= 6; seed++)
                foreach (var e in KillWith("machine_gun", count: 8, seed: seed))
                {
                    all++;
                    if (e.Region == DeathRegion.Head) head++;
                }
            Assert.Greater(all, 15);
            Assert.Greater(head, 0, "some bullet kills are head shots");
            Assert.Less(head, all / 2, "most bullet kills are body shots");
        }

        [Test]
        public void DeathLook_PicksTheGroup()
        {
            var e = new DeathEvent { Cause = DeathCause.Sniper, Region = DeathRegion.Head };
            Assert.AreEqual(DeathLook.SniperHead, DeathLook.Group(e));
            e.Region = DeathRegion.Body;
            Assert.AreEqual(DeathLook.SniperBody, DeathLook.Group(e));
            e = new DeathEvent { Cause = DeathCause.MachineGun, Region = DeathRegion.Head };
            Assert.AreEqual(DeathLook.BulletHead, DeathLook.Group(e));
            e.Cause = DeathCause.Rifle; e.Region = DeathRegion.Body;
            Assert.AreEqual(DeathLook.BulletBody, DeathLook.Group(e));
            e = new DeathEvent { Cause = DeathCause.Explosive, Weapon = "fpv", Zone = BlastZone.Centre };
            Assert.AreEqual(DeathLook.Fpv, DeathLook.Group(e), "FPV wins over the zone");
            e.Weapon = "explosive";
            Assert.AreEqual(DeathLook.BlastCentre, DeathLook.Group(e));
            e.Zone = BlastZone.Near;
            Assert.AreEqual(DeathLook.BlastNear, DeathLook.Group(e));
            e.Zone = BlastZone.Far;
            Assert.AreEqual(DeathLook.BlastFar, DeathLook.Group(e));
            Assert.AreEqual(DeathLook.None, DeathLook.Group(new DeathEvent { Cause = DeathCause.Other }));
            Assert.IsTrue(DeathLook.IsBlast(DeathLook.Fpv));
            Assert.IsFalse(DeathLook.IsBlast(DeathLook.BulletBody));
        }

        [Test]
        public void CauseOf_ReadsTheWeaponTable()
        {
            var u = UnitTable.Parse(Data("units.csv"));
            Assert.AreEqual(DeathCause.Explosive, Battle.CauseOf(u.Get("fpv_operator")));
            Assert.AreEqual(DeathCause.Explosive, Battle.CauseOf(u.Get("bomber_operator")));
            Assert.AreEqual(DeathCause.Explosive, Battle.CauseOf(u.Get("anti_tank")));
            Assert.AreEqual(DeathCause.MachineGun, Battle.CauseOf(u.Get("air_defence")));
            Assert.AreEqual(DeathCause.Other, Battle.CauseOf(null));
        }

        [Test]
        public void ABlast_GivesItsPoint_AndPushesAwayFromIt()
        {
            foreach (var e in KillWith("mortar", count: 10))
            {
                float dx = e.X - e.BlastX, dy = e.Y - e.BlastY;
                Assert.LessOrEqual(dx * dx + dy * dy, (e.BlastRadiusM + 2f) * (e.BlastRadiusM + 2f), "the victim was in the blast");
                if (dx * dx + dy * dy > 1e-4f)
                    Assert.Greater(dx * e.DirX + dy * e.DirY, 0f, "pushed away from the blast point");
            }
        }

        [Test]
        public void ASniper_HitsTheHead_AboutAsOftenAsItsAccuracy()
        {
            int head = 0, all = 0;
            for (int seed = 1; seed <= 6; seed++)
                foreach (var e in KillWith("sniper", count: 8, seed: seed))
                {
                    all++;
                    if (e.Region == DeathRegion.Head) head++;
                }
            float accuracy = UnitTable.Parse(Data("units.csv")).Get("sniper").Accuracy;
            Assert.Greater(all, 10);
            Assert.AreEqual(accuracy, head / (float)all, 0.2f, head + " of " + all);
            Assert.Less(head, all, "some sniper kills are body shots");
        }

        [Test]
        public void AnEwFall_IsCauseOther()
        {
            var b = Make(1, 250f);
            Assert.IsTrue(b.TryPlace("ew_station", 30f, 100f, out _, out _));
            Assert.IsTrue(b.TryPlace("rifle_squad", 30f, 150f, out _, out _));
            b.QueueWave("fpv", 1, 0f, 1f);
            b.StartRound();
            var deaths = RunAndCollect(b, 30f);
            Assert.AreEqual(1, deaths.Count);
            Assert.AreEqual(DeathCause.Other, deaths[0].Cause);
            Assert.AreEqual("fpv", deaths[0].UnitId);
        }

        [Test]
        public void TheList_IsClearedEachStep_AndAfterTheBattle()
        {
            var b = Make();
            Assert.IsTrue(b.TryPlace("recon_drone", 30f, 150f, out _, out _));
            Assert.IsTrue(b.TryPlace("machine_gun", 30f, 280f, out _, out _));
            b.QueueWave("recruit", 3, 0f, 2f);
            b.StartRound();
            RunAndCollect(b, 300f);
            Assert.AreEqual(BattleOutcome.Won, b.Outcome);
            b.Step(0.05f);
            Assert.AreEqual(0, b.Deaths.Count, "a step after the end shows no old deaths");
        }

        [Test]
        public void DeathEvents_DoNotChangeTheBattle()
        {
            // The head roll has its own random stream: the same seed gives the same battle, death for death.
            var a = KillWith("sniper", count: 8, seed: 4);
            var b = KillWith("sniper", count: 8, seed: 4);
            Assert.AreEqual(a.Count, b.Count);
            for (int i = 0; i < a.Count; i++)
            {
                Assert.AreEqual(a[i].Time, b[i].Time, 1e-5f);
                Assert.AreEqual(a[i].Region, b[i].Region);
            }
        }
    }
}
