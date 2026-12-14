#!/usr/bin/env python3
"""Issue #180: analyze the learning-bot results and write report.md.

Reads state.json (final population), confirm.json + runs/confirm.runs.csv (top 5 on 32 new seeds,
plus the #178 smart/prepare bots), runs/final-pop.runs.csv (ranking run) and log.md, then writes
report.md: top-5 strategies in plain words, confirmation table vs the hand-written bots, and the
balance read-out (units/nodes every top strategy takes vs none, best result per branch).

    python3 docs/balance/mistral/learning-bot/analyze.py
"""

import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import learning_bot as lb  # noqa: E402


def main():
    state = json.load(open(os.path.join(HERE, "state.json"), encoding="utf-8"))
    confirm = json.load(open(os.path.join(HERE, "confirm.json"), encoding="utf-8"))
    unit_names, node_names = lb.load_names()
    prof = lb.level_profiles()
    nodes_meta = {}
    for r in csv.DictReader(open(lb.NODES, encoding="utf-8")):
        nodes_meta.setdefault(r["node"], r)

    summary = confirm["summary"]
    top = confirm["top"]
    import glob, re
    n_gens = len(glob.glob(os.path.join(HERE, "runs", "gen-*.runs.csv")))

    # per-strategy per-level words for the top 5
    top_words = []
    for t in top:
        genome = lb.parse_genome(t["genome"])
        words = [lb.gene_words(genome[l], l + 1, unit_names, node_names, prof) for l in range(lb.LEVELS)]
        top_words.append(words)

    # balance read-out over the top 5: unit/node presence in any level gene
    units_all = set(lb.SQUAD_CANDIDATES)
    nodes_all = set(lb.load_nodes())
    unit_count, node_count = {}, {}
    for t in top:
        genome = lb.parse_genome(t["genome"])
        us, ns = set(), set()
        for g in genome:
            us.update(g["sq"])
            ns.update(g["plan"])
        for u in us:
            unit_count[u] = unit_count.get(u, 0) + 1
        for n in ns:
            node_count[n] = node_count.get(n, 0) + 1
    strong_units = sorted([u for u, c in unit_count.items() if c == len(top)], key=lambda u: -unit_count[u])
    weak_units = sorted([u for u in units_all if u not in unit_count])
    strong_nodes = sorted([n for n, c in node_count.items() if c == len(top)], key=lambda n: -node_count[n])
    weak_nodes = sorted([n for n in nodes_all if n not in node_count])

    # best result per branch: from the confirmation runs, nodes bought per branch vs last wave
    branch_of = {n: nodes_meta[n]["branch"] for n in nodes_all}
    confirm_rows = list(csv.DictReader(open(os.path.join(HERE, "runs", "confirm.runs.csv"), encoding="utf-8")))
    top_rows = [r for r in confirm_rows if r["phase"].startswith("top")]
    branch_stats = {}
    for branch in ("assault", "drones", "intelligence"):
        bought = set()
        lw = []
        for r in top_rows:
            for tok in r["nodes_bought"].split("|"):
                nid = tok.split("@")[0]
                if branch_of.get(nid) == branch:
                    bought.add(nid)
            lw.append(int(r["last_wave"]))
        branch_stats[branch] = {"nodes_bought": sorted(bought), "mean_last_wave": sum(lw) / len(lw) if lw else 0}

    L = []
    w = L.append
    w("# Self-learning bot: evolutionary strategy search per level — issue #180\n")
    w("Proposal only. **No data file is changed** (`unity/Assets/Data`, `rules/`, the game tree are")
    w("untouched); everything below is measured with the #178 harness extended by")
    w("`harness/make_harness_180.py` (strategy \"evo\", the `genome` column).\n")
    w("Base: the #178 test levels (8 levels x 5 waves, `../test-levels/waves.csv`), map Forest belts,")
    w("line health 60, x1 star economy (the real pace), 32 seeds per confirmation set. Target: wave 40.\n")
    w("## What the bot learned to decide (the genome)\n")
    w("One gene per test level; a gene holds the squad pool (slot types), the node purchase order at the")
    w("checkpoint before the level (with saving, #176 semantics), the structure plan (wire / hedgehog /")
    w("trench counts, front = the coming wave's direction third, flank = the other thirds), the upgrade")
    w("priorities, upgrade-first and a money reserve. Placement rules are unchanged.\n")
    w("## The search\n")
    w("Population %d, %d generations run (target ~30), fitness = mean last wave on %d FRESH seeds per"
      % (lb.POP, n_gens, lb.SEEDS))
    w("generation (new seeds every generation against over-fitting), elite %d kept, tournament selection,"
      % lb.ELITE)
    w("per-level crossover + per-field mutation; memory across generations in `state.json`, the")
    w("plain-words per-generation log in `log.md`. Best mean last wave reached: **%.2f** (search seeds).\n"
      % state.get("best_fit", 0))
    w("## Confirmation on 32 new seeds (never used in the search)\n")
    w("| Strategy | mean last wave | max | min | mean line damage |")
    w("| --- | --- | --- | --- | --- |")
    for tag in sorted(summary, key=lambda t: -summary[t]["mean"]):
        s = summary[tag]
        w("| %s | %.2f | %d | %d | %.1f |" % (tag, s["mean"], s["max"], s["min"], s["line_damage"]))
    w("")
    smart = summary.get("smart", {}).get("mean", 0)
    prepare = summary.get("prepare", {}).get("mean", 0)
    best_top = max((summary["top%d" % k]["mean"] for k in range(len(top))), default=0)
    w("Reading: the best learned strategy reaches **%.2f** mean (max %d) vs the #178 hand-written"
      % (best_top, max(summary["top%d" % k]["max"] for k in range(len(top)))))
    w("smart bot %.2f and prepare bot %.2f on the same 32 seeds. %s\n"
      % (smart, prepare,
         "Wave 40 reached." if max(summary["top%d" % k]["max"] for k in range(len(top))) >= 40
         else "Wave 40 NOT reached — the measured blocker stays the L4/L5 economy wall found in #178 (money and counter throughput, not information)."))
    w("## The top 5 different strategies, in plain words\n")
    for k, t in enumerate(top):
        w("### #%d — confirmed mean %.2f (max %d) on 32 new seeds\n" % (k + 1, summary["top%d" % k]["mean"], summary["top%d" % k]["max"]))
        for line in top_words[k]:
            w("- " + line)
        w("")
    w("## Balance read-out (over the top 5 strategies)\n")
    w("Units in EVERY top strategy's pool (candidates: too strong): %s\n"
      % (", ".join("%s (%s)" % (unit_names.get(u, u), u) for u in strong_units) or "none"))
    w("Units in NO top strategy's pool (too weak or unaffordable at this economy): %s\n"
      % (", ".join("%s (%s)" % (unit_names.get(u, u), u) for u in weak_units) or "none"))
    w("Nodes in EVERY top strategy's plan (too strong): %s\n"
      % (", ".join("%s (%s)" % (nodes_meta[n]["name"], n) for n in strong_nodes) or "none"))
    w("Nodes in NO top strategy's plan (too weak): %s\n"
      % (", ".join("%s (%s)" % (nodes_meta[n]["name"], n) for n in weak_nodes) or "none"))
    w("Best result per branch (top-5 confirmation runs):\n")
    w("| Branch | nodes bought | mean last wave |")
    w("| --- | --- | --- |")
    for branch in ("assault", "drones", "intelligence"):
        bs = branch_stats[branch]
        w("| %s | %s | %.2f |" % (branch, ", ".join(bs["nodes_bought"]) or "none", bs["mean_last_wave"]))
    w("")
    w("## Method notes\n")
    w("- Fitness per genome per generation: mean last wave over 16 fresh seeds; seeds are new every")
    w("  generation (`100000 + gen*1000 + i`), so a generation cannot over-fit its own seeds. Confirmation")
    w("  uses seeds 900001-900032 (ranking) and 950001-950032 (confirmation), never seen in the search.")
    w("- The ranking pass re-evaluates the final population on the 900xxx seeds and takes the top 5")
    w("  DISTINCT genomes; each is then confirmed on the 950xxx seeds and compared with the #178 `smart`")
    w("  and `prepare` bots on the same seeds.")
    w("- Raw runs: `runs/gen-*.csv` (per generation), `runs/final-pop.runs.csv` (ranking),")
    w("  `runs/confirm.runs.csv` (confirmation). The per-generation plain-words log is `log.md`.")
    w("- `build/` is a local artifact (gitignored); no game data is touched.\n")

    open(os.path.join(HERE, "report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("report.md written,", len(L), "lines")
    print("top means:", {("top%d" % k): round(summary["top%d" % k]["mean"], 2) for k in range(len(top))},
          "smart", round(smart, 2), "prepare", round(prepare, 2))


if __name__ == "__main__":
    main()
