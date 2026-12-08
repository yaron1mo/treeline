using System;
using System.Collections.Generic;

namespace Treeline.Sim
{
    /// <summary>
    /// A whole run of waves on one field, played in fixed steps, with every player action recorded so the run can be
    /// rewound to the start of an earlier wave (Yaroslav, 2026-11-17: "a button to replay earlier rounds").
    ///
    /// The battle is deterministic for a given seed, step length and order of actions, so rewinding builds a fresh
    /// battle and plays the recorded actions again, fast, up to the moment the wave before the chosen one was held.
    /// Between waves the run pays the kill rewards and the wave income and goes back to preparation.
    /// </summary>
    public sealed class Run
    {
        /// <summary>Length of one simulation step, seconds.</summary>
        public const float Dt = 1f / 30f;

        public enum ActKind { Place, Move, Sell, Waypoint, StartWave, Dig, Build, Call, Upgrade, Reinforce }

        public struct Act
        {
            public long Step;
            public ActKind Kind;
            public string UnitId;
            public int DefenderId;
            public float X, Y;
            /// <summary>Build: the angle the strip was turned to (#90).</summary>
            public float AngleDeg;
        }

        readonly Func<Battle> make;
        readonly WavePlan plan;
        readonly BattleRules rules;
        readonly List<Act> log = new List<Act>();
        long step;

        public Battle Battle { get; private set; }
        /// <summary>Waves held so far.</summary>
        public int WavesHeld { get; private set; }
        /// <summary>The run has ended: the line broke or the last wave was held.</summary>
        public bool Over { get; private set; }
        public bool Won { get; private set; }
        /// <summary>Kill money of the last held wave (paid at each kill, or when the wave was held with
        /// kill_reward_only_if_held TRUE).</summary>
        public float LastReward { get; private set; }
        /// <summary>True while a rewind is playing the record back (the game should not log or show messages).</summary>
        public bool Replaying { get; private set; }
        public IReadOnlyList<Act> Log => log;

        /// <summary>Called when a wave ends: the wave number and "held" or "lost".</summary>
        public event Action<int, string> WaveEnded;

        /// <param name="make">Builds a fresh battle for this run: same field, data and seed every time.</param>
        public Run(Func<Battle> make, WavePlan plan, BattleRules rules)
        {
            this.make = make;
            this.plan = plan;
            this.rules = rules ?? new BattleRules();
            Battle = make();
        }

        public int WaveCount => plan.WaveCount;

        // ---- player actions (recorded) ---------------------------------------------------------------------------

        public bool Place(string unitId, float x, float y, out Defender placed, out string why)
        {
            if (Over) { placed = null; why = "The run is over"; return false; }
            bool ok = Battle.TryPlace(unitId, x, y, out placed, out why);
            if (ok) Record(new Act { Kind = ActKind.Place, UnitId = unitId, X = x, Y = y });
            return ok;
        }

        public bool Move(int defenderId, float x, float y, out string why)
        {
            if (Over) { why = "The run is over"; return false; }
            bool ok = Battle.TryMove(defenderId, x, y, out why);
            if (ok) Record(new Act { Kind = ActKind.Move, DefenderId = defenderId, X = x, Y = y });
            return ok;
        }

        public bool Dig(float x, float y, out string why)
        {
            if (Over) { why = "The run is over"; return false; }
            bool ok = Battle.TryDig(x, y, out why);
            if (ok) Record(new Act { Kind = ActKind.Dig, X = x, Y = y });
            return ok;
        }

        /// <summary>Build wire or hedgehogs (any buildable obstacle row; #84). UnitId holds the obstacle id.</summary>
        public bool Build(string obstacleId, float x, float y, out string why) => Build(obstacleId, x, y, 0f, out why);

        /// <summary>Build a strip of wire or hedgehogs turned to an angle (#90; see <see cref="Battle.TryBuild(string, float, float, float, out string)"/>).</summary>
        public bool Build(string obstacleId, float x, float y, float angleDeg, out string why)
        {
            if (Over) { why = "The run is over"; return false; }
            bool ok = Battle.TryBuild(obstacleId, x, y, angleDeg, out why);
            if (ok) Record(new Act { Kind = ActKind.Build, UnitId = obstacleId, X = x, Y = y, AngleDeg = angleDeg });
            return ok;
        }

        /// <summary>Make a support call (howitzer; #84) on a point. UnitId holds the call's unit id.</summary>
        public bool Call(string unitId, float x, float y, out string why)
        {
            if (Over) { why = "The run is over"; return false; }
            bool ok = Battle.TryCallSupport(unitId, x, y, out why);
            if (ok) Record(new Act { Kind = ActKind.Call, UnitId = unitId, X = x, Y = y });
            return ok;
        }

        /// <summary>Upgrade a placed defender to the next step of its path (#88), between waves. UnitId holds the new row.</summary>
        public bool Upgrade(int defenderId, string toUnitId, out string why)
        {
            if (Over) { why = "The run is over"; return false; }
            bool ok = Battle.TryUpgrade(defenderId, toUnitId, out why);
            if (ok) Record(new Act { Kind = ActKind.Upgrade, DefenderId = defenderId, UnitId = toUnitId });
            return ok;
        }

        /// <summary>Call free reinforcements on a point during a wave (#184; see <see cref="Battle.CallReinforcements(float, float, out string)"/>).</summary>
        public bool CallReinforcements(float x, float y, out string why)
        {
            if (Over) { why = "The run is over"; return false; }
            bool ok = Battle.CallReinforcements(x, y, out why);
            if (ok) Record(new Act { Kind = ActKind.Reinforce, X = x, Y = y });
            return ok;
        }

