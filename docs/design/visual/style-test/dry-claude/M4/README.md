# M4 dry run (Claude-dry, Haiku 5.5) — diagonal view

Status: **not produced.** No `diagonal.png` and no `compare.png` in this folder, on purpose. A file here would look like a real result, and this run did not make one.

## What was tried

- Method M4 (image model redraw) needs an image model to redraw the approved recruit (`docs/design/visual/approved/recruit/final/diagonal-ready-01.png`).
- Image tools reachable in this session:
  - **Meshy** (`text_to_image`, `image_to_image`): logged in as a free-plan account. Balance 100 credits. `text_to_image` costs 9 credits (3 with the nano-banana model). `image_to_image` costs 12 credits. Not used: the dry run needed no paid call to prove the login.
  - **fal**: connected, but the account is **blocked: out of credits** (`balance_exhausted`). No generation possible until credits are added by Yaroslav.
  - **PixelLab**: not logged in (`PIXELLAB_SECRET` not set).
  - **Built-in image generation**: no image tool in this session.
- Result: no image model could run a redraw. Nothing was drawn, so nothing was compared.

## Research (one search)

Search: "pixel art sprite consistency across directions and animation frames techniques". Useful points:
- Use one fixed cell size and one shared palette for all frames (Unity: Point filter for pixel art).
- Generate a whole strip in one prompt, 4–8 frames, to limit drift. Use the same seed for every frame.
- Skeleton-based animation is the most reliable method for pixel art (one vendor's claim, not verified).
- All sources agree: AI output still needs hand clean-up in an editor.

Sources: see the search results of 2026-12-14 (vendor pages; several are sales pages). Not verified one by one.

## Cost

- Paid calls: **0**.
- Meshy free account: 0 USD spent.

## Time

About 10 minutes of the 20-minute limit.

## What failed / what is missing

- No image model could redraw the recruit: fal has no credits, PixelLab has no login, and no built-in image tool.
- To run M4 for real: add credits to fal (or log in to PixelLab), then run the same brief again with a bigger model.
