---
name: run-4dgs
description: Run Wu 4DGS dynamic view reconstruction or a low-memory bouncingballs smoke test in GaussianLab.
---

# GaussianLab · Reconstruct dynamic views with 4DGS

Run `python -m gaussianlab reconstruct --method 4dgs --input PATH --profile smoke --json`. Native D-NeRF data requires training and test manifests. Video requires `media`. If you add `--background`, [monitor the job](../manage-runs/SKILL.md) until it reaches a final state.

The `smoke` profile uses 200 × 200 pixels, 300 coarse steps and 700 fine steps. Verify that `completed` includes `train`, `render` and `evaluate`. Report the actual model iteration, video, frame count, PSNR, phase timings and device-wide memory figures. Keep all deformation files together.

Read `seconds`, `device_baseline_mib` and `device_peak_mib` separately from `stats.train` and `stats.render`. Other processes contribute to these samples. The difference between baseline and peak cannot establish the job's exclusive memory use.
