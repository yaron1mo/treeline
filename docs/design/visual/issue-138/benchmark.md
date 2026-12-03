# Voxel slice check — 2026-12-03

The Unity Editor used the Android target at commit `1ef13c3`. The runner has an NVIDIA GeForce MX550. No phone was connected.

The test used a 720 × 1280 render target. It rendered the camera each frame. It used a 3 s warm-up and a 10 s sample. The slice set a 60 FPS limit.

| Attackers | Frames | Sample | FPS |
| --- | ---: | ---: | ---: |
| 100 | 601 | 10.02 s | 60.00 |
| 300 | 545 | 10.02 s | 54.37 |

This test does not measure phone performance. It does not include tap input. The Editor does not use the Android graphics driver.

Run the test from the repo root:

```powershell
& tools/unity/unity.ps1 -Method VoxelSliceBenchmark.Run -Extra @('-buildTarget','Android','-voxelBench')
```

Find the result in `build/unity/` under `[VoxelBench]`.

The local Android APK build did not finish. Free space fell below 2 GB while Unity built the native code. The build was stopped. No APK was produced.
