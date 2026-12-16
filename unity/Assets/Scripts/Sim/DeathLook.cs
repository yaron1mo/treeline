namespace Treeline.Sim
{
    /// <summary>Death set (Yaroslav, 2026-12-16; docs/design/art-pipeline.md section 5): the death group for a death
    /// event. Render keeps the drawn variants of each group and picks one at random, so a crowd does not die the same way.
    /// Pure data, no combat effect.</summary>
    public static class DeathLook
    {
        public const string SniperHead = "sniper_head", SniperBody = "sniper_body", BulletHead = "bullet_head",
            BulletBody = "bullet_body", BlastFar = "blast_far", BlastNear = "blast_near", BlastCentre = "blast_centre",
            Fpv = "fpv", None = "";

        public static string Group(DeathEvent e)
        {
            switch (e.Cause)
            {
                case DeathCause.Sniper: return e.Region == DeathRegion.Head ? SniperHead : SniperBody;
                case DeathCause.Rifle:
                case DeathCause.MachineGun: return e.Region == DeathRegion.Head ? BulletHead : BulletBody;
                case DeathCause.Explosive:
                    if (e.Weapon == "fpv") return Fpv;
                    switch (e.Zone)
                    {
                        case BlastZone.Centre: return BlastCentre;
                        case BlastZone.Near: return BlastNear;
                        default: return BlastFar;
                    }
                default: return None;
            }
        }

        /// <summary>True when the death throws the body away from a blast point (the art is drawn with the blast at the
        /// lower right of the diagonal view; Render mirrors it by the push direction).</summary>
        public static bool IsBlast(string group) => group == BlastFar || group == BlastNear || group == BlastCentre || group == Fpv;
    }
}
