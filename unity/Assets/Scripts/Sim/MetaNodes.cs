using System;
using System.Collections.Generic;
using System.Globalization;

namespace Treeline.Sim
{
    /// <summary>One effect of a meta node (unity/Assets/Data/meta_nodes.csv; a node may have several rows).</summary>
    public sealed class MetaEffect
    {
        /// <summary>stat_percent, stat_add, unlock, slot, or none (not a Sim effect yet; see notes).</summary>
        public string Kind = "";
        /// <summary>Unit ids (stat_percent, stat_add, unlock) or the slot kind (slot: squad, recon).</summary>
        public string[] Targets = new string[0];
        public string Stat = "";
        public float Value;
    }

    /// <summary>A node of the meta tree (#84; design: docs/design/meta-branches.json on branch design/meta-branches).</summary>
    public sealed class MetaNode
    {
        public string Id = "", Branch = "", Name = "", Notes = "";
        public int Tier, Cost;
        public string[] Requires = new string[0];
        public readonly List<MetaEffect> Effects = new List<MetaEffect>();
    }

    /// <summary>What a set of bought nodes gives a run: changed unit rows, units opened, extra slots.</summary>
    public sealed class MetaResult
    {
        /// <summary>A copy of the unit table with the stat effects applied. The original table is not changed.</summary>
        public UnitTable Units;
        readonly HashSet<string> locked;
        public readonly Dictionary<string, int> ExtraSlots = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);

        internal MetaResult(UnitTable units, HashSet<string> locked) { Units = units; this.locked = locked; }

        /// <summary>A unit is available when no node opens it (a starting unit) or a bought node has opened it.</summary>
        public bool IsAvailable(string unitId) => !locked.Contains(unitId);

