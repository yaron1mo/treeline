using System;
using System.Collections.Generic;
using System.Globalization;

namespace Treeline.Sim
{
    /// <summary>Battle-wide numbers (unity/Assets/Data/battle_rules.csv). Defaults match the shipped file.</summary>
    public sealed class BattleRules
    {
        public float LineHealth = 20f;
        public float RunSpeedMultiplier = 3f;
        public float EvadeLengthWeight = 0.1f;
        public float DangerWeight = 1000f;
        public float MemoryDecayPerWave = 0.3f;
        public float MemoryForgetBelow = 0.25f;
        public float RouteChoiceSlack = 0.1f;
        /// <summary>Squads (#153): the route cost near an earlier squad's lane of the same wave is multiplied by 1 + this,
        /// so the next squad comes from another side when the field allows it. 0 = squads do not spread.</summary>
        public float GroupRouteSpreadCost;
        /// <summary>Squads (#153): how far from an earlier squad's lane the extra cost reaches, metres.</summary>
        public float GroupRouteSpreadM = 10f;
        public bool DismountBlastKills = true;
        /// <summary>Direct fire hits only what the shooter itself sees; shared vision then serves indirect fire (mortars) only.</summary>
        public bool DirectFireNeedsOwnSight;
        /// <summary>Direct fire at a target the side sees also needs a clear line from the shooter (Yaroslav, 2026-11-17).</summary>
        public bool DirectFireNeedsLineOfSight;
        /// <summary>Drones in the air are lost when their operator dies.</summary>
        public bool DroneLostWithOperator = true;
        /// <summary>How wrongly a shooter judges a moving target's speed when leading it (standard deviation, share of the speed).</summary>
        public float LeadError = 0.15f;
        /// <summary>Height bomber drones drop their grenades from.</summary>
        public float DroneAltitudeM = 30f;
        /// <summary>When guidance fails, the round lands about this far from the target (0.5x to 1.5x).</summary>
        public float GuidedMissM = 6f;
        /// <summary>A shooter who does not clearly see its target (seen chance below 1) aims this far off, on average.</summary>
        public float BlindAimErrorM = 4f;
        /// <summary>Area fire with spread_m: share of rounds landing in each equally wide ring, inner to outer.</summary>
        public float[] SpreadRingShares = { 0.4f, 0.35f, 0.25f };
        /// <summary>How long an enemy spotter (recon UAV) stays over its spot before flying out.</summary>
        public float AviationLoiterS = 20f;
        /// <summary>Aircraft weave: a shooter aiming at one is off by about this much (standard deviation).</summary>
        public float AircraftEvasionM = 1f;
        /// <summary>Budget at the start of a run (playtest economy, 2026-11-16).</summary>
        public float StartBudget = 800f;
        /// <summary>Budget added after each wave the defence holds.</summary>
        public float WaveIncome = 300f;
        /// <summary>Share of a defender's build_cost given back when it is removed.</summary>
        public float SellRefund = 0.5f;
        /// <summary>Peak bonus (#184): every this many waves (5, 10, ...) a held wave pays <see cref="PeakBonusMoney"/>. 0 = off.</summary>
        public float PeakBonusEvery;
        /// <summary>Peak bonus: money for holding a peak wave, on top of wave_income.</summary>
        public float PeakBonusMoney;
        /// <summary>Reinforcements (#184): the units.csv id of the free unit the player can call during a wave. Empty = off.</summary>
        public string ReinforceUnit = "";
        /// <summary>Reinforcements: how many units come with one call.</summary>
        public float ReinforceCount;
        /// <summary>Reinforcements: seconds of wave time before the next call.</summary>
        public float ReinforceCooldownS;
        /// <summary>Reinforcements: seconds they stay on the field (they also leave when the wave ends).</summary>
        public float ReinforceLifetimeS;
        /// <summary>Share given back for a defender bought in the build phase that is still running (#184; 1 = full).</summary>
        public float SellRefundSamePhase = 1f;
        /// <summary>Early call (#184, #183 item 1): seconds of the gap between waves; the countdown starts when a wave is
        /// held. Calling the next wave before it runs out pays <see cref="EarlyCallMoneyPerS"/> per second left. 0 = no gap.</summary>
        public float WaveGapS;
        /// <summary>Early call: money per second left in the gap when the player starts the next wave early (rounded down).</summary>
        public float EarlyCallMoneyPerS;
        /// <summary>Share of an attacker's threat_value paid for killing it.</summary>
        public float KillRewardShare = 0f;
        /// <summary>TRUE: kill rewards are kept until the wave is held (Battle.PayWave), so a wave that breaks the line
        /// pays nothing for its kills (the old rule). FALSE (#184, Yaroslav 2026-12-07): every kill is paid at once.</summary>
        public bool KillRewardOnlyIfHeld;
        /// <summary>Multiplier on the ground speed of every attacker (battle_rules attacker_move_mult; aircraft, projectiles and defenders do not change).</summary>
        public float AttackerMoveMult = 1f;
        /// <summary>Pay kills of one type as a crowd: value × n^group_threat_exponent (battle_rules kill_reward_group_discount).</summary>
        public bool KillRewardGroupDiscount;
        /// <summary>Defenders may stand only from this share of the field's depth down to our line (0 = anywhere).</summary>
        public float PlacementZoneStart = 0.35f;
        /// <summary>Closed strips along the left and right edges of the field, metres (2026-11-17).</summary>
        public float EdgeMarginM;
        /// <summary>Assault line: how wide infantry spreads across the route, metres (2026-11-17).</summary>
        public float LineWidthM = 50f;
        /// <summary>Assault line: how wide vehicles spread across the route, metres.</summary>
        public float LineWidthVehicleM = 30f;
        /// <summary>Assault line: speed multiplier (they move in bounds, covering each other).</summary>
        public float LineSpeedMult = 0.75f;
        /// <summary>Column: infantry steps up to this far beside the route, so they do not walk inside each other.</summary>
        public float ColumnJitterM = 1.5f;
        /// <summary>Squad style column (units.csv squad_style, #153): a member keeps at least this far from the members
        /// ahead of it, so one drone or grenade kills at most one.</summary>
        public float ColumnSpacingM = 8f;
        /// <summary>Squad styles (units.csv squad_style, #153) are used. FALSE = every unit moves as before (for tests of
        /// the default movement).</summary>
        public bool SquadStyles = true;
        /// <summary>Squad style column: speed multiplier.</summary>
        public float ColumnSpeedMult = 1.1f;
        /// <summary>Squad style herd: the clump's half-width grows by this much per living member, metres.</summary>
        public float HerdRadiusPerUnitM = 0.6f;
        /// <summary>Squad style herd: how often (on average) a member picks a new place in the clump, seconds.</summary>
        public float HerdJostleS = 1.5f;
        /// <summary>Squad style herd: a member further than the clump's radius ahead of (behind) the herd's middle walks
        /// this share slower (faster), so the herd stays a clump.</summary>
        public float HerdGatherMult = 0.3f;
        /// <summary>Squad style bounding: how far a running half runs before it stops and the other half runs, metres.</summary>
        public float BoundDistanceM = 25f;
        /// <summary>Squad style bounding: the squad bounds while a member fired or was hit within this many seconds.</summary>
        public float BoundContactS = 6f;
        /// <summary>Squad style bounding: a running member that is hit drops into cover (tree belt, trench) this near.</summary>
        public float BoundCoverM = 10f;
        /// <summary>Direct fire is held when one of the shooter's own side stands within this many metres of the line
        /// of fire (a column shoots with its front only).</summary>
        public float FriendlyBlockM = 1.5f;
        /// <summary>A dug trench: radius of the firing position, metres (Yaroslav 2026-11-17).</summary>
        public float TrenchRadiusM = 3f;
        /// <summary>A radio drone entering an EW station's zone loses its link and falls with this chance (one roll per
        /// drone and station; #84, unit-roster.md section 4).</summary>
        public float EwLinkLossChance = 0.8f;
        /// <summary>Experience for a kill: the attacker's threat_value times this (#88).</summary>
        public float XpPerThreat;
        /// <summary>Experience for every defender on the field when a wave is held (#88).</summary>
        public float XpPerWaveHeld;
        /// <summary>Experience needed for veteran level 1, 2, 3 (#88). Empty = no veterans.</summary>
        public float[] VeteranXp = new float[0];
        /// <summary>Share taken off the next upgrade at veteran level 1, 2, 3 (#88; decided range 50-80%).</summary>
        public float[] VeteranUpgradeDiscount = new float[0];
        /// <summary>Held waves a wounded veteran misses before it is back on the field (#88).</summary>
        public float VeteranWoundedRestWaves = 1f;
        /// <summary>Wave generator: threat of n attackers of one type in a wave = threat_value × n^this (#90). 1 = linear.</summary>
        public float GroupThreatExponent = 1f;
        /// <summary>Route finding (#90): cells closer than this to the field side, a closed edge strip or anything a unit
        /// cannot cross cost more, so routes keep off edges and obstacle contours. 0 = off.</summary>
        public float EdgeAvoidM;
        /// <summary>Extra route cost of a cell right at such an edge (1 = one more cell of open ground); it falls to 0 at
        /// <see cref="EdgeAvoidM"/>. Walking speed does not change.</summary>
        public float EdgeAvoidCost;
        /// <summary>Steering (#90): a unit with a turn limit closes this share of its distance to its route point per
        /// second on top of the route speed.</summary>
        public float SteerCatchUpPerS = 2f;
        /// <summary>Steering: a unit further than this from its route point is put back on it (it never wanders off).</summary>
        public float SteerLeashM = 6f;
        /// <summary>Death looks only (#158, death set 2026-12-16): chance that a rifle, marksman or machine gun kill is a
        /// head shot. Snipers use their accuracy instead. It never changes a combat roll.</summary>
        public float DeathHeadChanceBullet = 0.15f;
        /// <summary>Death looks only: a blast victim nearer than this share of the blast radius is in the Centre zone.</summary>
        public float DeathBlastCentreShare = 0.25f;
        /// <summary>Death looks only: a blast victim nearer than this share (and not in the Centre) is in the Near zone; else Far.</summary>
        public float DeathBlastNearShare = 0.6f;

