using System;
using System.Collections.Generic;
using System.Globalization;

namespace Treeline.Sim
{
    /// <summary>
    /// The attack waves of a run (unity/Assets/Data/waves.csv, 2026-11-16): one row per group,
    /// <c>wave,unit,count,delay_s,interval_s</c>. Groups of one wave start together; delay_s counts from the wave start.
    /// Optional column <c>group</c> (#153): rows of one wave with the same non-empty value form one squad that takes one
    /// route together; two squads of a wave prefer different routes. Empty or no column = every unit plans alone, as before.
    /// </summary>
    public sealed class WavePlan
    {
        public sealed class Group
        {
            public int Wave;
            public string UnitId;
            public int Count;
            public float DelayS, IntervalS;
            /// <summary>Squad name from the <c>group</c> column (#153); null when empty.</summary>
            public string Squad;
        }

        readonly List<Group> groups = new List<Group>();
        public IReadOnlyList<Group> Groups => groups;

        /// <summary>Number of waves (the highest wave number).</summary>
        public int WaveCount { get; private set; }

        public static WavePlan Parse(string csv)
        {
            var plan = new WavePlan();
            var rows = Csv.Parse(csv);
            if (rows.Count == 0) return plan;
            var head = rows[0];
            int cw = Col(head, "wave"), cu = Col(head, "unit"), cc = Col(head, "count"), cd = Col(head, "delay_s"), ci = Col(head, "interval_s");
            int cg = FindCol(head, "group");
            for (int n = 1; n < rows.Count; n++)
            {
                var r = rows[n];
                if (r.Length <= ci || r[cw].Trim().Length == 0) continue;
                var g = new Group
                {
                    Wave = int.Parse(r[cw].Trim(), CultureInfo.InvariantCulture),
                    UnitId = r[cu].Trim(),
                    Count = int.Parse(r[cc].Trim(), CultureInfo.InvariantCulture),
                    DelayS = r[cd].Trim().Length > 0 ? float.Parse(r[cd].Trim(), CultureInfo.InvariantCulture) : 0f,
                    IntervalS = r[ci].Trim().Length > 0 ? float.Parse(r[ci].Trim(), CultureInfo.InvariantCulture) : 1f,
                    Squad = cg >= 0 && r.Length > cg && r[cg].Trim().Length > 0 ? r[cg].Trim() : null,
                };
                plan.groups.Add(g);
                if (g.Wave > plan.WaveCount) plan.WaveCount = g.Wave;
            }
            return plan;
        }

        static int Col(string[] head, string name)
        {
            int i = FindCol(head, name);
            if (i < 0) throw new FormatException("waves.csv: no column " + name);
            return i;
        }

        static int FindCol(string[] head, string name)
        {
            for (int i = 0; i < head.Length; i++) if (string.Equals(head[i].Trim(), name, StringComparison.OrdinalIgnoreCase)) return i;
            return -1;
        }

        /// <summary>The groups of one wave.</summary>
        public List<Group> WaveGroups(int wave)
        {
            var list = new List<Group>();
            foreach (var g in groups) if (g.Wave == wave) list.Add(g);
            return list;
        }

        /// <summary>
        /// Threat of a group of <paramref name="count"/> attackers of one type (#90, Yaroslav 2026-11-30): not linear,
        /// because one or two of our units kill a crowd that runs together. Threat = v × n^k, with v the unit's
        /// threat_value and k battle_rules group_threat_exponent (1 = linear, smaller = a bigger discount for a crowd).
        /// </summary>
        public static float GroupThreat(float threatValue, int count, float exponent)
        {
            if (count <= 0 || float.IsNaN(threatValue) || threatValue <= 0f) return 0f;
            return threatValue * (float)Math.Pow(count, exponent);
        }

        /// <summary>
        /// Threat of one wave for the wave generator: units of the same type in the wave form one group (their counts
        /// add up over the rows), each group counts <see cref="GroupThreat"/>, and the groups add up. Unknown units count 0.
        /// </summary>
        public float WaveThreat(int wave, UnitTable units, float exponent)
        {
            var counts = new Dictionary<string, int>();
            foreach (var g in groups)
                if (g.Wave == wave) counts[g.UnitId] = (counts.TryGetValue(g.UnitId, out int n) ? n : 0) + g.Count;
            float sum = 0f;
            foreach (var kv in counts)
                if (units.TryGet(kv.Key, out var def)) sum += GroupThreat(def.ThreatValue, kv.Value, exponent);
            return sum;
        }

        /// <summary>Begin the next wave in the battle and queue this wave's groups into it. False if a unit is unknown.</summary>
        public bool Queue(Battle battle, int wave)
        {
            battle.BeginWave();
            bool ok = true;
            foreach (var g in groups)
                if (g.Wave == wave && !battle.QueueWave(g.UnitId, g.Count, g.DelayS, g.IntervalS, g.Squad)) ok = false;
            return ok;
        }
    }
}
