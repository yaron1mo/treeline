# Issue #124 — commander walk, attempt 1 (report)

Operator: Claude (pixel artist operator). Date: 2026-12-02. Branch: `art/issue-124`.
PixelLab made all final pixels. The operator made 0 pixel edits (0 of the 10 allowed cleanup pixels).

## 1. Review REWORK points from the previous attempt

| Point | Result |
|---|---|
| 1. Put the candidate files and the report in `docs/design/visual/candidates/issue-124/`. | Done. The previous attempt made no files, so this attempt made the 2 generations of the spec. All files are in this folder. |
| 2. Do not make a new PixelLab generation for the file issue. | Not possible: no earlier output existed (owner comment: "attempt 1 made no files … starts the Art step again with the same spec"). This attempt used the 2 generations of the spec budget, not more. |

## 2. PixelLab calls

Tool: REST v2 `POST https://api.pixellab.ai/v2/animate-pixminimax` (MiniMax H3). I sent the Python code of the spec without changes. I checked all fields against the live OpenAPI schema (`AnimatePixminimaxRequest`) before the calls. All fields are valid.

| | Call 1 | Call 2 |
|---|---|---|
| View | straight | front-left (diagonal) |
| `first_frame` | `approved/commander/straight.png` (80 × 80) | `approved/commander/diagonal.png` (80 × 80) |
| `direction` | `south` | `south-west` |
| `seed` | 9604 | 9606 |
| Job ID | `72bf9c89-4e67-4dd0-af45-da1a61c190c3` | `73efa233-1374-4c9f-8b6f-ce1fb8cca8f4` |
| Status | completed, 9 images | completed, 9 images |
| Charge (`usage`) | 1.0 generation | 1.0 generation |

Same fields in both calls:

- `view`: `low top-down`
- `subject_description`: "Unarmed pig commander in a dirty olive helmet and brown gear, pink snout, radio backpack, tall antenna and small plain cloth flag. Crisp pixel art with a dark outline and the colours of the first frame."
- `initial_pose`: "Standing upright, boots under the body, empty hands at the sides."
- `description`: "Walk confidently in place from the first frame. Plant one boot as the other passes, then exchange legs. Swing each arm slightly with the opposite leg. Keep the head and pack steady. Let the antenna tip sway slightly after each footfall. Let the flag follow. Complete one even cycle into the opening step."
- `frame_count` 8, `no_background` true, `enhance_prompt` false.
- Not sent (spec: unsupported): mask, `init_image_strength`, `negative_description`, style image, separate reference.
- Mask: PixMiniMax has no mask field. The review region of the spec is: arms and hands, legs and boots, antenna tip and flag cloth.

## 3. Budget

| | Generations |
|---|---|
| Balance before (`GET /v2/balance`) | 1462.8 |
| Balance after | 1460.8 |
| Used | 2.0 (spec allows 2) |

Retries: 0. Palette calls: 0.

**Variants:** the spec sets `variants = 1 per view`, 2 generations total and 0 retries. The general operator rule asks for 3 variants per try. The spec budget is stricter, so I made 1 variant per view. The compare sheet has the columns start | guide | v1 (frames 01–08). There are no v2 and v3 columns.

## 4. Guides

`guide/straight-guide.png` and `guide/diagonal-guide.png` are temporary copies of the start files with flat colour blocks: magenta = advancing boot, cyan = opposite forearm, yellow = antenna tip travel, orange = flag edge travel. I used the guides for inspection only. I did not send them to PixelLab and did not paste them into a frame. `guide/guide-vs-raw.png` shows each guide beside raw image 1.

## 5. Output check (image 0 and export)

- Image 0 of each job: same size (80 × 80), same alpha, 0 different visible pixels from the start file. It is the input copy, so I excluded it from playback (kept as `raw/<view>-variant-1-attempt-1-raw-00.png`).
- Images 1–8 are exported in returned order as `<view>-walk-01.png` … `-08.png` without changes (byte copies of the raw files).
- All 16 frames: 80 × 80, transparent, no semi-transparent pixels, 0 colours outside the start-file palette.
- GIFs: 240 × 240, 3× nearest neighbour, background `#6b7a4a`, continuous loop, 8 frames, no extra hold. Note: GIF stores time in 1/100 s, so 125 ms became 120 ms (8.3 fps).

## 6. Measurements (native pixels)

