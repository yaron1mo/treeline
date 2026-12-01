# Issue #98: regular soldier, straight walk frame: PixelLab polish (attempt 2)

## Result

**Terra's frame stays.** In attempt 2, I made no PixelLab generation. `straight-walk-01.png` is now Terra's prepared frame (`terra-80.png`), and it has the same pixels.

## Why there is no new generation

Astra's review of attempt 1 is REWORK. I did its numbered points:

| Point | Astra's text (short) | What I did |
|---|---|---|
| 1 | Keep Terra's approved frame for this step. Stop after attempt 1, as the spec requires. | Done. `straight-walk-01.png` = `terra-80.png` (identical pixels; the compare sheet shows this). No PixelLab call. |
| 2 | If Yaroslav reopens the polish, keep Terra's lower hand at its contact, with a visible skin edge. | Not started. Yaroslav did not reopen the polish. Terra's lower hand is in the frame without change. |
| 3 | Restore Terra's short grey highlight in the rifle. Check the rifle and both grips at 1×. | Done by point 1: Terra's grey highlight and both grips are in the frame without change. |

Other sources that say "stop":
- The spec, section Budget: "If it gives no clear improvement, stop and keep Terra."
- Claude's answers, Budget note: "If try 1 is not clearly better, stop and keep Terra's frame; do not spend try 2 on a small change."
- Yaroslav (13:34): if the polish is not clearly better at 1×, Terra's version stays.

**Conflict with the operator rules.** The operator rules for each try say: "make 3 PixelLab variants". Astra's point 1 says: stop. I followed Astra's point 1, because the operator also says "fix exactly its numbered points". Thus there are no `variant-<v>-attempt-2-raw.png` files and no guide/variant sheet for attempt 2.

## PixelLab calls

| # | Tool | Prompt | Mask or reference | Cost |
|---|---|---|---|---|
| — | `get_balance` (MCP), before | — | — | 0 |
| — | `get_balance` (MCP), after | — | — | 0 |

No generation call. Balance before: **1535.60** generations. Balance after: **1535.60** generations. Cost of attempt 2: **0**. Total for issue #98: **3.1** generations (limit: 20).

Pixel cleanup by hand or by script: **0 pixels**.

## What PixelLab did well, and its limits (from attempt 1)

Attempt 2 did not call PixelLab. These notes come from attempt 1 (BitForge, masked mode, 3 seeds):
- **Well:** the mask held (0 pixels changed outside the mask). No blur, no muzzle flash, no extra arm.
- **Limit:** with the A-clean palette as `color_image`, the gunmetal became olive. The palette has no neutral grey.
- **Limit:** all 3 variants lost the lower hand when the mask included it.
- **Limit:** at 80 × 80, a front-facing rifle is 2 px wide. BitForge did not make a distinct receiver, magazine and muzzle.

If Yaroslav reopens the polish (Astra point 2), a possible try: remove the lower hand and Terra's grey highlight from the white mask, so that they stay; remove `color_image` and do not run `reduce-colors` on the rifle, or add a gunmetal grey to the palette. Astra must write this as a new spec.

## Files

| File | What it is |
|---|---|
| `straight-walk-01.png` | Terra's frame, 80 × 80, transparent background (same as `terra-80.png`). |
| `compare.png` | Terra, Candidate (= Terra, kept), Recruit at 1×, 3× and 4× on `#6b7a4a`, with PASS/FAIL. Red marks at the left of the cells = baseline row 73. |
| `compare-attempt-1.png` | The attempt 1 compare sheet (renamed from `compare.png`). |
| Other files | From attempt 1, not changed. |

## Spec checks (candidate = Terra's frame)

| # | Check | Result |
|---|---|---|
| 1 | Same helmet-top row (24), boot-bottom row (73), body width (32 px) | PASS |
| 2 | Feet on the baseline at the same positions; the same boot leads | PASS |
| 3 | Terra's face, ears, plain olive helmet | PASS |
| 4 | Multicam visible; slim vest and shoulders | PASS |
| 5 | Rifle follows Terra's line; both hands touch it at the same places | PASS |
| 6 | Receiver, magazine, muzzle distinct at 4×; metal separates from skin at 1× | FAIL (known fault of Terra's frame; the parts are not distinct at 4×. The grey rifle separates from the skin at 1×.) |
| 7 | Closed dark 1 px edge, no light fringe | PASS |
| 8 | Edited metal and skin in compact groups of 2–3 tones | Not applicable (no edit) |

| # | Appearance check | Result |
|---|---|---|
| 1 | At 1×, the rifle and both hands are easier to see than in Terra | Not applicable (no polish; Terra stays) |
| 2 | At 1×, a soldier walks toward the viewer with the rifle ready | PASS |
| 3 | Arms look natural; no elbow lump; no thin forearm | PASS (Astra, attempt 1 review) |
| 4 | At 4×, each wrist joins its hand; the hands hold the rifle | PASS (Terra's two grips are kept) |
| 5 | At 1×, the frame reads as Terra's regular soldier | PASS |

## Decision

Terra's approved frame (`approved/regular/terra-ref/straight-walk-01-terra.png`) stays the current version for the regular straight walk. Issue #98 can close without a new frame, unless Yaroslav reopens the polish.
