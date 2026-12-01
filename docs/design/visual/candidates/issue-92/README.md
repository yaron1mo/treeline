# Issue #92: straight buttstock (attempt 1)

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
