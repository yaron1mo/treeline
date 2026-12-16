# Recruit fall back

Use the PNG sheets for the game. Both sheets use [the same frame data](meta.json).

| Direction | Game sheet | Preview at 4× |
| --- | --- | --- |
| Southwest | [Diagonal](unit_recruit_diagonal_death_fall_back.png) | [Diagonal GIF](preview.gif) |
| South | [Straight](unit_recruit_straight_death_fall_back.png) | [Straight GIF](preview_straight.gif) |

Each sheet has 24 transparent 160 × 160 px frames in one row. The ground point is `[80, 114]`. Play at 12.5 frames per second. Hold frame 23. Mirror the diagonal view for southeast.

| Frames | Action |
| --- | --- |
| 0–2 | The first walk pose stays still. |
| 3–5 | The hit makes a small grey-green puff. The recruit recoils. |
| 6–12 | The recruit falls back. |
| 13–23 | The body rests on the ground. |

The preview background is `#938E7A`. The [source drawings](source/) are image-model redraws of the M4 recruit. The walk pose comes from the approved headshot sheets on `claude/death-set`. These are review assets; they are not yet in Unity.
