using UnityEngine;

namespace Treeline.Render
{
    /// <summary>The drawn view of a unit. Drawn views face the viewer (straight) or front-left (diagonal, side).</summary>
    public enum UnitView { Straight, Diagonal, Side }

    /// <summary>
    /// One rule for all units (2026-12-14): the move direction picks the drawn view and the mirror.
    /// Field directions: x to the right, y down the screen (toward the defenders and the viewer).
    /// There are no back views yet, so a unit that moves up the screen shows its diagonal or side view.
    /// </summary>
    public static class UnitFacing
    {
        /// <summary>Angle of the move in degrees: 0 = down the screen, +90 = right, -90 = left, ±180 = up.</summary>
        public static float Angle(Vector2 fieldVelocity) =>
            Mathf.Atan2(fieldVelocity.x, fieldVelocity.y) * Mathf.Rad2Deg;

        /// <param name="hasSide">The unit has a drawn side view.</param>
        /// <param name="flip">True when the drawn (left-facing) view must be mirrored.</param>
        public static UnitView Pick(Vector2 fieldVelocity, bool hasSide, out bool flip)
        {
            float a = Angle(fieldVelocity);
            float abs = Mathf.Abs(a);
            flip = a > 0f;
            if (abs <= 22.5f) { flip = false; return UnitView.Straight; }
            if (abs <= 67.5f) return UnitView.Diagonal;
            if (abs <= 112.5f) return hasSide ? UnitView.Side : UnitView.Diagonal;
            // Moving away from the viewer: no back view is drawn.
            return hasSide ? UnitView.Side : UnitView.Diagonal;
        }

        public static string Name(UnitView view) =>
            view == UnitView.Straight ? "straight" : view == UnitView.Diagonal ? "diagonal" : "side";
    }
}
