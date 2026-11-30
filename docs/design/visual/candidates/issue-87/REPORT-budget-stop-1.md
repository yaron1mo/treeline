# Issue 87, attempt 1: report (operator)

## Result: STOPPED BEFORE GENERATION (budget hold)

I did not send the PixelLab plan. I made 0 PixelLab generations. This is a stop before the art work. It is not a REWORK of art.

## Reason

1. The spec "Budget" section sets a **hard limit of 12 PixelLab generations**. It says: "Hold the paid batch. Start the batch only if its full cost fits the cap or Yaroslav raises the cap."
2. The plan uses `POST /v2/inpaint-v3` (Pro), 3 separate requests, on an 80 × 80 px canvas.
3. I checked the price with the free PixelLab reference (`search_help`, tool `inpaint_image`): "10 generations for any SQUARE canvas up to 256x256". The canvas sets the price, not the mask.
4. Thus the plan costs 3 × 10 + 0.1 (`/v2/reduce-colors`) = **30.1 generations**. This is more than the cap of 12.
5. The issue body and the comments do not contain a cap raise from Yaroslav.

## PixelLab calls

| # | Tool | Prompt | Mask / reference | Cost |
|---|---|---|---|---|
| 1 | `get_balance` (MCP) | – | – | 0 |
| 2 | `search_help` tool=`inpaint_image_pro_flash` (MCP, free) | – | – | 0 |
| 3 | `search_help` tool=`inpaint_image` (MCP, free) | – | – | 0 |

No generation calls. No `inpaint-v3` call. No `reduce-colors` call.

Balance before: 1772.40 generations left (227.60 used of 2000). Balance after: the same (only free calls).

## Files not made

`try-1/guide.png`, `try-1/mask.png`, `raw-*`, `variant-*`, `compare.png`, `preview/straight-ready.gif` and `straight-ready-01.png` are not made. I did not make the guide and the mask. Reason: they are only for the paid run, and the guide angle must agree with the run that Astra or Yaroslav approves.

Note for the guide (from the start file): at 1×, the rifle in `straight-rifle-wip2.png` is not easy to read. A grey horizontal part is across the chest (rows 47–52). A grey vertical part (x 40–41, rows 52–60) goes down between the legs. The person who makes the guide must first identify which part is the barrel and which part is the magazine. Then they can measure the 22° turn.

## PixelLab: what it does well, and its limits (from the tool reference)

- Good: `inpaint` keeps all pixels outside the mask the same. Thus Keep checks 6 and 7 are easy to pass.
- Limit: the price of `inpaint-v3` (Pro) is per canvas, not per mask. A small mask does not make the call less expensive. 3 variants on 80 × 80 px always cost 30 generations.
- Possible less expensive route (decision for Astra, not for me): `inpaint_image_pro_flash` (MCP) costs 5 generations per image up to 96 px. 3 variants = 15 generations + 0.1. This is also more than 12. Its `context_image` is a scene with a `bounding_box`, not a style reference. Thus it is not the same as the plan.

## Spec checks

| Check | Result |
|---|---|
| 1. Barrel turns 15–30° left | NOT RUN |
| 2. Muzzle left of old position, a little below the stock | NOT RUN |
| 3. Stock at the same shoulder point | NOT RUN |
| 4. Hands touch the grip and the front; hands meet sleeves | NOT RUN |
| 5. Rifle keeps stock, metal, barrel, magazine | NOT RUN |
| 6. Helmet top, boot soles, ground point aligned | NOT RUN |
| 7. 0 changed pixels outside the mask | NOT RUN |
| 8. Clean muzzle end, no flash | NOT RUN |
| Appearance 1–4 | NOT RUN |

## Decision needed (Astra or Yaroslav)

One of these:
1. Yaroslav raises the cap to at least 31 generations for this step. Then I send the plan unchanged.
2. Astra changes the plan so that it fits 12 generations (for example, 1 Pro variant = 10.1). The task rule "3 variants per try" must then also have an exception.
