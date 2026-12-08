#!/usr/bin/env python3
"""Build the issue #189 harness EndlessModel.cs from the #178 harness (make_harness_178.py):

the rerun of the 8 test levels with the new economy (#183/#184, PR #188 merged). The only
model change is the simple active policy of #184, which the Sim now supports (wave_gap_s,
early_call_money_per_s, reinforce_* in battle_rules.csv):

- early call: between waves no attacker is alive, so the bot calls the next wave early right
  after it has shopped (ActiveBot.GapUsedS = 0: the whole gap is left, the full bonus is paid);
- reinforcements: ActiveBot.Step calls them once the line has taken damage in the wave.

The runs.csv output gains three columns: early_calls, early_bonus, reinforce_calls.

Usage: make_harness_189.py <path to the #178 EndlessModel.cs> <out EndlessModel.cs>
"""

import sys


def main():
    src = open(sys.argv[1], encoding="utf-8").read()

    def rep(old, new, count=1):
        nonlocal src
        n = src.count(old)
        assert n == count, "expected %d occurrence(s), found %d: %r" % (count, n, old[:90])
        src = src.replace(old, new)

    # RunResult: the #189 counters
    rep("        public float GameTimeS;            // issue #148: sum of the wave durations (first spawn to the wave decided)\n",
        "        public float GameTimeS;            // issue #148: sum of the wave durations (first spawn to the wave decided)\n"
        "        public int EarlyCalls;             // issue #189: waves started by an early call (#184 policy)\n"
        "        public float EarlyBonus;           // issue #189: money paid by the early calls (early_call_money_per_s)\n"
        "        public int ReinforceCalls;         // issue #189: reinforcement calls (#184 policy)\n")

    # runs.csv header and row: the three new columns at the end (analyze.py reads by name)
    rep('var runs = new StringBuilder("run_id,phase,strategy,seed,squad,node_order,fort,last_wave,points_left,nodes_bought,cost_spent,line_damage,defenders_left,howitzer_damage,error,earned,stars_earned,bought,upgraded,veterans,wounded,fallen,upgrades,game_time_s\\n");',
        'var runs = new StringBuilder("run_id,phase,strategy,seed,squad,node_order,fort,last_wave,points_left,nodes_bought,cost_spent,line_damage,defenders_left,howitzer_damage,error,earned,stars_earned,bought,upgraded,veterans,wounded,fallen,upgrades,game_time_s,early_calls,early_bonus,reinforce_calls\\n");')
    rep('"{0},{1},{2},{3},{4},{5},{6},{7},{8},{9},{10:0},{11:0.#},{12},{13},{14:0.#},{15},{16},{17},{18},{19},{20},{21},{22},{23:0.##}\\n",',
        '"{0},{1},{2},{3},{4},{5},{6},{7},{8},{9},{10:0},{11:0.#},{12},{13},{14:0.#},{15},{16},{17},{18},{19},{20},{21},{22},{23:0.##},{24},{25:0.#},{26}\\n",')
    rep("                r.GameTimeS));\n",
        "                r.GameTimeS, r.EarlyCalls, r.EarlyBonus, r.ReinforceCalls));\n")

    # the #184 active bot, simple policy (GapUsedS = 0: call as soon as we have shopped)
    rep("        var b = new Battle(grid, units, budget, vision, armour, mr.LineHealth, spec.Seed, rules);\n",
        "        var b = new Battle(grid, units, budget, vision, armour, mr.LineHealth, spec.Seed, rules);\n"
        "        var activeBot = new ActiveBot(field.Width, field.Height) { GapUsedS = 0f };   // #189: the simple #184 policy\n")

    # wave start: queue with directions as before, then call early instead of a plain StartRound
    rep("            b.StartRound();\n",
        "            // #189: the simple #184 policy - between waves no attacker is alive, so call the next wave\n"
        "            // early right after shopping (GapUsedS = 0: the whole gap counts as left, full bonus).\n"
        "            b.TickGap(b.Attackers.Count == 0 ? 0f : b.SecondsToNextWave);\n"
        "            float earlyBonus = b.CallNextWaveEarly();\n"
        "            if (earlyBonus > 0f) res.EarlyCalls++;\n"
        "            res.EarlyBonus += earlyBonus;\n"
        "            if (b.Phase == BattlePhase.Preparation) b.StartRound();\n")

    # during the wave: reinforcements when the line has taken damage (#184 policy)
    rep("                b.Step(Dt);\n                steps++;\n",
        "                b.Step(Dt);\n                if (activeBot.Step(b)) res.ReinforceCalls++;   // #189: reinforcements when the line takes damage\n"
        "                steps++;\n")

    open(sys.argv[2], "w", encoding="utf-8").write(src)
    print("harness written: %d lines -> %s" % (src.count("\n") + 1, sys.argv[2]))


if __name__ == "__main__":
    main()
