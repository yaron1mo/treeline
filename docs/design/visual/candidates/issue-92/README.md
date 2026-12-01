# Issue #92: straight buttstock

**Attempt 2 (current).** Selected file: **`straight-stock-9206.png`** (v3, seed 9206). Full report: `REPORT-attempt-2.md`.

| File | Content |
|---|---|
| `guide.png` | Attempt 2 guide: copy of the start frame; flat blocks (side (63,56,49), top (136,124,117)) at side x 30, top x 31–32 on rows 46–49; old stock pixels at x 28–29 (rows 47–49) painted uniform brown. |
| `mask.png` | Attempt 2 mask: 34 white px on rows 46–51, x 28–33 (rows 50–51 x 29–33), opaque start pixels only. Helmet rim, row 45, hands, outer shoulder and transparent pixels are black. |
| `raw/straight-stock-920<4–6>.png`, `variant-<v>-attempt-2-raw.png` | Raw PixelLab returns of attempt 2. |
| `straight-stock-920<4–6>.png` | Attempt 2 results (mask area palette-reduced to A-clean, on a copy of the start frame). |
| `raw-beside-guide.png` | Attempt 2 guide, mask and raw returns, 4×. |
| `compare.png` | Start (left) and `straight-stock-9206.png` (right): 1×, 4× clean, 4× with the centre line. |
| `compare-attempt-2.png` | start, guide, v1, v2, v3 of attempt 2. |

| # | Call | Seed | Cost (generations) | Result |
|---|---|---|---:|---|
| 1 | `POST /v2/inpaint-v3` | 9204 | 10 | v1: light blob on the shoulder |
| 2 | `POST /v2/inpaint-v3` | 9205 | 10 | v2: dark grey wedge |
| 3 | `POST /v2/inpaint-v3` | 9206 | 10 | v3: straight 3 px stock on the line (selected) |
| 4 | `POST /v2/reduce-colors` (3 layers, A-clean) | – | 0.1 | 13 colours |

Attempt 2: 30.1 generations (balance 1712.2 → 1682.1). Step total: 60.2 of 70. Cleanup by hand: 1 px ((33,47), outline gap).

---

## Attempt 1 (history)

Attempt 1 guide and mask: `guide-attempt-1.png`, `mask-attempt-1.png`. Attempt 1 compare of 9203: `compare-9203-attempt-1.png`. Raw beside guide: `raw-beside-guide-attempt-1.png`. The text below is the attempt 1 README; the file names `guide.png`, `mask.png`, `compare.png` and `raw-beside-guide.png` in it now mean the `-attempt-1` / `compare-9203-attempt-1.png` copies.


Start file: `docs/design/visual/approved/recruit/yaroslav-ref/straight-ref-80.png`.
Selected file: **`straight-stock-9203.png`** (v3, seed 9203). Full report: `REPORT-attempt-1.md`.

## Files

| File | Content |
|---|---|
| `guide.png` | 80 × 80 guide. Copy of the start frame. Flat blocks for the stock (top colour from (33,52), side colour from (31,52)) on rows 45–48, on the muzzle–receiver line. |
| `mask.png` | 80 × 80 mask. Black = keep. White = 60 px on rows 44–51, x 26–34 (old stock, new stock, joint, touching shoulder edge, 1–2 px margin). |
| `raw/straight-stock-<seed>.png` | Raw PixelLab return for each seed (also as `variant-<v>-attempt-1-raw.png`). |
| `straight-stock-<seed>.png` | The mask area of the raw return, palette-reduced to A-clean, put on a copy of the start frame (transparent background). |
| `raw-beside-guide.png` | Each raw return beside its guide, 4×. |
| `compare.png` | Start (left) and selected result (right): 1×, 4× clean, 4× with the centre line. |
| `compare-attempt-1.png` | start, guide, v1, v2, v3 at 1× and 4×, and a 4× row with the centre line. |

## Calls

| # | Call | Seed | Cost (generations) | Result |
|---|---|---|---:|---|
| 1 | `POST /v2/inpaint-v3` | 9201 | 10 | v1: wide flat grey slab; it covers the black helmet edge on row 44 |
| 2 | `POST /v2/inpaint-v3` | 9202 | 10 | v2: white blob (background fill) in the mask; no stock |
| 3 | `POST /v2/inpaint-v3` | 9203 | 10 | v3: narrow stock, straight light top edge (selected) |
| 4 | `POST /v2/reduce-colors` (3 layers, A-clean palette) | – | 0.1 | 13 colours |

Total: 30.1 generations. Balance before 1742.3, after 1712.2.
