#!/usr/bin/env python3
"""Issue #201: analyze the evo-bot results on the current data and print the report tables.

Reads state.json, runs/final-pop.runs.csv (population ranking), confirm.json +
runs/confirm.runs.csv (top strategies + prepare + weak bots on fresh seeds), log.md,
test-levels/waves.csv and the current units.csv. Prints the four tables of issue #201:

1. dominant strategies (top 10% of the final population: units / tree nodes / structures
   in >= 90% vs <= 5% of them);
2. counter coverage per threat type (horde, armour, Shahed, FPV, helicopter, special forces);
3. spread: mean last wave of evo vs prepare vs weak;
4. early call and reinforcements (share of waves called early, money share, reinforce calls).

    python3 docs/balance/mistral/issue-201/analyze201.py
"""

import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import learning_bot as lb  # noqa: E402

ROOT = lb.ROOT

# attacker id -> threat type of issue #201
THREATS = {
    "horde": ["recruit", "regular"],
    "armour": ["old_tank", "modern_tank", "ifv", "mrap"],
    "shahed": ["one_way_drone"],
    "fpv": ["fpv"],
    "helicopter": ["helicopter"],
    "special_forces": ["special_forces", "commander", "armoured_recruit"],
}
# other attackers (transports, recon): not in the issue list
OTHER_ATTACKERS = ["buggy", "motorbike", "van", "recon_uav"]


