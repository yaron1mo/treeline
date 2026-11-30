# Issue 87, attempt 2: report (operator)

## Result: STOPPED BEFORE THE PAID BATCH (budget hold). Guide and mask are ready.

I did not send the paid PixelLab calls. I made 0 PixelLab generations. This is a stop before the art work. It is not a REWORK of art.

## Fixes from the Astra review (attempt 1)

| # | Fix | Status |
|---|---|---|
| 1 | Get Yaroslav's approval for a cap of 31 generations before the batch | **Open.** The issue has no cap raise from Yaroslav (checked with `gh issue view 87` at the start of this attempt). I cannot give this approval. I posted an issue comment that asks for it. |
| 2 | Make the 80 × 80 px guide and mask from `straight-rifle-wip2.png`, 22° turn | **Done** (free, no PixelLab call). See below. |
| 3 | Make the 3 variants, raw and palette-reduced | Not done. It needs fix 1 (30.1 generations > cap 12). |
| 4 | `compare.png` start | candidate | Not done. No candidate. |
| 5 | Barrel lines and changed-pixel count on the sheet | Not done for a candidate. The guide lines are measured below. |
| 6 | 3× preview, `REPORT.md`, `straight-ready-01.png` | Not done. No candidate. `straight-ready-01.png` stays empty, as the spec says. |

## Files made in this attempt

| File | Contents |
|---|---|
| `try-1/guide.png` | 80 × 80 px. Copy of the start frame with flat blocks from the A-clean palette: old barrel tip (x 44–49, rows 49–53) covered with the vest colour `#261f17`; new barrel = one gunmetal line `#625f5f`, 2 px wide, at the new angle; muzzle = a 2 × 2 px black block; 2 small pink blocks `#cb877c` for the hands. Rough sketch only. PixelLab must draw every final pixel. |
| `try-1/mask.png` | 80 × 80 px. White = edit area, black = keep. 176 px. Bounding box x 32–51, rows 47–58. It covers the old and new barrel lines (5 px wide = line + 2 px margin), the grip hand, the front hand and the old muzzle area. It is clipped at row 47 (snout above) and at row 58 (legs and boots below). |
| `guide-sheet-attempt-2.png` | start | guide | mask, at 4× and 1×. For Astra to check the guide before the paid batch. |

## Guide geometry (measured on the start frame)

- Gunmetal pixels `#625f5f` of the start frame: the rifle body goes from (35, 48) to the muzzle at (48, 52). The vertical grey part at x 39–43, rows 53–59, is the magazine and grip. I did not move it.
- Start barrel line: base (35, 48) → muzzle (48, 52). Angle = **17.1°** below the horizontal, toward image right. Length 13.6 px.
- Guide barrel line: base (35, 48) → muzzle (46, 57). Angle = **39.1°**. Turn = **22°** clockwise in the image plane. The muzzle moves 2 px left and 5 px down. The projected length stays 13.6 px (the rifle does not become a box).
- The stock contact (x 31–35, rows 45–48) does not change.
- Hands: grip hand block at x 34–35, rows 51–52 (same place as the start). Front hand block at x 43–44, rows 54–55, on the new barrel at 70 % of its length.

Note for Astra: the reading "barrel goes from the image-left shoulder to image right, muzzle at (48, 52)" is my reading of the start frame. If Astra reads the rifle in a different way, please correct the guide before the paid batch.

## PixelLab calls

| # | Tool | Prompt | Mask / reference | Cost |
|---|---|---|---|---|
| 1 | `get_balance` (MCP) | – | – | 0 |
| 2 | `get_balance` (MCP), after the work | – | – | 0 |

No generation calls. No `/v2/inpaint-v3` call. No `/v2/reduce-colors` call.

Balance before: 1772.40 generations left (227.60 used of 2000). Balance after: 1772.40 (the same).

## Ready to send (unchanged from the spec) when the cap is raised

3 × `POST /v2/inpaint-v3`, seeds 1187, 2187, 3187, `inpainting_image` = `try-1/guide.png`, `mask_image` = `try-1/mask.png`, `context_image` = `approved/recruit/a-clean/straight-walk-01.png`, `no_background` = true, `crop_to_mask` = true, prompt enhancer off, the spec description word for word. Then 1 × `POST /v2/reduce-colors` with `palette-a-clean.png`, dithering "none". Cost: 3 × 10 + 0.1 = 30.1 generations.

## PixelLab: what it does well, and its limits

- Good: inpaint keeps all pixels outside the mask. Thus Keep checks 6 and 7 are easy to pass with this mask.
- Limit: the price of `inpaint-v3` is per canvas (10 generations for a square canvas up to 256 px), not per mask. A small mask does not make the call less expensive.
- Limit: the guide is very small (the rifle is about 14 px long). The result depends on how PixelLab reads a 2 px line as a barrel. 3 seeds give a choice.

## Spec checks

| Check | Result |
|---|---|
| 1. Barrel turns 15–30° left | NOT RUN (guide: 22°) |
| 2. Muzzle left of old position, a little below the stock | NOT RUN (guide: 2 px left, 5 px lower than the old muzzle) |
| 3. Stock at the same shoulder point | NOT RUN (guide: same point) |
| 4. Hands touch the grip and the front; hands meet sleeves | NOT RUN |
| 5. Rifle keeps stock, metal, barrel, magazine | NOT RUN |
| 6. Helmet top, boot soles, ground point aligned | NOT RUN (outside the mask; inpaint keeps them) |
| 7. 0 changed pixels outside the mask | NOT RUN |
| 8. Clean muzzle end, no flash | NOT RUN |
| Appearance 1–4 | NOT RUN |

## Decision needed

Yaroslav: raise the cap for this step to at least 31 generations. Then the next run sends the plan unchanged with the guide and mask above. Other option (Astra): a plan that fits 12 generations, with an exception to the rule "3 variants per try".