        public static BattleRules Parse(string csv)
        {
            var r = new BattleRules();
            var rows = Csv.Parse(csv);
            var values = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            for (int n = 1; n < rows.Count; n++)
                if (rows[n].Length >= 2 && rows[n][0].Trim().Length > 0) values[rows[n][0].Trim()] = rows[n][1].Trim();

            r.LineHealth = Num(values, "line_health", r.LineHealth);
            r.RunSpeedMultiplier = Num(values, "run_speed_multiplier", r.RunSpeedMultiplier);
            r.EvadeLengthWeight = Num(values, "evade_length_weight_s_per_m", r.EvadeLengthWeight);
            r.DangerWeight = Num(values, "danger_weight_m_per_hp", r.DangerWeight);
            r.MemoryDecayPerWave = Num(values, "memory_decay_per_wave", r.MemoryDecayPerWave);
            r.MemoryForgetBelow = Num(values, "memory_forget_below", r.MemoryForgetBelow);
            r.RouteChoiceSlack = Num(values, "route_choice_slack", r.RouteChoiceSlack);
            r.GroupRouteSpreadCost = Num(values, "group_route_spread_cost", r.GroupRouteSpreadCost);
            r.GroupRouteSpreadM = Num(values, "group_route_spread_m", r.GroupRouteSpreadM);
            r.DismountBlastKills = Flag(values, "dismount_blast_kills", r.DismountBlastKills);
            r.DirectFireNeedsOwnSight = Flag(values, "direct_fire_needs_own_sight", r.DirectFireNeedsOwnSight);
            r.DirectFireNeedsLineOfSight = Flag(values, "direct_fire_needs_line_of_sight", r.DirectFireNeedsLineOfSight);
            r.DroneLostWithOperator = Flag(values, "drone_lost_with_operator", r.DroneLostWithOperator);
            r.LeadError = Num(values, "lead_error", r.LeadError);
            r.DeathHeadChanceBullet = Num(values, "death_head_chance_bullet", r.DeathHeadChanceBullet);
            r.DeathBlastCentreShare = Num(values, "death_blast_centre_share", r.DeathBlastCentreShare);
            r.DeathBlastNearShare = Num(values, "death_blast_near_share", r.DeathBlastNearShare);
            r.DroneAltitudeM = Num(values, "drone_altitude_m", r.DroneAltitudeM);
            r.GuidedMissM = Num(values, "guided_miss_m", r.GuidedMissM);
            r.BlindAimErrorM = Num(values, "blind_aim_error_m", r.BlindAimErrorM);
            r.AviationLoiterS = Num(values, "aviation_loiter_s", r.AviationLoiterS);
            r.AircraftEvasionM = Num(values, "aircraft_evasion_m", r.AircraftEvasionM);
            r.StartBudget = Num(values, "start_budget", r.StartBudget);
            r.WaveIncome = Num(values, "wave_income", r.WaveIncome);
            r.SellRefund = Num(values, "sell_refund", r.SellRefund);
            r.SellRefundSamePhase = Num(values, "sell_refund_same_phase", r.SellRefundSamePhase);
            r.PeakBonusEvery = Num(values, "peak_bonus_every", r.PeakBonusEvery);
            r.PeakBonusMoney = Num(values, "peak_bonus_money", r.PeakBonusMoney);
            r.ReinforceUnit = values.TryGetValue("reinforce_unit", out var ru) ? ru : r.ReinforceUnit;
            r.ReinforceCount = Num(values, "reinforce_count", r.ReinforceCount);
            r.ReinforceCooldownS = Num(values, "reinforce_cooldown_s", r.ReinforceCooldownS);
            r.ReinforceLifetimeS = Num(values, "reinforce_lifetime_s", r.ReinforceLifetimeS);
            r.KillRewardShare = Num(values, "kill_reward_share", r.KillRewardShare);
            r.KillRewardOnlyIfHeld = Flag(values, "kill_reward_only_if_held", r.KillRewardOnlyIfHeld);
            r.WaveGapS = Num(values, "wave_gap_s", r.WaveGapS);
            r.EarlyCallMoneyPerS = Num(values, "early_call_money_per_s", r.EarlyCallMoneyPerS);
            r.AttackerMoveMult = Num(values, "attacker_move_mult", r.AttackerMoveMult);
            r.KillRewardGroupDiscount = values.TryGetValue("kill_reward_group_discount", out var krg) && krg.Trim().ToUpperInvariant() == "TRUE";
            r.PlacementZoneStart = Num(values, "placement_zone_start", r.PlacementZoneStart);
            r.EdgeMarginM = Num(values, "edge_margin_m", r.EdgeMarginM);
            r.LineWidthM = Num(values, "line_width_m", r.LineWidthM);
            r.LineWidthVehicleM = Num(values, "line_width_vehicle_m", r.LineWidthVehicleM);
            r.LineSpeedMult = Num(values, "line_speed_mult", r.LineSpeedMult);
            r.ColumnJitterM = Num(values, "column_jitter_m", r.ColumnJitterM);
            r.SquadStyles = Flag(values, "squad_styles", r.SquadStyles);
            r.ColumnSpacingM = Num(values, "column_spacing_m", r.ColumnSpacingM);
            r.ColumnSpeedMult = Num(values, "column_speed_mult", r.ColumnSpeedMult);
            r.HerdRadiusPerUnitM = Num(values, "herd_radius_per_unit_m", r.HerdRadiusPerUnitM);
            r.HerdJostleS = Num(values, "herd_jostle_s", r.HerdJostleS);
            r.HerdGatherMult = Num(values, "herd_gather_mult", r.HerdGatherMult);
            r.BoundDistanceM = Num(values, "bound_distance_m", r.BoundDistanceM);
            r.BoundContactS = Num(values, "bound_contact_s", r.BoundContactS);
            r.BoundCoverM = Num(values, "bound_cover_m", r.BoundCoverM);
            r.FriendlyBlockM = Num(values, "friendly_block_m", r.FriendlyBlockM);
            r.TrenchRadiusM = Num(values, "trench_radius_m", r.TrenchRadiusM);
            r.EwLinkLossChance = Num(values, "ew_link_loss_chance", r.EwLinkLossChance);
            r.XpPerThreat = Num(values, "xp_per_threat", r.XpPerThreat);
            r.XpPerWaveHeld = Num(values, "xp_per_wave_held", r.XpPerWaveHeld);
            r.VeteranWoundedRestWaves = Num(values, "veteran_wounded_rest_waves", r.VeteranWoundedRestWaves);
            r.EdgeAvoidM = Num(values, "edge_avoid_m", r.EdgeAvoidM);
            r.EdgeAvoidCost = Num(values, "edge_avoid_cost", r.EdgeAvoidCost);
            r.SteerCatchUpPerS = Num(values, "steer_catch_up_per_s", r.SteerCatchUpPerS);
            r.SteerLeashM = Num(values, "steer_leash_m", r.SteerLeashM);
            r.GroupThreatExponent = Num(values, "group_threat_exponent", r.GroupThreatExponent);
            r.SpreadRingShares = Nums(values, "spread_ring_shares", r.SpreadRingShares);
            r.VeteranXp = Nums(values, "veteran_xp", r.VeteranXp);
            r.VeteranUpgradeDiscount = Nums(values, "veteran_upgrade_discount", r.VeteranUpgradeDiscount);
            return r;
        }

        // A list of numbers in one cell, separated by spaces.
        static float[] Nums(Dictionary<string, string> v, string key, float[] fallback)
        {
            if (!v.TryGetValue(key, out var s) || s.Length == 0) return fallback;
            var parts = s.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
            var a = new float[parts.Length];
            for (int i = 0; i < parts.Length; i++) a[i] = float.Parse(parts[i], CultureInfo.InvariantCulture);
            return a;
        }

        static bool Flag(Dictionary<string, string> v, string key, bool fallback) =>
            v.TryGetValue(key, out var s) && s.Length > 0 ? s.Equals("TRUE", StringComparison.OrdinalIgnoreCase) : fallback;

        static float Num(Dictionary<string, string> v, string key, float fallback) =>
            v.TryGetValue(key, out var s) && s.Length > 0 ? float.Parse(s, CultureInfo.InvariantCulture) : fallback;
    }
}