        public int Slots(string kind) => ExtraSlots.TryGetValue(kind, out int n) ? n : 0;
    }

    public sealed class MetaTree
    {
        /// <summary>Unit stats a node may change (units.csv column names).</summary>
        public static readonly string[] Stats = { "hp", "damage", "accuracy", "range_m", "sight_range_m", "build_cost", "drone_ammo", "attack_speed" };
        public static readonly string[] Kinds = { "stat_percent", "stat_add", "unlock", "slot", "none" };

        readonly Dictionary<string, MetaNode> byId = new Dictionary<string, MetaNode>(StringComparer.OrdinalIgnoreCase);
        public readonly List<MetaNode> All = new List<MetaNode>();

        public bool TryGet(string id, out MetaNode n) => byId.TryGetValue(id, out n);

        public static MetaTree Parse(string csv)
        {
            var rows = Csv.Parse(csv);
            if (rows.Count == 0) throw new FormatException("Meta node table is empty");
            var col = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            for (int i = 0; i < rows[0].Length; i++) col[rows[0][i].Trim()] = i;
            if (!col.ContainsKey("node") || !col.ContainsKey("effect"))
                throw new FormatException("Meta node table needs the columns 'node' and 'effect'");

            var tree = new MetaTree();
            for (int n = 1; n < rows.Count; n++)
            {
                var r = rows[n];
                string id = Cell(col, r, "node");
                if (id.Length == 0) continue;
                if (!tree.byId.TryGetValue(id, out var node))
                {
                    node = new MetaNode
                    {
                        Id = id, Branch = Cell(col, r, "branch"), Name = Cell(col, r, "name"), Notes = Cell(col, r, "notes"),
                        Requires = Words(Cell(col, r, "requires")),
                    };
                    int.TryParse(Cell(col, r, "tier"), NumberStyles.Integer, CultureInfo.InvariantCulture, out node.Tier);
                    string cost = Cell(col, r, "cost");
                    node.Cost = cost.Length > 0 ? int.Parse(cost, CultureInfo.InvariantCulture) : node.Tier;
                    tree.byId[id] = node;
                    tree.All.Add(node);
                }
                string kind = Cell(col, r, "effect").ToLowerInvariant();
                if (Array.IndexOf(Kinds, kind) < 0) throw new FormatException("Meta node '" + id + "': unknown effect '" + kind + "'");
                string stat = Cell(col, r, "stat").ToLowerInvariant();
                if ((kind == "stat_percent" || kind == "stat_add") && Array.IndexOf(Stats, stat) < 0)
                    throw new FormatException("Meta node '" + id + "': unknown stat '" + stat + "'");
                string v = Cell(col, r, "value");
                node.Effects.Add(new MetaEffect
                {
                    Kind = kind, Targets = Words(Cell(col, r, "target")), Stat = stat,
                    Value = v.Length > 0 ? float.Parse(v, CultureInfo.InvariantCulture) : 0f,
                });
            }
            return tree;
        }

        static string Cell(Dictionary<string, int> col, string[] r, string name) =>
            col.TryGetValue(name, out int i) && i < r.Length ? r[i].Trim() : "";

        static string[] Words(string s) => s.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);

        /// <summary>Can this node be bought now: not owned yet, and every node it requires is owned.</summary>
        public bool CanBuy(string nodeId, ICollection<string> owned)
        {
            if (!byId.TryGetValue(nodeId, out var node) || owned.Contains(nodeId)) return false;
            foreach (var req in node.Requires) if (!owned.Contains(req)) return false;
            return true;
        }

        /// <summary>
        /// Apply the bought nodes to a copy of the unit table. Percent effects on the same stat of the same unit add up
        /// (+20% and +20% = +40%) and are applied once to the base value; then flat additions. Unknown node ids are
        /// ignored. The run setup passes the result's Units to the Battle (the meta layer never changes unit numbers
        /// in the shared table).
        /// </summary>
        public MetaResult Apply(UnitTable units, IEnumerable<string> owned)
        {
            var copy = units.Copy();
            var locked = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (var node in All)
                foreach (var e in node.Effects)
                    if (e.Kind == "unlock") foreach (var t in e.Targets) locked.Add(t);

            var percent = new Dictionary<string, float>(StringComparer.OrdinalIgnoreCase);
            var add = new Dictionary<string, float>(StringComparer.OrdinalIgnoreCase);
            var result = new MetaResult(copy, locked);
            foreach (var id in owned)
            {
                if (!byId.TryGetValue(id, out var node)) continue;
                foreach (var e in node.Effects)
                {
                    switch (e.Kind)
                    {
                        case "unlock": foreach (var t in e.Targets) locked.Remove(t); break;
                        case "slot":
                            foreach (var t in e.Targets) result.ExtraSlots[t] = result.Slots(t) + (int)e.Value;
                            break;
                        case "stat_percent":
                        case "stat_add":
                            var into = e.Kind == "stat_percent" ? percent : add;
                            foreach (var t in e.Targets)
                            {
                                string key = t + "|" + e.Stat;
                                into.TryGetValue(key, out float have);
                                into[key] = have + e.Value;
                            }
                            break;
                    }
                }
            }
            foreach (var kv in percent) Change(copy, kv.Key, v => v * (1f + kv.Value / 100f));
            foreach (var kv in add) Change(copy, kv.Key, v => v + kv.Value);
            return result;
        }

        static void Change(UnitTable units, string key, Func<float, float> f)
        {
            int bar = key.IndexOf('|');
            if (!units.TryGet(key.Substring(0, bar), out var u)) return;
            switch (key.Substring(bar + 1))
            {
                case "hp": u.Hp = f(u.Hp); break;
                case "damage": u.Damage = f(u.Damage); break;
                case "accuracy": u.Accuracy = Math.Min(1f, f(u.Accuracy)); break;
                case "range_m": u.RangeM = f(u.RangeM); break;
                case "sight_range_m": u.SightRangeM = f(u.SightRangeM); break;
                case "build_cost": u.BuildCost = (float)Math.Round(f(u.BuildCost)); break;
                case "drone_ammo": u.DroneAmmo = (int)Math.Round(f(u.DroneAmmo)); break;
                case "attack_speed": u.AttackSpeed = f(u.AttackSpeed); break;
            }
        }
    }
}
