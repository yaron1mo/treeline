using System.Collections.Generic;
using System.IO;
using NUnit.Framework;
using Treeline.Sim;
using UnityEngine;

namespace Treeline.Tests
{
    // Meta nodes (#84): meta_nodes.csv from docs/design/meta-branches.json, effects the Sim can apply.
    public class MetaNodeTests
    {
        static string Data(string name) => File.ReadAllText(Path.Combine(Application.dataPath, "Data", name));
        static MetaTree Tree() => MetaTree.Parse(Data("meta_nodes.csv"));
        static UnitTable Units() => UnitTable.Parse(Data("units.csv"));

        [Test]
        public void TheTable_Has3BranchesOf8_AndEveryReferenceExists()
        {
            var tree = Tree();
            var units = Units();
            Assert.AreEqual(24, tree.All.Count);
            foreach (var branch in new[] { "assault", "drones", "intelligence" })
                Assert.AreEqual(8, tree.All.FindAll(n => n.Branch == branch).Count, branch + ": 8 nodes (Yaroslav 2026-12-02, #118)");
            foreach (var n in tree.All)
            {
                Assert.IsTrue(n.Cost >= 1 && n.Cost <= 4, n.Id + ": cost 1-4");
                Assert.IsTrue(System.Math.Abs(n.Cost - n.Tier) <= 1, n.Id + ": cost = row +-1 (strength)");
                foreach (var req in n.Requires) Assert.IsTrue(tree.TryGet(req, out _), n.Id + " requires a missing node " + req);
                foreach (var e in n.Effects)
                    if (e.Kind != "slot")
                        foreach (var t in e.Targets) Assert.IsTrue(units.TryGet(t, out _), n.Id + ": no unit " + t);
            }
            Assert.AreEqual(0, tree.All.FindAll(n => n.Tier == 1 && n.Requires.Length > 0).Count, "each root needs nothing");
        }

        [Test]
        public void Requires_DecidesWhatCanBeBought()
        {
            var tree = Tree();
            var owned = new HashSet<string>();
            Assert.IsTrue(tree.CanBuy("a1", owned));
            Assert.IsFalse(tree.CanBuy("a2", owned), "needs a1");
            owned.Add("a1");
            Assert.IsTrue(tree.CanBuy("a2", owned));
            Assert.IsFalse(tree.CanBuy("a1", owned), "already owned");
            Assert.IsFalse(tree.CanBuy("i5", new HashSet<string> { "i1", "i4" }), "i5 also needs d7 from the drone branch");
            Assert.IsTrue(tree.CanBuy("i5", new HashSet<string> { "i1", "i4", "d1", "d6", "d7" }));
        }

        [Test]
        public void StatPercent_ChangesACopy_AndTwoLevelsAddUp()
        {
            var units = Units();
            float sight = units.Get("recon_drone").SightRangeM;
            float dmg = units.Get("rifle_squad").Damage;
            var r = Tree().Apply(units, new[] { "d7", "d8", "a3" });
            Assert.AreEqual(sight * 1.3f, r.Units.Get("recon_drone").SightRangeM, 0.01f, "+15% and +15%");
            Assert.AreEqual(dmg * 1.15f, r.Units.Get("rifle_squad").Damage, 0.01f);
            Assert.AreEqual(sight, units.Get("recon_drone").SightRangeM, "the shared table is not changed");
            Assert.AreEqual(units.Get("regular").Damage, r.Units.Get("regular").Damage);
        }

        [Test]
        public void MortarCrew_TwoEffectsOnOneNode()
        {
            var units = Units();
            var r = Tree().Apply(units, new[] { "i8" });
            Assert.AreEqual(units.Get("mortar").Damage * 1.2f, r.Units.Get("mortar").Damage, 0.01f);
            Assert.AreEqual(System.Math.Min(1f, units.Get("mortar").Accuracy * 1.2f), r.Units.Get("mortar").Accuracy, 0.01f);
        }

        [Test]
        public void Unlocks_OpenUnits_StartingUnitsAreAlwaysOpen()
        {
            var tree = Tree();
            var none = tree.Apply(Units(), new string[0]);
            foreach (var start in new[] { "rifle_squad", "grenadier", "mortar", "recon_drone" })
                Assert.IsTrue(none.IsAvailable(start), start + " is a start unit (Yaroslav 2026-12-02)");
            foreach (var locked in new[] { "marksman", "machine_gun", "sniper", "bomber_operator", "fpv_operator", "stugna", "howitzer" })
                Assert.IsFalse(none.IsAvailable(locked), locked + " needs a node");
            var some = tree.Apply(Units(), new[] { "a1", "a2", "d1", "d2", "i4", "i6" });
            Assert.IsTrue(some.IsAvailable("marksman"));
            Assert.IsTrue(some.IsAvailable("igla") && some.IsAvailable("stugna"));
            Assert.IsTrue(some.IsAvailable("bomber_operator") && some.IsAvailable("fpv_operator"));
            Assert.IsTrue(some.IsAvailable("howitzer") && some.IsAvailable("sniper"));
            Assert.IsFalse(some.IsAvailable("fpv_fibre_operator"));
        }

        [Test]
        public void Slots_AddUpByKind()
        {
            var r = Tree().Apply(Units(), new[] { "a7", "d6", "d7", "d8" });
            Assert.AreEqual(1, r.Slots("squad"));
            Assert.AreEqual(3, r.Slots("recon"));
        }

        [Test]
        public void AChangedTable_WorksInABattle()
        {
            var r = Tree().Apply(Units(), new[] { "a3" });
            var field = new Field { Name = "t", Width = 60f, Height = 200f };
            var obstacles = ObstacleTable.Parse(Data("obstacles.csv"));
            var b = new Battle(new NavGrid(field, obstacles), r.Units, 1000f, new VisionMap(field, obstacles));
            Assert.IsTrue(b.TryPlace("rifle_squad", 30f, 150f, out var d, out string why), why);
            Assert.AreEqual(r.Units.Get("rifle_squad").Hp, d.Hp, 0.01f);
        }
    }
}
