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
        public void TheTable_Has30Nodes_CostIsTier_AndEveryReferenceExists()
        {
            var tree = Tree();
            var units = Units();
            Assert.AreEqual(30, tree.All.Count);
            foreach (var n in tree.All)
            {
                Assert.AreEqual(n.Tier, n.Cost, n.Id + ": cost = tier for now");
                foreach (var req in n.Requires) Assert.IsTrue(tree.TryGet(req, out _), n.Id + " requires a missing node " + req);
                foreach (var e in n.Effects)
                    if (e.Kind != "slot")
                        foreach (var t in e.Targets) Assert.IsTrue(units.TryGet(t, out _), n.Id + ": no unit " + t);
            }
        }

        [Test]
        public void Requires_DecidesWhatCanBeBought()
        {
            var tree = Tree();
            var owned = new HashSet<string>();
            Assert.IsTrue(tree.CanBuy("a2", owned));
            Assert.IsFalse(tree.CanBuy("a4", owned), "needs a2 and a3");
            owned.Add("a2");
            Assert.IsFalse(tree.CanBuy("a4", owned));
            owned.Add("a3");
            Assert.IsTrue(tree.CanBuy("a4", owned));
            Assert.IsFalse(tree.CanBuy("a2", owned), "already owned");
            Assert.IsFalse(tree.CanBuy("a10", new HashSet<string> { "a8" }), "a10 also needs d4 from the drone branch");
        }

        [Test]
        public void StatPercent_ChangesACopy_AndTwoLevelsAddUp()
        {
            var units = Units();
            float sight = units.Get("recon_drone").SightRangeM;
            float hp = units.Get("rifle_squad").Hp;
            var r = Tree().Apply(units, new[] { "d1", "d3", "a2" });
            Assert.AreEqual(sight * 1.4f, r.Units.Get("recon_drone").SightRangeM, 0.01f, "+20% and +20%");
            Assert.AreEqual(hp * 1.15f, r.Units.Get("rifle_squad").Hp, 0.01f);
            Assert.AreEqual(sight, units.Get("recon_drone").SightRangeM, "the shared table is not changed");
            Assert.AreEqual(units.Get("regular").Hp, r.Units.Get("regular").Hp);
        }

        [Test]
        public void StatAdd_AndCostCuts()
        {
            var units = Units();
            var r = Tree().Apply(units, new[] { "d2", "d6" });
            Assert.AreEqual(units.Get("bomber_operator").DroneAmmo + 1, r.Units.Get("bomber_operator").DroneAmmo);
            Assert.AreEqual(units.Get("fpv_operator").BuildCost * 0.8f, r.Units.Get("fpv_operator").BuildCost, 0.5f);
        }

        [Test]
        public void Unlocks_OpenUnits_StartingUnitsAreAlwaysOpen()
        {
            var tree = Tree();
            var none = tree.Apply(Units(), new string[0]);
            Assert.IsTrue(none.IsAvailable("rifle_squad"));
            Assert.IsTrue(none.IsAvailable("grenadier"));
            Assert.IsTrue(none.IsAvailable("bomber_operator"));
            Assert.IsFalse(none.IsAvailable("marksman"));
            Assert.IsFalse(none.IsAvailable("stugna"));
            Assert.IsFalse(none.IsAvailable("fpv_operator"));
            Assert.IsFalse(none.IsAvailable("howitzer"));
            var some = tree.Apply(Units(), new[] { "a4", "a5", "d5", "i4" });
            Assert.IsTrue(some.IsAvailable("marksman"));
            Assert.IsTrue(some.IsAvailable("igla") && some.IsAvailable("stugna"));
            Assert.IsTrue(some.IsAvailable("fpv_operator"));
            Assert.IsTrue(some.IsAvailable("howitzer"));
            Assert.IsFalse(some.IsAvailable("fpv_fibre_operator"));
        }

        [Test]
        public void Slots_AddUpByKind()
        {
            var r = Tree().Apply(Units(), new[] { "a1", "a8", "d10" });
            Assert.AreEqual(2, r.Slots("squad"));
            Assert.AreEqual(1, r.Slots("recon"));
        }

        [Test]
        public void AChangedTable_WorksInABattle()
        {
            var r = Tree().Apply(Units(), new[] { "a2" });
            var field = new Field { Name = "t", Width = 60f, Height = 200f };
            var obstacles = ObstacleTable.Parse(Data("obstacles.csv"));
            var b = new Battle(new NavGrid(field, obstacles), r.Units, 1000f, new VisionMap(field, obstacles));
            Assert.IsTrue(b.TryPlace("rifle_squad", 30f, 150f, out var d, out string why), why);
            Assert.AreEqual(11.5f, d.Hp, 0.01f);
        }
    }
}