Start: straight helmet top row 16, ground row 73, ground-point column 38. Diagonal helmet top row 17, ground row 73, column 39.

| Frame | Straight helmet / ground / torso x | Diagonal helmet / ground / torso x |
|---|---|---|
| start | 16 / 73 / 38.2 | 17 / 73 / 38.6 |
| 01 | 16 / 73 / 37.7 | 16 / **71** / 39.6 |
| 02 | **14** / 73 / 38.5 | 17 / 72 / 39.6 |
| 03 | **14** / 74 / 39.2 | **19** / 72 / 39.0 |
| 04 | 16 / 73 / 39.4 | 18 / **71** / 38.8 |
| 05 | 16 / 73 / 39.4 | 16 / 72 / 37.7 |
| 06 | 16 / 73 / 39.2 | 17 / 73 / 37.5 |
| 07 | **14** / 73 / 38.5 | 18 / 74 / 37.5 |
| 08 | 15 / 74 / 38.3 | 17 / 73 / 38.6 |

The helmet value is an automatic estimate (first row with 8 or more pixels); the ears and the flag can move it by 1 pixel. Bold = more than 1 pixel from the start.

## 7. Spec checks

| # | Check | Straight | Diagonal | Note |
|---|---|---|---|---|
| 1 | Correct start and 8 frames | Pass | Pass | |
| 2 | Facing kept | Pass | Pass | Diagonal stays front-left. No profile turn. |
| 3 | Sole on start ground row; helmet within 1 px | **Fail** (small) | **Fail** | Straight: helmet bobs up 2 px in 02, 03, 07; sole 1 px low in 03 and 08. Diagonal: supporting sole 2 px high in 01 and 04; helmet up to 2 px low in 03. |
| 4 | Stance over ground point | Pass | Pass | Torso centre stays within 1.2 px of the start. No travel. |
| 5 | Each boot leads once; similar step length | Pass | Pass (partly) | Diagonal steps are clearly longer than straight steps (diagonal feet spread up to 23 px; straight 14–17 px, near the start value of 17 px). |
| 6 | 08 into 01 without jump | Pass | Pass | 08 is near the start pose in both views. |
| 7 | Pack, antenna, plain flag | Pass | Pass | Antenna stays on the pack. Flag has no marks. |
| 8 | Face, helmet, uniform, skin, outline match | Pass | Pass | 0 new colours. |

## 8. Appearance checks (1× first, then 4×)

| # | Check | Straight | Diagonal |
|---|---|---|---|
| 1 | Same commander in every pose | Pass | Pass |
| 2 | Confident walk at phone size | Partly: steps are short; at 1× it reads more as a shuffle | Pass: clear weight on one boot |
| 3 | Natural arms, no elbow bulge, same limb length | Pass | Pass (forearm in 02–03 is a little blocky at 4×) |
| 4 | Empty hands; antenna part of pack; sway calm | Pass | Pass |

## 9. What PixelLab did well, and its limits

Did well:
- It kept identity, palette and outline exactly: 0 colours outside the start palette, no brightening, no soft edges.
- It returned a true echo of the input at index 0 and kept the 80 × 80 canvas and transparency.
- It kept the facing of both views and kept the figure in place. The flag stayed plain and the antenna stayed attached.

Limits:
- PixMiniMax has no mask. It can change any pixel, so the head and helmet also move a little (1–2 px bob). I could not protect them.
- It does not hold a fixed ground row: the diagonal feet go up 2 px in 2 frames. A prompt cannot set a pixel row.
- One `description` gives different step lengths for different views (short in straight, long in diagonal).
- No per-frame control of the loop join; the join is acceptable here by chance, not by a guarantee.

## 10. Files

- Frames: `straight-walk-01.png` … `08`, `diagonal-walk-01.png` … `08`
- `preview/straight-walk.gif`, `preview/diagonal-walk.gif`
- `compare.png` (4× and 1×; start | guide | 01–08; ticks: blue = helmet row, red = ground row and ground-point column)
- `raw/<view>-variant-1-attempt-1-raw-00.png` … `08` (raw PixelLab output, 9 per view)
- `guide/` (guides and guide beside raw)

## 11. Result for review

Recommendation: the diagonal walk is good to look at; the straight walk is weak (short steps). Check 3 fails by 1–2 px in both views. The spec allows 0 retries, so I made no fix generation. Astra and Yaroslav decide.
