// Between-waves shopping bot for balance runs (#88): with the battle economy (Battle.PayWave: kill rewards and
// wave_income) the bot buys units of its slot types and buys the next step of a unit's path (units.csv requires,
// Battle.TryUpgrade, veteran discount included). Pure C# over Treeline.Sim, like the other tools.
//
// A slot is a unit type, not one unit (docs/design/squad-selection.md 3.1: "one slot holds one unit type with its
// upgrade path; the player can build many units of that type in the battle, for money"; progression.md: 6 slots,
// one shared set). Recon drones have their own slot with their own count. So the bot buys as many units of its
// types as the money allows, in the order of its squad list, the list repeated (a type that appears twice in the
// list is bought twice as often); lost units are bought again first.
//
// Use (tools/balance/EndlessModel.cs or any harness), once at the start and after every held wave:
//     var shop = new WaveShop(units, squad, id => Place(b, units, vision, id, rng)) { Slots = 6, ReconSlots = 1 };
//     shop.Spend(b);                      // at the start: buys what the start budget allows
//     ... wave held ...
//     b.PayWave();                        // kill rewards + wave_income, xp for every unit on the field
//     b.BackToPreparation();
//     shop.Slots = slots; shop.Spend(b);  // refill lost units, fill new slots, upgrade
// Placing is left to the harness (it knows the map: terrain spots, lanes).
using System;
using System.Collections.Generic;
using Treeline.Sim;

public sealed class WaveShop
{
    /// <summary>The buying order, repeated. Its first <see cref="Slots"/> different types (recon drones aside) are
    /// the squad's slots. A wish is met by that unit or any later step of its path (a "rifle_squad" wish is met by a
    /// marksman).</summary>
    public readonly List<string> Squad;
    /// <summary>Unit type slots (recon drones not counted).</summary>
    public int Slots = 6;
    /// <summary>Recon drones may not be more than this (their own slot with its own count).</summary>
    public int ReconSlots = 1;
    /// <summary>The list is repeated at most this many times (a safety cap; placement room is the real one).</summary>
    public int MaxRepeats = 30;
    /// <summary>Preferred next steps, best first (e.g. machine_gun before sniper). A unit whose next steps are not in
    /// the list takes its first one when <see cref="AnyPath"/> is set, otherwise it is not upgraded.</summary>
    public List<string> Paths = new List<string>();
    public bool AnyPath = true;
    /// <summary>Spend on upgrades before buying missing units (default: fill the squad first).</summary>
    public bool UpgradeFirst;
    /// <summary>Stop buying at the first wish it cannot afford (save for it) instead of buying a cheaper later one.</summary>
    public bool SaveForNext;
    /// <summary>Money the bot keeps back after shopping.</summary>
    public float Reserve;

    public int Bought, Upgraded;
    public float SpentOnUnits, SpentOnUpgrades;

    readonly UnitTable units;
    readonly Func<string, bool> place;

    public WaveShop(UnitTable units, IEnumerable<string> squad, Func<string, bool> place)
    {
        this.units = units;
        Squad = new List<string>(squad);
        this.place = place;
    }

    /// <summary>Spend the budget: buy missing units into free slots and upgrade along paths, until nothing more fits.</summary>
    public void Spend(Battle b)
    {
        for (int pass = 0; pass < 64; pass++)
        {
            bool did = UpgradeFirst ? (UpgradeOne(b) || BuyOne(b)) : (BuyOne(b) || UpgradeOne(b));
            if (!did) return;
        }
    }

    /// <summary>The slot types now: the first <see cref="Slots"/> different non-recon ids of the list.</summary>
    public List<string> Types()
    {
        var types = new List<string>();
        foreach (var id in Squad)
            if (!IsRecon(id) && !types.Exists(t => t.Equals(id, StringComparison.OrdinalIgnoreCase)) && types.Count < Slots)
                types.Add(id);
        return types;
    }

    // The first wish of the repeated list that no unit meets and the money covers. With SaveForNext the bot stops at
    // the first wish it cannot afford instead (a dear unit is saved for, not skipped).
    bool BuyOne(Battle b)
    {
        var types = Types();
        int recon = 0;
        var present = new List<string>();
        foreach (var d in b.Defenders) { present.Add(d.Def.Id); if (IsRecon(d.Def.Id)) recon++; }
        foreach (var d in b.Wounded) { present.Add(d.Def.Id); if (IsRecon(d.Def.Id)) recon++; }
        for (int k = 0; k < MaxRepeats; k++)
            foreach (var wish in Squad)
            {
                bool isRecon = IsRecon(wish);
                if (!isRecon && !types.Exists(t => t.Equals(wish, StringComparison.OrdinalIgnoreCase))) continue;
                int met = present.FindIndex(id => IsStepOf(id, wish));
                if (met >= 0) { present.RemoveAt(met); continue; }
                if (isRecon) { if (recon >= ReconSlots) continue; }
                float cost = b.CostOf(wish);
                if (cost + Reserve > b.Budget) { if (SaveForNext) return false; continue; }
                if (!place(wish)) { if (isRecon) continue; return false; }
                Bought++;
                SpentOnUnits += cost;
                return true;
            }
        return false;
    }

    // One upgrade: veterans first (their discount), then the units that killed most.
    bool UpgradeOne(Battle b)
    {
        var order = new List<Defender>(b.Defenders);
        order.Sort((x, y) => x.VeteranLevel != y.VeteranLevel ? y.VeteranLevel.CompareTo(x.VeteranLevel)
            : x.Kills != y.Kills ? y.Kills.CompareTo(x.Kills) : x.Id.CompareTo(y.Id));
        foreach (var d in order)
        {
            var to = NextStep(b, d);
            if (to == null) continue;
            float cost = b.UpgradeCost(d, to);
            if (cost + Reserve > b.Budget) continue;
            if (!b.TryUpgrade(d.Id, to, out _)) continue;
            Upgraded++;
            SpentOnUpgrades += cost;
            return true;
        }
        return false;
    }

    string NextStep(Battle b, Defender d)
    {
        var steps = b.UpgradesOf(d);
        if (steps.Count == 0) return null;
        foreach (var p in Paths)
            foreach (var s in steps)
                if (s.Id.Equals(p, StringComparison.OrdinalIgnoreCase)) return s.Id;
        return AnyPath ? steps[0].Id : null;
    }

    static bool IsRecon(string id) => id.Equals("recon_drone", StringComparison.OrdinalIgnoreCase);

    // True when unit id is the wish itself or a later step of its path (requires chain).
    bool IsStepOf(string id, string wish)
    {
        for (int guard = 0; guard < 8 && id.Length > 0; guard++)
        {
            if (id.Equals(wish, StringComparison.OrdinalIgnoreCase)) return true;
            if (!units.TryGet(id, out var u)) return false;
            id = u.Requires;
        }
        return false;
    }
}
