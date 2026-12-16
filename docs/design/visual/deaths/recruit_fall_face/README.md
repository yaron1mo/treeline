# Recruit fall face

Use the PNG sheets for the game. Both sheets use [the same frame data](meta.json).

| Direction | Game sheet | Preview at 4× |
| --- | --- | --- |
| Southwest | [Diagonal](unit_recruit_diagonal_death_fall_face.png) | [Diagonal GIF](preview.gif) |
| South | [Straight](unit_recruit_straight_death_fall_face.png) | [Straight GIF](preview_straight.gif) |

Each sheet has 24 transparent 160 × 160 px frames in one row. The ground point is `[80, 114]`. Play at 12.5 frames per second. Hold frame 23. Mirror the diagonal view for southeast.

| Frames | Action |
| --- | --- |
| 0–2 | The first walk pose stays still. |
| 3–5 | The hit makes a small grey-green puff. The recruit recoils. |
| 6–8 | The recruit folds forward. |
| 9–12 | The recruit falls on the face. The helmet slips off. |
| 13–17 | The helmet rolls and slows down. |
| 18–23 | The body and helmet stay at rest. |

The preview background is `#938E7A`. The [source drawings](source/) are image-model redraws of the M4 recruit. The helmet uses the M4 helmet layer and has a separate motion track. The walk pose comes from the approved headshot sheets on `claude/death-set`. These are review assets; they are not yet in Unity.