def level_threats():
    """Per test level: set of threat types present (share of attacker units)."""
    units = {r["id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "unity", "Assets", "Data", "units.csv"), encoding="utf-8"))}
    out = []
    for lvl in range(1, lb.LEVELS + 1):
        first = (lvl - 1) * lb.WAVES_PER_LEVEL + 1
        counts = {}
        for r in csv.DictReader(open(lb.WAVES, encoding="utf-8")):
            w = int(r["wave"])
            if first <= w < first + lb.WAVES_PER_LEVEL:
                counts[r["unit"]] = counts.get(r["unit"], 0) + int(r["count"])
        th = {}
        for t, ids in THREATS.items():
            th[t] = sum(c for u, c in counts.items() if u in ids)
        out.append(th)
    return out


def main():
    state = json.load(open(os.path.join(HERE, "state.json"), encoding="utf-8"))
    confirm = json.load(open(os.path.join(HERE, "confirm.json"), encoding="utf-8"))
    unit_names, node_names = lb.load_names()

    # ---- rank the final population on the ranking seeds (runs/final-pop.runs.csv)
    res = list(csv.DictReader(open(os.path.join(HERE, "runs", "final-pop.runs.csv"), encoding="utf-8")))
    by_g = {}
    for r in res:
        by_g.setdefault(r["phase"], []).append(r)
    pop = [lb.parse_genome(s) for s in state["pop"]]
    fits = {}
    for gi in range(len(pop)):
        rs = by_g.get("g%02d" % gi, [])
        if rs:
            fits[gi] = sum(int(r["last_wave"]) for r in rs) / len(rs)
    ranked = sorted(fits.items(), key=lambda kv: -kv[1])
    n_top = max(1, round(0.10 * len(pop)))     # top 10%
    top_idx = [gi for gi, _ in ranked[:n_top]]
    print("population %d, top 10%% = %d strategies (fitness %s)" % (
        len(pop), n_top, ", ".join("g%02d:%.2f" % (gi, fits[gi]) for gi in top_idx)))
    top_genomes = [pop[gi] for gi in top_idx]

    # ================= 1. dominant strategies =================
    units_all = sorted(set(lb.SQUAD_CANDIDATES))
    nodes_all = sorted(set(lb.load_nodes()))
    forts_all = lb.FORT_TYPES

    def shares(candidates, getter):
        out = {}
        for c in candidates:
            n = sum(1 for g in top_genomes if getter(g, c))
            out[c] = n / len(top_genomes)
        return out

    unit_share = shares(units_all, lambda g, c: any(c in gg["sq"] for gg in g))
    node_share = shares(nodes_all, lambda g, c: any(c in gg["plan"] for gg in g))
    fort_share = shares(forts_all, lambda g, c: any(c == t for gg in g for t, _, _ in gg["fort"]))
    print("\n## 1. Dominant strategies (top %d of %d evolved)" % (n_top, len(pop)))
    print("\n### Units (slot pool, any level gene)")
    for u, s in sorted(unit_share.items(), key=lambda kv: -kv[1]):
        flag = "TOO STRONG (>=90%)" if s >= 0.9 else ("too weak (<=5%)" if s <= 0.05 else "")
        print("  %-22s %5.1f%%  %s" % (unit_names.get(u, u), 100 * s, flag))
    print("\n### Tree nodes (purchase plan, any level gene)")
    for n, s in sorted(node_share.items(), key=lambda kv: -kv[1]):
        flag = "TOO STRONG (>=90%)" if s >= 0.9 else ("too weak (<=5%)" if s <= 0.05 else "")
        print("  %-4s %-28s %5.1f%%  %s" % (n, node_names.get(n, "?"), 100 * s, flag))
    print("\n### Structures (fort plan, any level gene)")
    for f, s in sorted(fort_share.items(), key=lambda kv: -kv[1]):
        flag = "TOO STRONG (>=90%)" if s >= 0.9 else ("too weak (<=5%)" if s <= 0.05 else "")
        print("  %-10s %5.1f%%  %s" % (f, 100 * s, flag))

    # ================= 2. counter coverage =================
    threats = level_threats()
    print("\n## 2. Counter coverage (threat per level x defenders fielded by the top strategies)")
    print("\nlevel threats (attacker units): " + "; ".join(
        "L%d %s" % (i + 1, {t: c for t, c in th.items() if c}) for i, th in enumerate(threats)))
    for t, ids in THREATS.items():
        levels = [i + 1 for i, th in enumerate(threats) if th[t] > 0]
        if not levels:
            print("\n### %s: NOT in the test levels" % t)
            continue
        used = {}
        for u in units_all:
            n = sum(1 for g in top_genomes if any(u in g[l - 1]["sq"] for l in levels))
            if n:
                used[u] = n / len(top_genomes)
        print("\n### %s (levels %s, attackers %s)" % (t, levels, ", ".join(ids)))
        for u, s in sorted(used.items(), key=lambda kv: -kv[1]):
            print("  %-24s used by %5.1f%% of top strategies" % (unit_names.get(u, u), 100 * s))
        if not used:
            print("  (no defender fielded against it)")

    # ================= 3. spread =================
    print("\n## 3. Spread (32 fresh confirmation seeds, %s)" % confirm["confirm_seeds"][0])
    cres = list(csv.DictReader(open(os.path.join(HERE, "runs", "confirm.runs.csv"), encoding="utf-8")))
    by_tag = {}
    for r in cres:
        by_tag.setdefault(r["phase"], []).append(r)
    print("\n| strategy | mean last wave | max | min | mean line damage |")
    print("| --- | --- | --- | --- | --- |")
    for tag in sorted(by_tag):
        rs = by_tag[tag]
        lw = [int(r["last_wave"]) for r in rs]
        ld = [float(r["line_damage"]) for r in rs]
        print("| %s | %.2f | %d | %d | %.1f |" % (tag, sum(lw) / len(lw), max(lw), min(lw), sum(ld) / len(ld)))

    # ================= 4. early call and reinforcements =================
    print("\n## 4. Early call and reinforcements (same 32 seeds)")
    print("\n| strategy | waves called early (mean share of held waves) | early bonus money | earned money | bonus share | reinforce calls per held wave |")
    print("| --- | --- | --- | --- | --- | --- |")
    for tag in sorted(by_tag):
        rs = by_tag[tag]
        lw = [int(r["last_wave"]) for r in rs]
        ec = [int(r["early_calls"]) for r in rs]
        eb = [float(r["early_bonus"]) for r in rs]
        ea = [float(r["earned"]) for r in rs]
        rc = [int(r["reinforce_calls"]) for r in rs]
        share = sum(ec[i] / max(1, lw[i]) for i in range(len(rs))) / len(rs)
        print("| %s | %.1f%% | %.0f | %.0f | %.1f%% | %.2f |" % (
            tag, 100 * share, sum(eb), sum(ea), 100 * sum(eb) / max(1.0, sum(ea)), sum(rc) / max(1, sum(lw))))


if __name__ == "__main__":
    main()