        public bool Sell(int defenderId, out float refund)
        {
            refund = 0f;
            if (Over) return false;
            bool ok = Battle.TrySell(defenderId, out refund);
            if (ok) Record(new Act { Kind = ActKind.Sell, DefenderId = defenderId });
            return ok;
        }

        public bool SetWaypoint(int defenderId, float x, float y, out string why)
        {
            if (Over) { why = "The run is over"; return false; }
            bool ok = Battle.TrySetDroneWaypoint(defenderId, x, y, out why);
            if (ok) Record(new Act { Kind = ActKind.Waypoint, DefenderId = defenderId, X = x, Y = y });
            return ok;
        }

        /// <summary>Money the last <see cref="StartNextWave"/> paid for calling the wave early (#184).</summary>
        public float LastEarlyBonus { get; private set; }

        /// <summary>Start the next wave. Started while the gap between waves still runs, it is an early call (#184):
        /// seconds left × early_call_money_per_s is paid (<see cref="LastEarlyBonus"/>). False when there is nothing to
        /// start (a wave running, the run over).</summary>
        public bool StartNextWave()
        {
            int next = Battle.WaveNumber + 1;
            if (Over || Battle.Phase != BattlePhase.Preparation || next > plan.WaveCount) return false;
            // The seconds left are recorded, so a rewind pays the same bonus (the gap is real time, not steps).
            var a = new Act { Kind = ActKind.StartWave, X = Battle.SecondsToNextWave };
            Apply(a);
            Record(a);
            return true;
        }

        /// <summary>Same as <see cref="StartNextWave"/> (#184 API name).</summary>
        public bool CallNextWaveEarly() => StartNextWave();

        /// <summary>Count the gap between waves down (real time in preparation; #184).</summary>
        public void TickGap(float dt)
        {
            if (!Over) Battle.TickGap(dt);
        }

        void Record(Act a)
        {
            if (Replaying) return;
            a.Step = step;
            log.Add(a);
        }

        void Apply(Act a)
        {
            switch (a.Kind)
            {
                case ActKind.Place: Battle.TryPlace(a.UnitId, a.X, a.Y, out _, out _); break;
                case ActKind.Move: Battle.TryMove(a.DefenderId, a.X, a.Y, out _); break;
                case ActKind.Sell: Battle.TrySell(a.DefenderId, out _); break;
                case ActKind.Dig: Battle.TryDig(a.X, a.Y, out _); break;
                case ActKind.Build: Battle.TryBuild(a.UnitId, a.X, a.Y, a.AngleDeg, out _); break;
                case ActKind.Call: Battle.TryCallSupport(a.UnitId, a.X, a.Y, out _); break;
                case ActKind.Upgrade: Battle.TryUpgrade(a.DefenderId, a.UnitId, out _); break;
                case ActKind.Reinforce: Battle.CallReinforcements(a.X, a.Y, out _); break;
                case ActKind.Waypoint: Battle.TrySetDroneWaypoint(a.DefenderId, a.X, a.Y, out _); break;
                case ActKind.StartWave:
                    plan.Queue(Battle, Battle.WaveNumber + 1);
                    Battle.SecondsToNextWave = Math.Max(0f, a.X);
                    LastEarlyBonus = Battle.CallNextWaveEarly();
                    break;
            }
        }

        // ---- time ------------------------------------------------------------------------------------------------

        /// <summary>One fixed step of the battle, and the end of the wave when it comes.</summary>
        public void Tick()
        {
            if (Over || Battle.Phase != BattlePhase.Round) return;
            if (Battle.Outcome == BattleOutcome.Ongoing)
            {
                Battle.Step(Dt);
                step++;
            }
            if (Battle.Outcome == BattleOutcome.Lost)
            {
                Over = true;
                WaveEnded?.Invoke(Battle.WaveNumber, "lost");
            }
            else if (Battle.Outcome == BattleOutcome.Won && Battle.Attackers.Count == 0 && Battle.Pending == 0)
            {
                WavesHeld = Battle.WaveNumber;
                if (WavesHeld >= plan.WaveCount)
                {
                    Over = true;
                    Won = true;
                    WaveEnded?.Invoke(WavesHeld, "held");
                    return;
                }
                LastReward = Battle.WaveRewards;
                Battle.PayWave();
                Battle.BackToPreparation();
                WaveEnded?.Invoke(WavesHeld, "held");
            }
        }

        // ---- rewind ----------------------------------------------------------------------------------------------

        /// <summary>
        /// Go back to just before <paramref name="wave"/> started: money, defenders and the enemy's memory as they were
        /// when the wave before it was held. Everything recorded after that point is forgotten.
        /// </summary>
        public bool RewindTo(int wave)
        {
            if (wave < 1 || wave > WavesHeld + 1 || wave > plan.WaveCount) return false;
            var old = new List<Act>(log);
            Battle = make();
            step = 0;
            WavesHeld = 0;
            Over = false;
            Won = false;
            LastReward = 0f;
            LastEarlyBonus = 0f;
            log.Clear();
            Replaying = true;
            try
            {
                int i = 0;
                while (!AtStartOf(wave))
                {
                    if (i < old.Count && old[i].Step <= step)
                    {
                        Apply(old[i]);
                        log.Add(old[i]);
                        i++;
                        continue;
                    }
                    if (Battle.Phase != BattlePhase.Round || Over) break;   // the record ends here
                    Tick();
                }
            }
            finally { Replaying = false; }
            return AtStartOf(wave);
        }

        bool AtStartOf(int wave) => !Over && WavesHeld == wave - 1 && Battle.Phase == BattlePhase.Preparation;
    }
}
